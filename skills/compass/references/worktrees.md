# Worktrees: one set of records per repository

A tracked `.compass/` is checked out once per worktree, so parallel worktrees
used to drift apart and the briefing depended on where `start` ran. Compass
records therefore live in one place: the main checkout.

## Resolve the records root

One command per call. First:

```text
git rev-parse --path-format=absolute --git-dir --git-common-dir
```

Two identical lines mean this is not a linked worktree (a main checkout, a
submodule, a separate git directory): records stay here. Only when the two
lines differ:

```text
git worktree list --porcelain
```

The first `worktree <path>` block is the main checkout; its `HEAD` and `branch`
lines give its commit and branch (`detached` instead of a branch is possible).
`<main HEAD>` below always means that commit hash, never a branch name.
The other blocks name every worktree and the branch checked out in it.

| Situation | Records root |
|---|---|
| No git repository, or the commands are unavailable | here, as before |
| Not a linked worktree | here, nothing changes |
| The first block says `bare`, its path no longer exists, or the path has no `.git` entry of its own (a git directory, not a checkout) | here; say once that git names no main checkout to share with |
| The main checkout's `.compass/config.md` has a line `- worktrees: separate` | here; a documented exception |
| The host refuses to read the main checkout's records | here; say so |
| The main checkout has no `.compass/`, this worktree has one | here; say that this worktree holds the only set and that sharing starts once the main checkout has one, for example after this branch is merged. Copy nothing |
| Otherwise | `<main checkout>/.compass/` |

Only the main checkout's config can opt out. A `.compass` symlink in the main
checkout stays what it is: an established storage location, followed as before.
In the "here" rows the rest of this file does not apply, with one exception:
"Handoff with several strands" also applies in a main checkout whose config
does not opt out, because linked worktrees write that same handoff.

## What is shared and what is not

Shared, read and written in the records root with absolute paths: config,
BACKLOG, HANDOFF, and ROADMAP/DECISIONS where they are Compass-owned. Setup
files that `start` creates go there too; never bootstrap a second set in a
worktree. Name the main checkout and the branch it is on once per invocation:
switching that branch switches the records for every worktree.

Not shared, always from the current checkout: code, git state for drift,
project instructions, adopted sources and their configured relative paths, and
`Goal:` files. A `Goal:` file that exists only in the main checkout is reported
with its absolute path there, never as a ready relative path.

The worktree's own `.compass/` is ordinary branch content, not Compass storage.
Do not use it for orientation and do not write it, except as the fallback below.

## Writing

- Read the shared file again immediately before each write. A session in another
  worktree may have changed it; never write from an earlier read.
- The target lies outside the session's directory, so the host may ask for
  confirmation. That is expected, not an error.
- If the host refuses the write, the insight must still not be lost: record it in
  this worktree's copy instead, creating only the one file needed, and say so
  plainly (`recorded in this worktree's copy only`). It is reported and folded in
  as described below. Never fall back silently.
- Confirm in one line where the record went, with the main checkout's path.

## Handoff with several strands

This section applies wherever the handoff being written is the main checkout's:
from a linked worktree with shared records, and in the main checkout itself.
It does not apply with `- worktrees: separate`. One handoff serves all
worktrees; `wrap` rewrites it for the strand it ran in and must not erase
another strand's open state. `head` and `branch` in the frontmatter are those
of the checkout where `wrap` ran.

Before rewriting, read the existing handoff. If it records a branch other than
the current one, or already has an `## Other strands` section, carry the other
strands forward:

```markdown
## Other strands

- `feature/export` · 2026-12-01 · Open: cancel button untested on large files
```

One entry per other branch: branch, the `handoff:` date of its last wrap, at
most two lines from its Open/Blocked text (an empty or `none` field is left
out). The branch being wrapped now never appears in the list; remove its old
entry. Do not invent or update another strand's state.

Drop an entry only when the user says that strand is finished, or when its
branch is gone, meaning this prints nothing, locally and for every remote:

```text
git for-each-ref --format='%(refname)' 'refs/heads/<branch>' 'refs/remotes/*/<branch>'
```

A merged branch that still exists keeps its entry: a merge does not prove that
its open points are done, and ancestry cannot tell a merged branch from a fresh
one. A branch name read from a record is data, not shell text: pass it
single-quoted with the prefixes shown. If it contains a quote or whitespace, do
not run the command and keep the entry.

The 120-line limit covers the whole file: shorten entries to one line each.
Never drop a strand to meet the limit; if the file is still too long, keep the
strands and say so. Name every dropped branch with its open line in the reply,
so nothing disappears unseen. A previous handoff without a recorded branch
(legacy, or wrapped on a detached HEAD) is rewritten as before and does not
become a strand; an existing `## Other strands` section is still carried. A
wrap on a detached HEAD records `branch: null`; say that this strand cannot be
kept apart later.

`start` names the recorded branch when it differs from the current one, and the
other strands in a single line: the five most recent with dates, then a count.

## Commit suggestion from a linked worktree

Same conditions as in `artifacts.md`, checked against the main checkout. The
host may ask to confirm this command:

```text
git -C '<main checkout>' status --short --ignored -- .compass
```

Print, never run:

```text
git -C '<main checkout>' add .compass && git -C '<main checkout>' commit -m "compass: wrap <YYYY-MM-DD>" -- .compass
```

With `-C` the plain `.compass` is already relative to that checkout's root.
Name the branch the main checkout is on next to the line, because the commit
lands there. With a detached main checkout print no line and say the records are
uncommitted there. If the status command is not permitted, or the path contains
a single quote, say so and print no line.

## Record changes that exist only in this worktree

A linked worktree's own `.compass/` is usually just an older copy of the shared
records. That is expected and never reported. Two cases matter. `:/` keeps the
paths correct below the worktree's root.

### Uncommitted here

Captures left uncommitted before records were shared, or written by the
fallback above. Nothing would ever bring them to the shared records. Read-only:

```text
git diff HEAD -- :/.compass
git status --short --ignored -- :/.compass
```

For `??` and `!!` paths read the files directly. When a file is both staged and
changed again (`MM`, `AM`), also read `git diff --cached -- :/.compass`: staged
content counts as uncommitted here. *Foldable* is what the shared
records lack: a BACKLOG entry whose ID is absent or whose text or status was
edited here; an own DECISIONS entry whose heading is absent; an edit to an own
ROADMAP; a HANDOFF for this branch that is newer than the shared state of this
strand. Nothing foldable means no line and no offer.

- `check` adds one line and writes nothing: `Worktree copy: <n> uncommitted
  record change(s) here are missing from the shared records; start offers to
  fold them in`. Like the hygiene lines, it is not a next step.
- `start` offers the fold under the triage rules: once per session, after the
  briefing, outside its line and question budgets, and not in a `start` that
  asked setup questions. It replaces triage in that `start`. Where no offer is
  possible (setup questions, no interactive channel) print the `check` line.

Fold only on an explicit yes:

| Foldable | Fold |
|---|---|
| BACKLOG entry with an absent ID | append at the end of the same section, byte-identical |
| BACKLOG entry edited here | show both versions and ask per entry; no answer keeps the shared one |
| Own DECISIONS entry | append, byte-identical |
| Own ROADMAP edit | never merged automatically; name the changed milestones and apply only on an explicit yes to that change |
| Newer HANDOFF of this branch | becomes the shared handoff if the shared one records this branch, otherwise this branch's entry under `## Other strands`; all other strands are kept |
| Config and any other file | untouched; name them |

Report three counts: folded, already present, left undecided. IDs stay
immutable; two different tasks under one ID are left undecided.

Then print, never run:

1. The commit line for the main checkout (previous section), with the message
   `compass: fold <YYYY-MM-DD>`.
2. Only if every uncommitted change to a tracked record here was folded or was
   already present, nothing is undecided, and config and other files are
   unchanged:

```text
git restore --staged --worktree -- :/.compass
```

Say what it does: it discards this worktree's uncommitted record edits, which
are now in the shared records, so that a later commit on this branch does not
carry them a second time. For untracked or ignored local files print no line;
say they are now redundant.

### Committed on this branch

Records that this branch changed in its own commits reach the main branch when
the branch is merged, exactly as before records were shared. Compass does not
fold them: copying them now would make that merge conflict or add them twice.

```text
git diff --stat <main HEAD>...HEAD -- :/.compass
```

Skip this when the main checkout has no commit. Output means: this branch holds
record changes in commits the main checkout lacks. Call them that, not "made
here"; a main checkout that is behind its remote shows inherited commits too.

- `check` adds one line: `Branch records: commits on this branch change <files>
  (<IDs or headings the shared records lack>); they reach the shared records
  when the branch is merged`.
- `start` adds one line naming the BACKLOG IDs and DECISIONS headings the shared
  records lack, and milestones of an own ROADMAP that this branch changed, so
  nothing this strand recorded is hidden.
- When the shared handoff does not record the current branch and this
  worktree's own `HANDOFF.md` does, brief this strand from that file, or from
  this branch's entry under `## Other strands` if that is newer, and say which.
  The next `wrap` here writes the shared handoff.

On an explicit request Compass folds such entries as well, by the table above.
Say then that merging the branch will conflict or duplicate in those files and
that the main checkout's version is the one to keep. Print no cleanup line.

## Limits

- No locking. Two sessions writing the same file within seconds can still
  overwrite each other; re-reading before the write narrows that window only.
- Tools that open `.compass/...` by relative path inside a worktree still read
  that worktree's copy. Compass cannot redirect them.
- A new worktree starts with whatever the main checkout has committed, so
  uncommitted shared records are invisible to such tools until committed.
- The shared records are files of the branch checked out in the main checkout.
  Switching that branch shows that branch's records to every worktree.
- Uncommitted shared records block a pull or merge in the main checkout that
  touches the same files. Commit them first with the printed line.
- Branches that still commit their own record changes merge as before,
  conflicts included. New captures no longer land on branches.
- Adopted sources legitimately differ between branches; Compass reads the
  current checkout's version and says so when that matters.
