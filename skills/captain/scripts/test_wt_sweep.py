#!/usr/bin/env python3
"""Tests for wt_sweep.py. Every test builds its own repositories in a temporary
folder, with a temporary HOME, so no real repository or trash is ever touched.

Run: python3 -m unittest skills/captain/scripts/test_wt_sweep.py -v
"""
import contextlib
import datetime
import errno
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import wt_sweep  # noqa: E402

SCRIPT = os.path.join(HERE, "wt_sweep.py")
MERGED = r"content is in origin/main \(ancestor\), thread settled"


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="wt-sweep-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.dir("home")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "XDG_"))}
        env.update(HOME=self.home, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
        patcher = mock.patch.dict(os.environ, env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", "remote.git")
        self.repo = os.path.join(self.tmp, "proj")
        self.git(self.tmp, "clone", "-q", "remote.git", "proj")
        self.git(self.repo, "checkout", "-q", "-B", "main")
        self.write(self.repo, ".gitignore", ".env\n*.log\nnode_modules/\ndata/\n/local/\n")
        self.write(self.repo, "a.txt", "one\n")
        self.commit(self.repo, "init")
        self.git(self.repo, "push", "-q", "-u", "origin", "main")
        self.git(self.repo, "remote", "set-head", "origin", "main")

    # helpers

    def dir(self, *parts):
        path = os.path.join(self.tmp, *parts)
        os.makedirs(path, exist_ok=True)
        return path

    def git(self, cwd, *args):
        return subprocess.run(["git", "-C", cwd, *args], check=True, capture_output=True, text=True).stdout.strip()

    def write(self, base, rel, text="x"):
        path = os.path.join(base, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def commit(self, cwd, message):
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-q", "-m", message)

    def worktree(self, name, commits=1):
        """Worktree on branch `name` with its own commits, not merged."""
        path = os.path.join(self.tmp, "wts", name)
        self.git(self.repo, "worktree", "add", "-q", "-b", name, path, "main")
        for n in range(commits):
            self.write(path, f"{name}.txt", f"{name} {n}\n")
            self.commit(path, f"{name} {n}")
        return path

    def merge(self, name):
        self.git(self.repo, "merge", "-q", "--ff-only", name)
        self.git(self.repo, "push", "-q", "origin", "main")

    def squash(self, name):
        self.git(self.repo, "merge", "-q", "--squash", name)
        self.git(self.repo, "commit", "-q", "-m", f"{name} (squashed)")
        self.git(self.repo, "push", "-q", "origin", "main")

    def merged(self, name):
        path = self.worktree(name)
        self.merge(name)
        return path

    def settled_file(self, *paths):
        self.write(self.tmp, "settled.txt", "".join(p + "\n" for p in paths))
        return os.path.join(self.tmp, "settled.txt")

    def run_script(self, *args, settled=(), cwd=None, code=0):
        cmd = [sys.executable, "-B", SCRIPT, *args]
        if settled:
            cmd += ["--settled-threads", self.settled_file(*settled)]
        r = subprocess.run(cmd, cwd=cwd or self.tmp, capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r

    def sweep(self, *args, settled=(), cwd=None, code=0):
        """Run on the test repository, results by path."""
        r = self.run_script("--repo", self.repo, "--json", *args, settled=settled, cwd=cwd, code=code)
        return {i["path"]: i for i in json.loads(r.stdout)}

    def age(self, path, days):
        gitdir = self.git(path, "rev-parse", "--absolute-git-dir")
        then = time.time() - days * 86400
        for name in ("index", "HEAD", "logs/HEAD"):
            os.utime(os.path.join(gitdir, name), (then, then))

    def registered(self):
        out = self.git(self.repo, "worktree", "list", "--porcelain")
        return [line[9:] for line in out.splitlines() if line.startswith("worktree ")]

    def assertRemoved(self, item, reason):
        self.assertEqual(item["action"], "remove", item)
        self.assertRegex(item["reason"], f"^{reason}$")
        self.assertTrue(item.get("applied"), item)
        self.assertFalse(os.path.lexists(item["path"]))
        self.assertNotIn(item["path"], self.registered())
        self.assertTrue(os.path.isdir(os.path.join(item["trash"], "checkout")))

    def assertKept(self, item, reason):
        """`reason` is the complete reason: nothing else may have saved the worktree."""
        self.assertEqual(item["action"], "keep", item)
        self.assertRegex(item["reason"], f"^{reason}$")
        self.assertTrue(os.path.isdir(item["path"]))
        self.assertIn(item["path"], self.registered())

    def snapshot(self):
        """Every path below the sandbox with type, size, mtime and content."""
        seen = {}
        for cur, dirs, files in os.walk(self.tmp):
            for name in dirs + files:
                path = os.path.join(cur, name)
                st = os.lstat(path)
                content = None
                if name in files and not os.path.islink(path):
                    with open(path, "rb") as f:
                        content = f.read()
                seen[path] = (st.st_mode, st.st_mtime_ns, content)
        return seen


class PlannedCases(Sandbox):
    """The 13 cases of plan 02-03."""

    def test_01_fast_forward_merge_is_removed(self):
        wt = self.merged("feat")
        item = self.sweep("--apply", settled=[wt])[wt]
        self.assertRemoved(item, MERGED)
        day = datetime.date.today().isoformat()
        place = f".Trash/wt-sweep-{day}" if sys.platform == "darwin" else f".local/share/wt-sweep/{day}"
        self.assertEqual(os.path.dirname(item["trash"]), os.path.join(self.home, place))
        self.assertTrue(os.path.isfile(os.path.join(item["trash"], "checkout", "feat.txt")))

    def test_02_squash_merge_counts_as_merged(self):
        wt = self.worktree("feat", commits=2)
        self.squash("feat")
        # The counter-example: `git cherry` sees both commits as missing in main.
        self.assertEqual(re.findall(r"^\+", self.git(self.repo, "cherry", "main", "feat"), re.M), ["+", "+"])
        item = self.sweep("--apply", settled=[wt])[wt]
        self.assertRemoved(item, r"content is in origin/main \(merging it changes nothing\), thread settled")

    def test_03_unmerged_is_kept(self):
        wt = self.worktree("feat")
        self.assertKept(self.sweep("--apply", settled=[wt])[wt], r"content is not in origin/main \(no PR data\)")

    def test_03b_squash_plus_later_commit_is_kept(self):
        wt = self.worktree("feat", commits=2)
        self.squash("feat")
        self.write(wt, "later.txt")
        self.commit(wt, "later")
        self.assertKept(self.sweep("--apply", settled=[wt])[wt], r"content is not in origin/main \(no PR data\)")

    def test_04_env_file_is_set_aside(self):
        wt = self.merged("feat")
        self.write(wt, ".env", "SECRET=1\n")
        self.write(wt, "data/deep/local.db", "db")
        self.write(wt, "node_modules/x/i.js")
        self.write(wt, "debug.log")
        self.assertEqual(self.git(wt, "status", "--porcelain"), "")  # clean for git, and still at risk
        item = self.sweep("--apply", settled=[wt])[wt]
        self.assertRemoved(item, MERGED + ", 2 ignored files set aside")
        aside = os.path.join(item["trash"], "set-aside")
        found = {os.path.relpath(os.path.join(c, f), aside) for c, _, fs in os.walk(aside) for f in fs}
        self.assertEqual(found, {".env", "data/deep/local.db"})
        with open(os.path.join(aside, ".env")) as f:
            self.assertEqual(f.read(), "SECRET=1\n")

    def test_04a_ignored_file_in_an_untracked_folder_counts_once(self):
        wt = self.merged("feat")
        self.write(wt, "sub/.env", "SECRET=1\n")
        item = self.sweep("--apply", settled=[wt])[wt]
        self.assertRemoved(item, MERGED + ", 1 ignored files set aside")
        with open(os.path.join(item["trash"], "set-aside", "sub/.env")) as f:
            self.assertEqual(f.read(), "SECRET=1\n")

    def test_04b_many_small_ignored_files_are_set_aside_and_come_back(self):
        # Two finished worktrees once stayed because of 34 and 35 tiny ignored files.
        for total in (35, wt_sweep.MAX_ASIDE_FILES):
            with self.subTest(files=total):
                wt = self.merged(f"feat-{total}")
                for n in range(total):
                    self.write(wt, f"data/{n % 7}/{n}.txt", f"content {n}\n")
                item = self.sweep("--apply", settled=[wt])[wt]
                self.assertRemoved(item, MERGED + f", {total} ignored files set aside")
                aside = os.path.join(item["trash"], "set-aside")
                self.assertEqual(sum(len(fs) for _, _, fs in os.walk(aside)), total)
                self.run_script("--restore", item["trash"])
                for n in range(total):
                    with open(os.path.join(wt, f"data/{n % 7}/{n}.txt")) as f:
                        self.assertEqual(f.read(), f"content {n}\n")

    def test_04c_too_many_ignored_files_are_kept(self):
        wt = self.merged("feat")
        total = wt_sweep.MAX_ASIDE_FILES + 1
        for n in range(total):
            self.write(wt, f"data/{n}.bin")
        self.assertKept(self.sweep("--apply", settled=[wt])[wt],
                        rf"too much to set aside \({total} ignored files, 0\.0 MB\)")
        self.assertEqual(len(os.listdir(os.path.join(wt, "data"))), total)

    def test_04d_total_size_counts_and_not_the_single_file(self):
        big = self.merged("big")
        self.write(big, "data/big.bin")
        os.truncate(os.path.join(big, "data/big.bin"), 30 * 1024 * 1024)
        several = self.merged("several")
        for n in range(3):
            self.write(several, f"data/{n}.bin")
            os.truncate(os.path.join(several, f"data/{n}.bin"), 7 * 1024 * 1024)
        items = self.sweep("--apply", settled=[big, several])
        self.assertKept(items[big], r"too much to set aside \(1 ignored files, 30\.0 MB\)")
        self.assertKept(items[several], r"too much to set aside \(3 ignored files, 21\.0 MB\)")
        self.assertEqual(len(os.listdir(os.path.join(several, "data"))), 3)

    def test_04e_exactly_the_size_limit_is_set_aside(self):
        wt = self.merged("feat")
        self.write(wt, "data/full.bin")
        os.truncate(os.path.join(wt, "data/full.bin"), wt_sweep.MAX_ASIDE_BYTES)
        self.assertRemoved(self.sweep("--apply", settled=[wt])[wt], MERGED + ", 1 ignored files set aside")

    def test_05_untracked_file_is_kept(self):
        wt = self.merged("feat")
        self.write(wt, "notes.md")
        self.assertKept(self.sweep("--apply", settled=[wt])[wt], "1 untracked files")

    def test_05b_uncommitted_change_is_kept(self):
        wt = self.merged("feat")
        self.write(wt, "a.txt", "changed\n")
        self.assertKept(self.sweep("--apply", settled=[wt])[wt], "1 uncommitted changes")

    def test_06_running_process_is_kept(self):
        # Folder name with space and umlaut: lsof escapes such names.
        wt = self.merged("feat")
        odd = os.path.join(self.tmp, "wts", "mit Lücke")
        self.git(self.repo, "worktree", "move", wt, odd)
        sub = os.path.join(odd, "node_modules")
        os.makedirs(sub)
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"], cwd=sub)
        try:
            for locale in ("en_US.UTF-8", "C"):  # C: as in ssh commands and scheduled jobs
                with mock.patch.dict(os.environ, LC_ALL=locale):
                    self.assertKept(self.sweep("--apply", settled=[odd])[odd], "a process is running in it")
        finally:
            proc.kill()
            proc.wait()
        self.assertRemoved(self.sweep("--apply", settled=[odd])[odd], MERGED)

    def test_07_idle_rule_only_for_unsettled_threads(self):
        wt = self.merged("feat")
        self.assertKept(self.sweep("--apply")[wt], r"thread not listed as settled and last active 0\.0 days ago")
        self.assertRemoved(self.sweep("--apply", settled=[wt])[wt], MERGED)

    def test_07b_unsettled_but_idle_is_removed(self):
        wt = self.merged("feat")
        self.age(wt, 5)
        self.sweep()  # a dry run must not reset the idle clock
        self.assertRemoved(self.sweep("--apply")[wt], r"content is in origin/main \(ancestor\), idle for 5\.0 days")

    def test_07c_keep_list_beats_idle_and_settled(self):
        idle, settled, free = self.merged("one"), self.merged("two"), self.merged("three")
        for wt in (idle, settled, free):
            self.age(wt, 30)
        self.write(self.tmp, "keep.txt", f"{idle}\n{settled}\n")
        items = self.sweep("--apply", "--keep-worktrees", os.path.join(self.tmp, "keep.txt"), settled=[settled])
        self.assertKept(items[idle], "listed in --keep-worktrees")
        self.assertKept(items[settled], "listed in --keep-worktrees")
        self.assertRemoved(items[free], r"content is in origin/main \(ancestor\), idle for 30\.\d days")
        self.run_script("--repo", self.repo, "--apply", "--keep-worktrees", "/no/such/file", code=2)

    def test_08_main_locked_and_own_worktree_are_kept(self):
        locked, own = self.merged("locked"), self.merged("own")
        self.git(self.repo, "worktree", "lock", locked)
        items = self.sweep("--apply", settled=[self.repo, locked, own], cwd=own)
        self.assertKept(items[self.repo], "main checkout")
        self.assertKept(items[locked], "locked")
        self.assertKept(items[own], "this script runs in it")

    def test_09_branch_stays_and_restore_brings_everything_back(self):
        wt = self.merged("feat")
        tip = self.git(wt, "rev-parse", "HEAD")
        self.write(wt, ".env", "SECRET=1\n")
        os.chmod(os.path.join(wt, ".env"), 0o600)
        self.write(wt, "data/deep/local.db", "db")
        item = self.sweep("--apply", settled=[wt])[wt]
        self.assertRemoved(item, MERGED + ", 2 ignored files set aside")
        self.assertEqual(self.git(self.repo, "rev-parse", "refs/heads/feat"), tip)

        out = self.run_script("--restore", item["trash"]).stdout
        self.assertIn("2 set-aside files copied back", out)
        self.assertIn(wt, self.registered())
        self.assertEqual(self.git(wt, "symbolic-ref", "--short", "HEAD"), "feat")
        self.assertEqual(self.git(wt, "rev-parse", "HEAD"), tip)
        self.assertEqual(self.git(wt, "status", "--porcelain"), "")
        with open(os.path.join(wt, ".env")) as f:
            self.assertEqual(f.read(), "SECRET=1\n")
        self.assertEqual(os.stat(os.path.join(wt, ".env")).st_mode & 0o777, 0o600)
        self.assertTrue(os.path.isfile(os.path.join(wt, "data/deep/local.db")))
        # A second restore must not overwrite the first.
        self.assertIn("path exists already", self.run_script("--restore", item["trash"], code=1).stderr)

    def test_09b_restore_after_someone_deleted_the_branch(self):
        wt = self.merged("feat")
        item = self.sweep("--apply", settled=[wt])[wt]
        self.git(self.repo, "branch", "-D", "feat")
        self.run_script("--restore", item["trash"])
        self.assertEqual(self.git(wt, "rev-parse", "feat"), item["tip"])

    def test_10_dry_run_changes_nothing(self):
        done, open_ = self.merged("done"), self.worktree("open")
        gone = self.merged("gone")
        shutil.rmtree(gone)
        self.write(done, ".env")
        settled = self.settled_file(done, open_)
        old = os.path.join(self.home, ".Trash/wt-sweep-2020-01-01" if sys.platform == "darwin"
                           else ".local/share/wt-sweep/2020-01-01")
        os.makedirs(old)
        before = self.snapshot()
        r = self.run_script("--repo", self.repo, "--json", "--no-fetch", "--settled-threads", settled,
                            "--purge-older-than", "30")
        self.assertEqual(self.snapshot(), before)
        actions = {i["path"]: i["action"] for i in json.loads(r.stdout)}
        self.assertEqual(actions, {self.repo: "keep", done: "remove", open_: "keep", gone: "prune", old: "purge"})

    def in_process(self, *args):
        opt = wt_sweep.parse_args(["--repo", self.repo, *args])
        opt.settled_ids = wt_sweep.load_paths(opt.settled_threads)
        return opt, wt_sweep.find_repos(opt.repo, [])

    def test_11_moved_tip_is_kept(self):
        wt = self.merged("feat")
        opt, repos = self.in_process("--settled-threads", self.settled_file(wt))
        items = wt_sweep.scan(repos, opt)
        self.assertEqual([i["action"] for i in items], ["keep", "remove"])
        # The new tip is merged too, so only the comparison of the tips can save it.
        self.git(wt, "reset", "-q", "--hard", "HEAD~1")
        wt_sweep.apply(repos, items, opt)
        self.assertKept(items[1], "branch tip moved since the scan")

    def test_11b_file_added_after_the_scan_is_kept(self):
        wt = self.merged("feat")
        opt, repos = self.in_process("--settled-threads", self.settled_file(wt))
        items = wt_sweep.scan(repos, opt)
        self.write(wt, "late.md")
        wt_sweep.apply(repos, items, opt)
        self.assertKept(items[1], "1 untracked files")

    def test_12_limit_per_run(self):
        one, two = self.merged("one"), self.merged("two")
        items = self.sweep("--apply", "--max", "1", settled=[one, two])
        self.assertRemoved(items[one], MERGED)
        self.assertKept(items[two], "deferred: limit of 1 removals per run reached")

    def test_13_purge_only_old_trash_folders(self):
        root = self.dir("home", ".Trash" if sys.platform == "darwin" else ".local/share/wt-sweep")
        prefix = "wt-sweep-" if sys.platform == "darwin" else ""

        def day(n):
            return prefix + (datetime.date.today() - datetime.timedelta(days=n)).isoformat()
        others = ["holiday.txt", "2020-01-01-photos", "wt-sweep-old", "wt-sweep-2020-13-45"]
        for name in [day(31), day(30), day(0), *others]:
            self.write(os.path.join(root, name), "entry/checkout/f")
        os.symlink(self.repo, os.path.join(root, prefix + "2020-01-01"))
        os.chmod(os.path.join(root, day(31), "entry"), 0o500)  # read-only cache folder
        r = self.run_script("--purge-older-than", "30", "--apply", "--json")
        self.assertEqual([i["path"] for i in json.loads(r.stdout)], [os.path.join(root, day(31))])
        self.assertEqual(set(os.listdir(root)), {day(30), day(0), prefix + "2020-01-01", *others})
        self.assertTrue(os.path.isfile(os.path.join(self.repo, "a.txt")))


class FurtherCases(Sandbox):
    """Findings of phase 1, and conditions beyond the plan."""

    def test_missing_folder_only_loses_its_git_entry(self):
        gone, kept = self.merged("gone"), self.worktree("kept")
        shutil.rmtree(gone)
        items = self.sweep("--apply", settled=[gone, kept])
        self.assertEqual((items[gone]["action"], items[gone]["reason"], items[gone]["applied"]),
                         ("prune", "folder is already gone, only the git entry is left", True))
        self.assertNotIn(gone, self.registered())
        self.assertIn(kept, self.registered())
        self.git(self.repo, "rev-parse", "refs/heads/gone")
        self.assertFalse(os.path.exists(os.path.join(self.home, ".Trash")))

    def test_folder_vanishing_after_the_scan(self):
        wt = self.merged("feat")
        opt = wt_sweep.parse_args(["--repo", self.repo, "--settled-threads", self.settled_file(wt)])
        opt.settled_ids = wt_sweep.load_paths(opt.settled_threads)
        repos = wt_sweep.find_repos(opt.repo, [])
        items = wt_sweep.scan(repos, opt)
        shutil.rmtree(wt)
        self.assertTrue(wt_sweep.apply(repos, items, opt))
        self.assertEqual(items[1]["action"], "prune")
        self.assertNotIn(wt, self.registered())

    def test_folder_without_git_link_is_kept_with_its_entry(self):
        broken, gone = self.merged("broken"), self.merged("gone")
        os.remove(os.path.join(broken, ".git"))
        shutil.rmtree(gone)
        items = self.sweep("--apply", settled=[broken])
        self.assertKept(items[broken], "folder exists but is no longer a working checkout of this repository")
        self.assertNotIn(gone, self.registered())  # pruned, although `broken` counts as prunable for git
        self.assertNotIn("locked", self.git(self.repo, "worktree", "list", "--porcelain"))

    def test_unmounted_drive_is_not_a_gone_folder(self):
        self.assertTrue(wt_sweep.volume_missing("/Volumes/no-such-drive-x/repo/wt" if sys.platform == "darwin"
                                                else "/mnt/no-such-drive-x/repo/wt"))
        self.assertFalse(wt_sweep.volume_missing(os.path.join(self.tmp, "no", "such")))

    def test_unsupported_platform_ends_cleanly(self):
        err = io.StringIO()
        with mock.patch.object(sys, "platform", "win32"), contextlib.redirect_stderr(err):
            self.assertEqual(wt_sweep.main(["--repo", self.repo, "--apply"]), 3)
        self.assertEqual(err.getvalue(), "wt_sweep: platform not supported: reported as not cleaned\n")

    def fake_gh(self, answer):
        """A `gh` that logs its arguments and prints a fixed answer."""
        bin_dir = self.dir("bin")
        self.write(bin_dir, "gh", f"#!/bin/sh\necho \"$@\" >> '{self.tmp}/gh.log'\ncat <<'EOF'\n{answer}\nEOF\n")
        os.chmod(os.path.join(bin_dir, "gh"), 0o755)
        os.environ["PATH"] = bin_dir + os.pathsep + os.environ["PATH"]
        self.git(self.repo, "remote", "set-url", "origin", "https://github.com/example/proj.git")

    def squash_then_overwrite(self):
        """Merged by squash, then main changed the same lines: git alone cannot prove the merge."""
        wt = self.worktree("feat", commits=2)
        self.squash("feat")
        self.write(self.repo, "feat.txt", "rewritten\n")
        self.commit(self.repo, "rewrite")
        self.git(self.repo, "push", "-q", "origin", "main")
        return wt, self.git(wt, "rev-parse", "HEAD")

    def test_squash_overwritten_later_is_kept_without_forge(self):
        wt, _ = self.squash_then_overwrite()
        self.assertKept(self.sweep("--apply", settled=[wt])[wt], r"content is not in origin/main \(no PR data\)")

    def test_merged_pr_with_the_same_tip_counts(self):
        wt, tip = self.squash_then_overwrite()
        self.fake_gh(json.dumps([{"headRefOid": tip, "baseRefName": "main"}]))
        self.assertRemoved(self.sweep("--apply", "--no-fetch", settled=[wt])[wt],
                           r"content is in origin/main \(merged PR\), thread settled")
        with open(os.path.join(self.tmp, "gh.log")) as f:
            self.assertIn("--state merged --head feat ", f.read())

    def test_merged_pr_with_other_tip_or_other_base_does_not_count(self):
        wt, tip = self.squash_then_overwrite()
        parent = self.git(wt, "rev-parse", "HEAD~1")
        self.fake_gh(json.dumps([{"headRefOid": parent, "baseRefName": "main"},
                                 {"headRefOid": tip, "baseRefName": "stacked-below"}]))
        self.assertKept(self.sweep("--apply", "--no-fetch", settled=[wt])[wt],
                        r"content is not in origin/main \(no merged PR has this tip\)")

    def test_env_in_a_tracked_build_folder_is_set_aside(self):
        self.write(self.repo, "build/Dockerfile")
        self.commit(self.repo, "build folder with sources")
        self.git(self.repo, "push", "-q", "origin", "main")
        wt = self.merged("feat")
        self.write(wt, "build/.env", "SECRET=1\n")
        item = self.sweep("--apply", settled=[wt])[wt]
        self.assertRemoved(item, MERGED + ", 1 ignored files set aside")
        self.assertEqual(item["set_aside"], ["build/.env"])

    def test_nested_worktree_and_nested_repository_are_kept(self):
        outer, other = self.merged("outer"), self.merged("other")
        inner = os.path.join(outer, "local", "inner")
        self.git(self.repo, "worktree", "add", "-q", "-b", "inner", inner, "main")
        self.git(self.tmp, "init", "-q", os.path.join(other, "local", "clone"))
        items = self.sweep("--apply", settled=[outer, other])
        self.assertKept(items[outer], "contains another worktree or repository")
        self.assertKept(items[other], "contains another worktree or repository")

    def test_detached_protected_hidden_and_mid_merge_are_kept(self):
        detached, hidden, mid = self.merged("detached"), self.merged("hidden"), self.merged("mid")
        self.git(detached, "checkout", "-q", "--detach")
        release = self.merged("release-1")
        self.git(hidden, "update-index", "--assume-unchanged", "a.txt")
        self.write(hidden, "a.txt", "local only\n")
        self.git(mid, "checkout", "-q", "-b", "side", "HEAD~1")
        self.git(mid, "commit", "-q", "--allow-empty", "-m", "side")
        self.git(mid, "checkout", "-q", "mid")
        self.git(mid, "merge", "-q", "--no-commit", "--no-ff", "side")
        self.assertEqual(self.git(hidden, "status", "--porcelain") + self.git(mid, "status", "--porcelain"), "")
        items = self.sweep("--apply", settled=[detached, hidden, mid, release])
        self.assertKept(items[detached], r"no branch checked out \(detached HEAD\)")
        self.assertKept(items[release], "protected branch release-1")
        self.assertKept(items[hidden], r"1 files hidden from git status \(assume-unchanged or skip-worktree\)")
        self.assertKept(items[mid], "a merge, rebase or similar is in progress")

    def test_initialised_submodule_is_kept(self):
        self.git(self.repo, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add",
                 os.path.join(self.tmp, "remote.git"), "sub")
        self.commit(self.repo, "submodule")
        self.git(self.repo, "push", "-q", "origin", "main")
        empty, filled = self.merged("empty"), self.merged("filled")
        self.git(filled, "-c", "protocol.file.allow=always", "submodule", "--quiet", "update", "--init")
        items = self.sweep("--apply", settled=[empty, filled])
        self.assertRemoved(items[empty], MERGED)
        self.assertKept(items[filled], "contains an initialised submodule")

    def test_unknown_process_state_keeps_everything(self):
        wt = self.merged("feat")
        opt = wt_sweep.parse_args(["--repo", self.repo, "--settled-threads", self.settled_file(wt)])
        opt.settled_ids = wt_sweep.load_paths(opt.settled_threads)
        with mock.patch.object(wt_sweep, "busy_dirs", return_value=None):
            items = wt_sweep.scan(wt_sweep.find_repos(opt.repo, []), opt)
        self.assertKept(items[1], "running processes could not be checked")

    def test_failed_move_keeps_the_worktree(self):
        wt = self.merged("feat")
        parent = os.path.dirname(wt)
        os.chmod(parent, 0o500)
        try:
            item = self.sweep("--apply", settled=[wt], code=1)[wt]
        finally:
            os.chmod(parent, 0o700)
        self.assertKept(item, "moving to the trash failed: .*")
        self.assertEqual(self.git(wt, "status", "--porcelain"), "")

    def test_trash_on_another_file_system(self):
        wt = self.merged("feat")
        self.write(wt, ".env", "SECRET=1\n")
        opt = wt_sweep.parse_args(["--repo", self.repo, "--settled-threads", self.settled_file(wt)])
        opt.settled_ids = wt_sweep.load_paths(opt.settled_threads)
        repos = wt_sweep.find_repos(opt.repo, [])
        items = wt_sweep.scan(repos, opt)
        real = os.rename

        def rename(src, dst, **kw):
            if src == wt:
                raise OSError(errno.EXDEV, "Invalid cross-device link")
            return real(src, dst, **kw)
        with mock.patch.object(os, "rename", rename):
            self.assertTrue(wt_sweep.apply(repos, items, opt))
        self.assertRemoved(items[1], MERGED + ", 1 ignored files set aside")
        self.assertTrue(os.path.isfile(os.path.join(items[1]["trash"], "checkout", "feat.txt")))
        self.assertTrue(os.path.isfile(os.path.join(items[1]["trash"], "set-aside", ".env")))

    def test_root_finds_repositories_and_wrong_usage_is_refused(self):
        wt = self.merged("feat")
        r = self.run_script("--root", self.tmp, "--json")
        self.assertEqual({i["path"] for i in json.loads(r.stdout)}, {self.repo, wt})
        self.run_script(code=2)
        self.run_script("--repo", self.home, code=2)
        self.run_script("--repo", self.repo, "--settled-threads", "/no/such/file", code=2)
        self.run_script("--restore", self.home, code=2)


if __name__ == "__main__":
    unittest.main()
