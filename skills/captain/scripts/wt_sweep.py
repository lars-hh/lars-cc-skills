#!/usr/bin/env python3
"""wt_sweep: move finished git worktrees to a trash folder, with an undo path.

Origin: grown out of `wt-tidy`, a private script by the owner of this repo.
Own code, no third-party parts.

Default is a dry run. With --apply a linked worktree is removed only if ALL of
this holds; otherwise it stays and every reason is printed:

  - it is not the main checkout, not locked, not the worktree this runs in
  - it has a branch checked out, and not a protected one (main, release/..., ...)
  - its content is in the default branch: the tip is an ancestor, or merging it
    would change nothing (squash), or a merged PR/MR into the default branch has
    exactly this tip as its head
  - no uncommitted, untracked or hidden changes, no merge or rebase in progress
  - no initialised submodule, no other worktree or repository inside
  - its thread is listed in --settled-threads, or it is idle for --min-idle-days
  - it is not listed in --keep-worktrees; that list beats both
  - no process has its working directory inside
  - the ignored files are at most 20 MB together and at most 500, not counting
    caches and build output; these files are set aside in the trash entry

All conditions are checked again right before each removal, and the branch tip
must not have moved. A check that cannot be completed counts as "keep".

"Removed" means: the folder moves to <trash>/<entry>/checkout, the ignored files
worth keeping to <trash>/<entry>/set-aside, then `git worktree prune`. A
worktree whose folder is already gone only gets the prune. Branches are never
deleted and nothing is ever forced. --restore <entry> undoes a removal.

Trash:  macOS  ~/.Trash/wt-sweep-<date>/
        Linux  ${XDG_DATA_HOME:-~/.local/share}/wt-sweep/<date>/

Exit codes: 0 done, 1 an action failed, 2 wrong usage, 3 platform not supported.
"""
import argparse
import datetime
import errno
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

MIN_GIT = (2, 38)  # first version with `git merge-tree --write-tree`
# The size decides. The number only stops a data folder that nobody meant to move.
MAX_ASIDE_BYTES = 20 * 1024 * 1024
MAX_ASIDE_FILES = 500
PROTECTED = re.compile(r"(main|master|trunk|develop|development|staging|production|release([/-].*)?)")
REGENERABLE_DIRS = {"node_modules", ".venv", "venv", "dist", "build", ".next", "__pycache__", ".pytest_cache",
                    "DerivedData", ".build", "target", ".turbo", "coverage", ".cache", "playwright-report",
                    "test-results", ".svelte-kit", ".expo"}
REGENERABLE_FILES = ["*.log", "*.pyc", "*.tsbuildinfo", ".eslintcache", ".DS_Store"]
IN_PROGRESS = ["MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG", "rebase-merge", "rebase-apply"]
MOUNT_PARENTS = re.compile(r"/Volumes|/mnt|/media(/[^/]+)?|/run/media(/[^/]+)?")
DATE = r"(\d{4}-\d{2}-\d{2})"


class CheckFailed(Exception):
    """A condition could not be checked, so the worktree stays."""


def fail(message, code=2):
    print(f"wt_sweep: {message}", file=sys.stderr)
    raise SystemExit(code)


# --- git -------------------------------------------------------------------

def git_env(extra=None):
    # A GIT_DIR inherited from a hook would silently override `git -C`.
    drop = {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_PREFIX", "GIT_NAMESPACE",
            "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"}
    env = {k: v for k, v in os.environ.items() if k not in drop}
    # Without optional locks `git status` does not rewrite the index, whose
    # mtime is part of the idle check.
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", **(extra or {}))
    return env


def git(cwd, *args, timeout=90, env=None):
    cmd = ["git", "-C", cwd, "-c", "core.fsmonitor=false", "-c", "gc.auto=0", "-c", "maintenance.auto=false", *args]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout, env=git_env(env), stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    return r.returncode, os.fsdecode(r.stdout), os.fsdecode(r.stderr).strip()


def must(cwd, *args):
    rc, out, err = git(cwd, *args)
    if rc != 0:
        raise CheckFailed(f"git {args[0]}: {err.splitlines()[-1] if err else f'exit {rc}'}")
    return out


def git_version():
    try:
        out = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout
    except OSError:
        return (0, 0)
    m = re.search(r"(\d+)\.(\d+)", out)
    return (int(m[1]), int(m[2])) if m else (0, 0)


class Repo:
    def __init__(self, common):
        self.common = common  # stays valid whatever worktree is moved away
        self.main = os.path.dirname(common) if os.path.basename(common) == ".git" else common
        self.name = re.sub(r"\.git$", "", os.path.basename(self.main))
        self.base = None
        self.heads = {}  # branch -> merged PR heads, None if the forge gave no answer
        self.note = ""


def find_repos(paths, roots):
    """Repos behind the given paths, and those up to two levels below the given roots."""
    found = {}

    def add(path):
        rc, out, _ = git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if rc == 0:
            common = os.path.realpath(out.rstrip("\n"))
            found.setdefault(common, Repo(common))
        return rc == 0

    for p in paths:
        if not os.path.isdir(p) or not add(p):
            fail(f"not a git repository: {p}")
    for root in roots:
        if not os.path.isdir(root):
            fail(f"not a folder: {root}")
        for d in subdirs(root):
            if os.path.exists(os.path.join(d, ".git")):
                add(d)
            else:
                for k in subdirs(d):
                    if os.path.exists(os.path.join(k, ".git")):
                        add(k)
    return sorted(found.values(), key=lambda r: r.common)


def subdirs(path):
    try:
        return sorted(e.path for e in os.scandir(path) if e.is_dir())
    except OSError:
        return []


def list_worktrees(repo):
    blocks, cur = [], {}
    for field in must(repo.common, "worktree", "list", "--porcelain", "-z").split("\0"):
        if field:
            key, _, value = field.partition(" ")
            cur[key] = value
        elif cur:
            blocks.append(cur)
            cur = {}
    return blocks


def default_branch(repo):
    """Full ref of the default branch; the remote one wins over a local one."""
    rc, out, _ = git(repo.common, "symbolic-ref", "refs/remotes/origin/HEAD")
    refs = [out.strip()] if rc == 0 else []
    refs += ["refs/remotes/origin/main", "refs/remotes/origin/master", "refs/heads/main", "refs/heads/master"]
    return next((r for r in refs if git(repo.common, "rev-parse", "--verify", "-q", r + "^{commit}")[0] == 0), None)


def short_ref(ref):
    return re.sub(r"^refs/(heads|remotes)/", "", ref)


# --- merged? ---------------------------------------------------------------

def merged_by(repo, branch, tip):
    """How the content of tip is proven to be in the default branch, or None."""
    if git(repo.common, "merge-base", "--is-ancestor", tip, repo.base)[0] == 0:
        return "ancestor"
    # merge-tree writes tree objects; send them to a temporary store so that a
    # dry run leaves the repository untouched.
    with tempfile.TemporaryDirectory(prefix="wt-sweep-") as tmp:
        env = {"GIT_OBJECT_DIRECTORY": tmp,
               "GIT_ALTERNATE_OBJECT_DIRECTORIES": os.path.join(repo.common, "objects")}
        rc, out, _ = git(repo.common, "merge-tree", "--write-tree", repo.base, tip, env=env)
    if rc == 0 and out.split("\n")[0] == must(repo.common, "rev-parse", repo.base + "^{tree}").strip():
        return "merging it changes nothing"
    if tip in (forge_heads(repo, branch) or ()):
        return "merged PR"
    return None


def forge_heads(repo, branch):
    """Head commits of PRs/MRs of this branch merged into the default branch. None: no answer."""
    if branch in repo.heads:
        return repo.heads[branch]
    url = git(repo.common, "remote", "get-url", "origin")[1]
    if "github.com" in url:
        cmd = ["gh", "pr", "list", "--state", "merged", "--head", branch, "--limit", "100",
               "--json", "headRefOid,baseRefName"]
        sha, target = "headRefOid", "baseRefName"
    elif "gitlab" in url:
        cmd = ["glab", "api", "projects/:fullpath/merge_requests?state=merged&per_page=100&source_branch="
               + urllib.parse.quote(branch, safe="")]
        sha, target = "sha", "target_branch"
    else:
        cmd = None
    heads = None
    if cmd:
        try:
            r = subprocess.run(cmd, cwd=repo.main, capture_output=True, text=True, timeout=60, env=git_env(),
                               stdin=subprocess.DEVNULL)
            if r.returncode == 0:
                default = re.sub(r"^origin/", "", short_ref(repo.base))
                heads = {i[sha] for i in json.loads(r.stdout or "[]") if i[target] == default}
        except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError):
            pass
    repo.heads[branch] = heads
    return heads


# --- processes and paths ---------------------------------------------------

def identity(path):
    """Device and inode: immune to symlinks, letter case and Unicode spelling."""
    try:
        st = os.stat(path)
        return st.st_dev, st.st_ino
    except OSError:
        return None


def with_parents(path):
    ids = set()
    while True:
        ids.add(identity(path))
        parent = os.path.dirname(path)
        if parent == path:
            return ids - {None}
        path = parent


def unescape_lsof(text):
    """lsof prints bytes it takes for unprintable as \\xNN."""
    raw = re.sub(rb"\\x([0-9a-f]{2})", lambda m: bytes([int(m[1], 16)]), text)
    return os.fsdecode(raw.replace(b"\\\\", b"\\"))


def busy_dirs():
    """Identities of all folders with a process working in or below them. None: could not be checked."""
    cwds = set()
    if sys.platform == "darwin":
        lsof = shutil.which("lsof") or "/usr/sbin/lsof"
        try:
            out = subprocess.run([lsof, "-w", "-n", "-P", "-a", "-d", "cwd", "-Fn"], capture_output=True,
                                 timeout=60).stdout
        except (OSError, subprocess.TimeoutExpired):
            return None
        cwds = {unescape_lsof(line[1:]) for line in out.split(b"\n") if line.startswith(b"n/")}
    else:
        try:
            pids = [p for p in os.listdir("/proc") if p.isdigit()]
        except OSError:
            return None
        for pid in pids:
            try:
                cwds.add(os.readlink(f"/proc/{pid}/cwd"))
            except OSError:
                pass  # ended meanwhile, or owned by another user
    ids = set()
    for cwd in cwds:
        ids |= with_parents(cwd)
    # Positive control: a listing that misses this very process proves nothing.
    return ids if identity(os.getcwd()) in ids else None


def own_dirs():
    return with_parents(os.getcwd()) | with_parents(os.path.dirname(os.path.abspath(__file__)))


def volume_missing(path):
    """True if a gone folder lies on a drive that is just not mounted."""
    while not os.path.isdir(path):
        path = os.path.dirname(path)
    if MOUNT_PARENTS.fullmatch(path):
        return True
    # Linux keeps the mount point as an empty folder.
    try:
        return bool(MOUNT_PARENTS.fullmatch(os.path.dirname(path))) and not os.listdir(path)
    except OSError:
        return True


# --- content of a worktree -------------------------------------------------

def last_activity(gitdir):
    stamps = []
    for name in ("index", "HEAD", os.path.join("logs", "HEAD")):
        try:
            stamps.append(os.path.getmtime(os.path.join(gitdir, name)))
        except OSError:
            pass
    if not stamps:
        raise CheckFailed("last activity unknown")
    return max(stamps)


def tracked(path):
    """Folders that contain tracked files, and the paths of submodules."""
    dirs, modules = set(), []
    for entry in must(path, "ls-files", "-s", "-z").split("\0"):
        if not entry:
            continue
        meta, _, rel = entry.partition("\t")
        if meta.startswith("160000"):
            modules.append(rel)
        while rel := os.path.dirname(rel):
            if rel in dirs:
                break
            dirs.add(rel)
    return dirs, modules


def hidden_changes(path):
    """Existing files that `git status` skips (assume-unchanged, skip-worktree)."""
    entries = [e for e in must(path, "ls-files", "-v", "-z").split("\0") if e]
    return [e[2:] for e in entries
            if (e[0].islower() or e[0] == "S") and os.path.lexists(os.path.join(path, e[2:]))]


def ignored_files(path, tracked_dirs):
    """Ignored files that are not caches or build output: ([(relative path, size)], nested repos)."""
    files, nested = [], []

    def regenerable(rel, is_dir):
        # A folder called "build" that also holds tracked files is not build output.
        parts = rel.split("/")
        last = len(parts) if is_dir else len(parts) - 1
        if any(parts[i] in REGENERABLE_DIRS and "/".join(parts[:i + 1]) not in tracked_dirs for i in range(last)):
            return True
        return not is_dir and any(fnmatch.fnmatch(parts[-1], p) for p in REGENERABLE_FILES)

    seen = set()

    def add(rel):
        # git reports an ignored file inside an untracked folder twice: the folder and the file
        rel = os.path.normpath(rel)
        if rel in seen:
            return
        seen.add(rel)
        full = os.path.join(path, rel)
        if not regenerable(rel, os.path.islink(full) and os.path.isdir(full)):
            files.append((rel, os.lstat(full).st_size))

    def stop(err):
        raise CheckFailed(f"ignored files not readable: {err.strerror}")

    out = must(path, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory")
    for rel in filter(None, out.split("\0")):
        if not rel.endswith("/"):
            add(rel)
            continue
        rel = rel.rstrip("/")
        if regenerable(rel, True):
            continue
        for cur, dirs, names in os.walk(os.path.join(path, rel), onerror=stop):
            sub = os.path.relpath(cur, path)
            if ".git" in dirs or ".git" in names:
                nested.append(sub)
                dirs[:] = []
                continue
            links = [d for d in dirs if os.path.islink(os.path.join(cur, d))]
            dirs[:] = [d for d in dirs if d not in REGENERABLE_DIRS and d not in links]
            for name in names + links:
                add(os.path.join(sub, name))
    return files, nested


# --- decision --------------------------------------------------------------

def judge(repo, blocks, i, opt, busy):
    """One result object for worktree i: action remove, prune or keep, with the reason."""
    w = blocks[i]
    path = w["worktree"]
    ref = w.get("branch", "")
    branch = re.sub(r"^refs/heads/", "", ref) or None
    item = {"repo": repo.main, "path": path, "branch": branch, "tip": w.get("HEAD"), "action": "keep",
            "reason": "", "set_aside": []}
    why = []

    def result(action, reason):
        item.update(action=action, reason=reason + repo.note)
        return item

    if i == 0:
        return result("keep", "main checkout")
    if "locked" in w:
        return result("keep", "locked" + (f" ({w['locked']})" if w["locked"] else ""))
    if not os.path.lexists(path):
        if volume_missing(path):
            return result("keep", "folder is on a drive that is not mounted")
        return result("prune", "folder is already gone, only the git entry is left")
    try:
        if os.path.islink(path) or not os.path.isdir(path) or os.path.ismount(path):
            return result("keep", "path is not a plain folder")
        # In a folder without a working .git link, git would answer for the repo around it.
        rc, out, _ = git(path, "rev-parse", "--path-format=absolute", "--show-toplevel", "--git-common-dir",
                         "--absolute-git-dir")
        answer = out.split("\n")
        if rc != 0 or identity(answer[0]) != identity(path) or identity(answer[1]) != identity(repo.common):
            return result("keep", "folder exists but is no longer a working checkout of this repository")
        gitdir = answer[2]

        me = identity(path)
        if me in own_dirs():
            why.append("this script runs in it")
        elif busy is None:
            why.append("running processes could not be checked")
        elif me in busy:
            why.append("a process is running in it")

        proof = None
        if not branch:
            why.append("no branch checked out (detached HEAD)")
        elif not repo.base:
            why.append("default branch unknown")
        elif PROTECTED.fullmatch(branch) or branch == re.sub(r"^origin/", "", short_ref(repo.base)):
            why.append(f"protected branch {branch}")
        else:
            proof = merged_by(repo, branch, w["HEAD"])
            if not proof:
                asked = "no merged PR has this tip" if repo.heads.get(branch) is not None else "no PR data"
                why.append(f"content is not in {short_ref(repo.base)} ({asked})")

        status = must(path, "status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none").splitlines()
        untracked = sum(line.startswith("??") for line in status)
        if len(status) > untracked:
            why.append(f"{len(status) - untracked} uncommitted changes")
        if untracked:
            why.append(f"{untracked} untracked files")
        if any(os.path.exists(os.path.join(gitdir, name)) for name in IN_PROGRESS):
            why.append("a merge, rebase or similar is in progress")
        hidden = hidden_changes(path)
        if hidden:
            why.append(f"{len(hidden)} files hidden from git status (assume-unchanged or skip-worktree)")

        if me in opt.keep_ids:
            why.append("listed in --keep-worktrees")
        settled = me in opt.settled_ids
        idle = (time.time() - last_activity(gitdir)) / 86400
        if not settled and idle < opt.min_idle_days:
            why.append(f"thread not listed as settled and last active {idle:.1f} days ago")

        inner = [b["worktree"] for b in blocks
                 if b is not w and os.path.lexists(b["worktree"]) and me in with_parents(b["worktree"])]
        dirs, modules = tracked(path)
        if any(os.path.lexists(os.path.join(path, m, ".git")) for m in modules):
            why.append("contains an initialised submodule")
        if not untracked:
            files, nested = ignored_files(path, dirs)
            inner += nested
            size = sum(s for _, s in files)
            if len(files) > MAX_ASIDE_FILES or size > MAX_ASIDE_BYTES:
                why.append(f"too much to set aside ({len(files)} ignored files, {size / 1024 / 1024:.1f} MB)")
            item["set_aside"] = [rel for rel, _ in files]
        if inner:
            why.append("contains another worktree or repository")
    except (CheckFailed, OSError) as e:
        why.append(f"check failed: {e}")
    if why:
        item["set_aside"] = []
        return result("keep", "; ".join(why))
    aside = f", {len(item['set_aside'])} ignored files set aside" if item["set_aside"] else ""
    return result("remove", f"content is in {short_ref(repo.base)} ({proof}), "
                  + ("thread settled" if settled else f"idle for {idle:.1f} days") + aside)


def scan_repo(repo, opt, busy):
    if opt.fetch and git(repo.common, "remote", "get-url", "origin")[0] == 0:
        if git(repo.common, "fetch", "--quiet", "--no-recurse-submodules", "origin", timeout=60)[0] != 0:
            repo.note = " [fetch failed, judged on the last known state]"
    try:
        repo.base = default_branch(repo)
        blocks = list_worktrees(repo)
    except CheckFailed as e:
        return [{"repo": repo.main, "path": repo.main, "branch": None, "tip": None, "action": "keep",
                 "reason": f"repository not readable: {e}", "set_aside": []}]
    return [judge(repo, blocks, i, opt, busy) for i in range(len(blocks))]


def scan(repos, opt):
    """Judge every worktree. Changes nothing except the remote-tracking refs (fetch)."""
    busy = busy_dirs()
    with ThreadPoolExecutor(8) as pool:
        items = [item for part in pool.map(lambda r: scan_repo(r, opt, busy), repos) for item in part]
    for item in [i for i in items if i["action"] == "remove"][opt.max:]:
        item.update(action="keep", reason=f"deferred: limit of {opt.max} removals per run reached", set_aside=[])
    return items


# --- acting ----------------------------------------------------------------

def trash_root():
    """Folder that holds the dated trash folders, and the prefix of their names."""
    if sys.platform == "darwin":
        return os.path.expanduser("~/.Trash"), "wt-sweep-"
    data = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(data, "wt-sweep"), ""


def prune(repo, paths):
    """`git worktree prune` for exactly these gone folders; it would otherwise drop every gone entry."""
    wanted = {os.path.realpath(p) for p in paths}
    others = [b["worktree"] for b in list_worktrees(repo)
              if "prunable" in b and "locked" not in b and os.path.realpath(b["worktree"]) not in wanted]
    held = []
    try:
        for p in others:
            must(repo.common, "worktree", "lock", "--reason", "wt_sweep: short hold", p)
            held.append(p)
        must(repo.common, "worktree", "prune")
    finally:
        for p in held:
            git(repo.common, "worktree", "unlock", p)


def move_to_trash(repo, item):
    root, prefix = trash_root()
    day = os.path.join(root, prefix + datetime.date.today().isoformat())
    os.makedirs(day, mode=0o700, exist_ok=True)
    name = f"{repo.name}__{os.path.basename(item['path'])}"
    n = 1
    while True:
        entry = os.path.join(day, name if n == 1 else f"{name}-{n}")
        try:
            os.mkdir(entry, 0o700)
            break
        except FileExistsError:
            n += 1
    manifest = {"repo": repo.common, "path": item["path"], "branch": item["branch"], "tip": item["tip"],
                "set_aside": item["set_aside"], "removed_at": datetime.datetime.now().isoformat(timespec="seconds")}
    with open(os.path.join(entry, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    checkout = os.path.join(entry, "checkout")
    try:
        os.rename(item["path"], checkout)
    except OSError as e:
        if e.errno != errno.EXDEV:
            shutil.rmtree(entry)  # holds only the manifest
            raise
        shutil.move(item["path"], checkout)  # other file system: copy first, then delete
    for rel in item["set_aside"]:
        dest = os.path.join(entry, "set-aside", rel)
        try:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            os.rename(os.path.join(checkout, rel), dest)
        except OSError:
            pass  # it stays in checkout/, where --restore looks as well
    return entry


def apply(repos, items, opt):
    """Act on a scan result. Every removal is judged again first. Returns False if something failed."""
    ok = True
    by_main = {r.main: r for r in repos}
    gone = {}
    for item in items:
        repo = by_main[item["repo"]]
        if item["action"] == "remove":
            try:
                blocks = list_worktrees(repo)
                i = next((n for n, b in enumerate(blocks) if b["worktree"] == item["path"]), None)
                if i is None:
                    item.update(action="prune", reason="meanwhile removed by another tool", set_aside=[])
                    continue
                fresh = judge(repo, blocks, i, opt, busy_dirs())
            except CheckFailed as e:
                item.update(action="keep", reason=f"check failed: {e}", set_aside=[])
                continue
            if fresh["action"] == "remove" and (fresh["tip"], fresh["branch"]) != (item["tip"], item["branch"]):
                fresh.update(action="keep", reason="branch tip moved since the scan", set_aside=[])
            item.update(fresh)
        if item["action"] == "remove":
            try:
                item["trash"] = move_to_trash(repo, item)
            except (OSError, shutil.Error) as e:
                ok = False
                item.update(action="keep", reason=f"moving to the trash failed: {e}")
                continue
        if item["action"] in ("remove", "prune"):
            gone.setdefault(item["repo"], []).append(item)
    for main_path, done in gone.items():
        try:
            prune(by_main[main_path], [i["path"] for i in done])
            for item in done:
                item["applied"] = True
        except CheckFailed as e:
            ok = False
            for item in done:
                item["reason"] += f"; git entry not pruned: {e}"
    return ok


def purge(days, act):
    """Trash folders of this script whose date is more than `days` days ago."""
    root, prefix = trash_root()
    if not os.path.isdir(root):
        return [], True
    items, ok = [], True
    for name in sorted(os.listdir(root)):
        m = re.fullmatch(re.escape(prefix) + DATE, name)
        path = os.path.join(root, name)
        if not m or os.path.islink(path) or not os.path.isdir(path):
            continue
        try:
            age = (datetime.date.today() - datetime.date.fromisoformat(m[1])).days
        except ValueError:
            continue
        if age <= days:
            continue
        item = {"path": path, "action": "purge", "reason": f"trash folder is {age} days old"}
        items.append(item)
        if act:
            try:
                for cur, _, _ in os.walk(path):
                    os.chmod(cur, 0o700)  # some caches are read-only folders
                shutil.rmtree(path)
                item["applied"] = True
            except OSError as e:
                ok = False
                item["reason"] += f"; failed: {e}"
    return items, ok


def restore(entry):
    """Recreate a removed worktree from its trash entry. The entry itself stays."""
    try:
        with open(os.path.join(entry, "manifest.json")) as f:
            m = json.load(f)
    except (OSError, ValueError) as e:
        fail(f"not a trash entry: {entry} ({e})")
    path, branch, repo = m["path"], m["branch"], Repo(m["repo"])
    checkout = os.path.join(entry, "checkout")
    if os.path.lexists(path):
        fail(f"nothing restored, path exists already: {path}", 1)
    try:
        prune(repo, [path])
        if git(repo.common, "rev-parse", "--verify", "-q", f"refs/heads/{branch}")[0] == 0:
            must(repo.common, "worktree", "add", path, branch)
        else:  # someone else deleted the branch
            must(repo.common, "worktree", "add", "-b", branch, path, m["tip"])
    except CheckFailed as e:
        fail(f"nothing restored: {e}\nThe files are still in {checkout}", 1)
    skipped = []
    for rel in m["set_aside"]:
        src = os.path.join(entry, "set-aside", rel)
        if not os.path.lexists(src):
            src = os.path.join(checkout, rel)  # the removal was interrupted
        dest = os.path.join(path, rel)
        if os.path.lexists(dest) or not os.path.lexists(src):
            skipped.append(rel)
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(src, dest, follow_symlinks=False)
    print(f"restored {path} [{branch}], {len(m['set_aside']) - len(skipped)} set-aside files copied back")
    for rel in skipped:
        print(f"  not copied (exists already or is missing in the trash): {rel}")
    if must(path, "rev-parse", "HEAD").strip() != m["tip"]:
        print(f"  note: the branch has moved since the removal, it was at {m['tip']}")
    return 1 if skipped else 0


# --- command line ----------------------------------------------------------

def load_paths(file, kind="settled"):
    ids = set()
    with open(os.path.expanduser(file), encoding="utf-8") as f:
        for line in filter(None, (raw.rstrip("\r\n") for raw in f)):
            found = identity(os.path.expanduser(line))
            if found:
                ids.add(found)
            else:
                print(f"wt_sweep: {kind} path does not exist (any more): {line}", file=sys.stderr)
    return ids


def count(text):
    n = int(text)
    if n < 0:
        raise argparse.ArgumentTypeError("must not be negative")
    return n


def parse_args(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", action="append", default=[], metavar="PATH", help="repository to check, repeatable")
    ap.add_argument("--root", action="append", default=[], metavar="DIR",
                    help="check all repositories up to two levels below DIR, repeatable")
    ap.add_argument("--apply", action="store_true", help="act; without it nothing is moved or deleted")
    ap.add_argument("--settled-threads", metavar="FILE",
                    help="worktree paths, one per line, whose threads are all settled: no idle time needed")
    ap.add_argument("--keep-worktrees", metavar="FILE",
                    help="worktree paths, one per line, that stay whatever else holds")
    ap.add_argument("--min-idle-days", type=float, default=3, metavar="N", help="for all others (default 3)")
    ap.add_argument("--max", type=count, default=50, metavar="N", help="removals per run (default 50)")
    ap.add_argument("--purge-older-than", type=count, metavar="DAYS",
                    help="also delete this script's own trash folders older than DAYS (with --apply)")
    ap.add_argument("--restore", metavar="ENTRY", help="recreate the worktree of this trash entry and exit")
    ap.add_argument("--no-fetch", dest="fetch", action="store_false", help="do not run git fetch first")
    ap.add_argument("--json", action="store_true", help="print a list with one object per worktree")
    ap.set_defaults(settled_ids=frozenset(), keep_ids=frozenset())
    opt = ap.parse_args(argv)
    if not (opt.repo or opt.root or opt.restore or opt.purge_older_than is not None):
        ap.error("one of --repo, --root, --restore or --purge-older-than is needed")
    return opt


def report(items, applied):
    titles = [("remove", "Moved to the trash" if applied else "Would move to the trash"),
              ("prune", "Git entry of a gone folder removed" if applied else "Would only remove the git entry"),
              ("purge", "Old trash folders deleted" if applied else "Would delete old trash folders"),
              ("keep", "Kept")]
    for action, title in titles:
        group = [i for i in items if i["action"] == action]
        if group:
            print(f"\n{title}: {len(group)}")
        for i in group:
            print(f"  {i['path']}" + (f" [{i['branch']}]" if i.get("branch") else "") + f": {i['reason']}")
            for rel in i.get("set_aside", []):
                print(f"      set aside: {rel}")
            if i.get("trash"):
                print(f"      undo: --restore '{i['trash']}'")
    if not applied:
        print("\nDry run, nothing was changed. --apply acts on this.")


def main(argv=None):
    opt = parse_args(argv)
    if sys.platform != "darwin" and not sys.platform.startswith("linux"):
        print("wt_sweep: platform not supported: reported as not cleaned", file=sys.stderr)
        return 3
    if git_version() < MIN_GIT:
        print("wt_sweep: git 2.38 or newer is needed: reported as not cleaned", file=sys.stderr)
        return 3
    sys.stdout.reconfigure(errors="backslashreplace")
    if opt.restore:
        return restore(os.path.abspath(os.path.expanduser(opt.restore)))
    try:
        if opt.settled_threads:
            opt.settled_ids = load_paths(opt.settled_threads)
        if opt.keep_worktrees:
            opt.keep_ids = load_paths(opt.keep_worktrees, "kept")
    except OSError as e:
        fail(f"list of worktrees not readable: {e}")
    repos = find_repos([os.path.expanduser(p) for p in opt.repo], [os.path.expanduser(p) for p in opt.root])
    items = scan(repos, opt)
    ok = apply(repos, items, opt) if opt.apply else True
    if opt.purge_older_than is not None:
        try:
            purged, purge_ok = purge(opt.purge_older_than, opt.apply)
        except OSError as e:
            print(f"wt_sweep: trash folder not readable, nothing purged: {e}", file=sys.stderr)
            purged, purge_ok = [], False
        items, ok = items + purged, ok and purge_ok
    if opt.json:
        json.dump(items, sys.stdout, indent=1)
        print()
    else:
        report(items, opt.apply)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
