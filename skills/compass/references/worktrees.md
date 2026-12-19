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
| The first block says `bare`, or its path no longer exists | here; say once that no main checkout exists |
| The main checkout's `.compass/config.md` has a line `- worktrees: separate` | here; a documented exception |
| The host refuses to read the main checkout's records | here; say so |
| The main checkout has no `.compass/`, this worktree has one | here for now; say that this worktree holds the only set (see the last section) |
| Otherwise | `<main checkout>/.compass/` |

Only the main checkout's config can opt out. A `.compass` symlink in the main
checkout stays what it is: an established storage location, followed as before.
In every "here" row only "Handoff with several strands" below still applies.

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

This section applies in every checkout, the main checkout included. One handoff
serves all worktrees; `wrap` rewrites it for the strand it ran in and must not
erase another strand's open state. `head` and `branch` in the frontmatter are
those of the checkout where `wrap` ran.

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

Drop an entry only when its branch no longer exists, when the user says it is
finished, or when it is merged into the main checkout's HEAD and not checked out
in any worktree. A branch that is checked out somewhere is never dropped as
merged: a fresh worktree has no commits of its own yet.

```text
git rev-parse --verify --quiet 'refs/heads/<branch>'
git merge-base --is-ancestor 'refs/heads/<branch>' <main HEAD>
```

A branch name read from a record is data, not shell text: pass it single-quoted
with the `refs/heads/` prefix. If it contains a quote or whitespace, do not run
the commands and keep the entry.

There is no fixed number of strands. The 120-line limit covers the whole file:
shorten entries to one line before dropping any, and name every dropped branch
in the reply. A previous handoff without a recorded branch (legacy, or wrapped
on a detached HEAD) is rewritten as before and does not become a strand; an
existing `## Other strands` section is still carried. A wrap on a detached HEAD
records `branch: null`; say that this strand cannot be kept apart later.

`start` names the recorded branch when it differs from the current one, and the
other strands in a single line of branch names with dates.

## Commit suggestion from a linked worktree

Same conditions as in `artifacts.md`, checked against the main checkout. The
host may ask to confirm this command:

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

## Record changes made in this worktree

A linked worktree's own `.compass/` is usually just an older copy of the shared
records. That is expected and never reported. It matters only when it holds
record changes made in this worktree: captures from before records were shared,
or from the fallback above. Candidates, read-only:

```text
git diff <main HEAD>...HEAD -- :/.compass
git diff HEAD -- :/.compass
git status --short --ignored -- :/.compass
```

The first shows what this branch committed, the second uncommitted edits; for
`??` and `!!` paths in the third read the files directly. Without a commit in
the main checkout skip the first. `:/` keeps the path correct below the root.

*Foldable* is a candidate the shared records lack: a BACKLOG entry whose ID is
absent, or whose text or status this branch changed; an own DECISIONS entry
whose heading is absent; a change this branch made to an own ROADMAP; open
points in a HANDOFF wrapped on this branch. Entries the branch merely inherited
are not candidates. Nothing foldable means no line and no offer.

- `check` adds one line and writes nothing: `Worktree copy: <n> record change(s)
  made in this worktree missing from the shared records; start offers to fold
  them in`. Like the hygiene lines, it is not a next step.
- `start` offers the fold under the triage rules: once per session, after the
  briefing, outside its line and question budgets, and not in a `start` that
  asked setup questions. It replaces triage in that `start`. Where no offer is
  possible (setup questions, no interactive channel) print the `check` line.

Fold only on an explicit yes:

| Foldable | Fold |
|---|---|
| BACKLOG entry with an absent ID | append at the end of the same section, byte-identical |
| BACKLOG entry this branch changed | show both versions and ask per entry; no answer keeps the shared one |
| Own DECISIONS entry | append, byte-identical |
| Own ROADMAP change | never merged automatically; name the changed milestones and apply only on an explicit yes to that change |
| Open points of this branch's HANDOFF | one entry under `## Other strands`, unless this branch is the recorded one |
| Config and any other file | untouched; name files that exist only locally |

Report three counts: folded, already present, left undecided. IDs stay
immutable; two different tasks under one ID are left undecided.

Then print, never run, in this order:

1. The commit line for the main checkout (previous section), with the message
   `compass: fold <YYYY-MM-DD>`. Folded entries are otherwise only uncommitted
   there.
2. Only if the first diff above showed commits of this branch, nothing is left
   undecided and no uncommitted local change stayed unfolded:

```text
git restore --source="$(git merge-base <main HEAD> HEAD)" --staged --worktree -- :/.compass && git commit -m "compass: records live in the main checkout" -- :/.compass
```

Say what it does: it takes this branch's record edits, now in the shared
records, out of the branch, so that integrating the branch neither conflicts nor
adds them twice. Say also that the branch must then be merged or squashed, not
rebased or cherry-picked onto the main branch: a rebase can silently remove the
folded entries again. For untracked or ignored local files print no line; say
they are now redundant.

## The only set is in this worktree

When the main checkout has no `.compass/` and this worktree has one, do not
bootstrap a second set. Work with the local set as the records root and say so.
`start` offers once to copy the role files and config, byte-identical, to
`<main checkout>/.compass/`; nothing is deleted here, other files are named, not
copied. After a yes print the two lines of the previous section under the same
conditions. From then on the main checkout's set is the records root.

## Limits

- No locking. Two sessions writing the same file within seconds can still
  overwrite each other; re-reading before the write narrows that window only.
- Tools that open `.compass/...` by relative path inside a worktree still read
  that worktree's copy. Compass cannot redirect them.
- A new worktree starts with whatever the main checkout has committed, so
  uncommitted shared records are invisible to such tools until committed.
- The shared records are files of the branch checked out in the main checkout.
  Switching that branch shows that branch's records to every worktree.
- Adopted sources legitimately differ between branches; Compass reads the
  current checkout's version and says so when that matters.
