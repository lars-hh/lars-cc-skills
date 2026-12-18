# Worktrees: one set of records per repository

A tracked `.compass/` is checked out once per worktree, so parallel worktrees
used to drift apart and the briefing depended on where `start` ran. Compass
records therefore live in one place: the main checkout.

## Resolve the records root

One command per call:

```text
git rev-parse --show-toplevel
git worktree list --porcelain
```

The first `worktree <path>` block of the list is the main checkout; its `HEAD`
and `branch` lines give its commit and branch (`detached` instead of a branch
is possible). Compare paths after resolving symlinks.

| Situation | Records root |
|---|---|
| No git repository, or the commands are unavailable | here, as before |
| This checkout is the main checkout | here, nothing changes |
| The first block says `bare`, or its path no longer exists | here; say once that no main checkout exists |
| The main checkout's `.compass/config.md` has a line `- worktrees: separate` | here; a documented exception |
| Otherwise: a linked worktree | `<main checkout>/.compass/` |

Only the main checkout's config can opt out. A `.compass` symlink in the main
checkout stays what it is: an established storage location, followed as before.
In every "here" row the rest of this file does not apply.

## What is shared and what is not

Shared, read and written in the records root with absolute paths: config,
BACKLOG, HANDOFF, and ROADMAP/DECISIONS where they are Compass-owned. Setup
files that `start` creates go there too; never bootstrap a second set in a
worktree.

Not shared, always from the current checkout: code, git state for drift,
project instructions, adopted sources and their configured relative paths, and
`Goal:` files. A `Goal:` path missing here is looked up in the main checkout
before it counts as a gap.

The worktree's own `.compass/` is ordinary branch content, not Compass storage.
Do not read it for orientation and do not write it, except as the fallback below.

## Writing

- Read the shared file again immediately before each write. A session in another
  worktree may have changed it; never write from an earlier read.
- The target lies outside the session's directory, so the host may ask for
  confirmation. That is expected, not an error.
- If the host refuses the write, the insight must still not be lost: record it in
  this worktree's copy instead and say so plainly (`recorded in this worktree's
  copy only`). The differing copy is then reported and folded in as described
  below. Never fall back silently.
- Confirm in one line where the record went, with the main checkout's path.

## Handoff with several strands

One shared handoff serves all worktrees. `wrap` rewrites it for the strand it
ran in and must not erase another strand's open state. `head` and `branch` in
the frontmatter are those of the checkout where `wrap` ran.

Before rewriting, read the existing handoff. If it records a different branch,
or already has an `## Other strands` section, carry those strands forward:

```markdown
## Other strands

- `feature/export` · 2026-12-01 · Open: cancel button untested on large files
```

One entry per branch: branch, date of its last wrap, at most two lines taken
from its Open/Blocked text. Do not invent or update another strand's state.
Drop an entry when its branch no longer exists, is merged into the main
checkout's HEAD, or the user says it is finished:

```text
git rev-parse --verify --quiet refs/heads/<branch>
git merge-base --is-ancestor <branch> <main HEAD>
```

Keep at most five entries, newest first; summarize more as `<n> older strands
omitted`. The 120-line limit covers the whole file. A previous handoff without a
recorded branch is rewritten as before; nothing is carried forward from it.
The rule applies in the main checkout as well once strands are listed.

`start` names the recorded branch when it differs from the current one and
lists the other strands in one line each, inside the 12-line budget.

## Commit suggestion from a linked worktree

Same conditions as in `artifacts.md`, checked against the main checkout:

```text
git -C "<main checkout>" status --short --ignored -- .compass
```

Print, never run:

```text
git -C "<main checkout>" add .compass && git -C "<main checkout>" commit -m "compass: wrap <YYYY-MM-DD>" -- .compass
```

Name the branch the main checkout is on next to the line, because the commit
lands there. With a detached main checkout print no line and say the records are
uncommitted there. If the status command is not permitted, say so and print no line.

## A worktree copy that differs

A linked worktree may still carry record changes the shared set lacks: captures
made before records were shared, or made through the fallback above. Detect:

```text
git status --short -- .compass
git log --format='%h %cs %s' -21 <main HEAD>..HEAD -- .compass
```

Output from either command, or a local `.compass/` while the main checkout has
none, means the copy may differ. Commits alone prove nothing after a squash
merge; content decides. This is a coverage note, never drift.

- `check` adds one line and writes nothing:
  `Worktree copy: <n> commits, <m> uncommitted paths touch .compass on <branch>; start offers to fold them in`
- `start` offers the fold once per session, after the briefing and outside its
  line and question budgets. A `start` that offers the fold skips triage.
  Without an interactive channel, print the `check` line instead.

Fold only on an explicit yes, by content:

| Local record | Fold |
|---|---|
| BACKLOG entry whose ID is absent from the shared backlog | append to the same section, byte-identical |
| BACKLOG entry whose ID exists with different text or status | list (at most five, then a count), ask once which side wins; no answer keeps the shared entry |
| Own DECISIONS entry whose heading is absent | append, byte-identical |
| Own ROADMAP that differs | never merged automatically; name the differing milestones and apply a change only on an explicit yes to that change |
| HANDOFF recording an unmerged branch | one entry under `## Other strands` |
| Config and any other file | untouched; name files that exist only locally |

Report three counts: folded, already present, left undecided. IDs stay
immutable; an ID collision between two different tasks is left undecided.

When nothing is left undecided and the worktree has no uncommitted record
changes that were not folded, print, never run, the line that aligns the branch
copy, so a later merge does not add folded entries a second time:

```text
git restore --source=<main HEAD> -- .compass && git commit -m "compass: records live in the main checkout" -- .compass
```

Say that it discards this branch's own record edits. Otherwise print no line.

## Limits

- No locking. Two sessions writing the same file within seconds can still
  overwrite each other; re-reading before the write narrows that window only.
- Tools that open `.compass/...` by relative path inside a worktree still read
  that worktree's copy. Compass cannot redirect them.
- A new worktree starts with whatever the main checkout has committed, so
  uncommitted shared records are invisible to such tools until committed.
- Adopted sources legitimately differ between branches; Compass reads the
  current checkout's version and says so when that matters.
