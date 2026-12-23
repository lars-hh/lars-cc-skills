---
name: catch-up
version: 1.0.0
license: MIT
description: "Brings the owner back into ONE old agent thread, the one they are in: checks against the live state whether its work is still needed, then either closes it out (own pull request, own issues, thread) or explains in 15 seconds where it stands. Use it in a thread with earlier work when the owner says 'catch up' or 'catch me up' (dictation also writes 'catchup' or 'ketchup'), 'hol mich ab', or asks what this thread was about: 'worum ging es hier', 'was war das hier nochmal', 'where were we in this thread'. The first group may act, the questions only get an explanation. NOT for several or all threads of a project (captain), NOT for the direction or roadmap of a project (compass), NOT for catching up on news, mail or chat channels."
argument-hint: "[nur erklären]"
allowed-tools: Read, Glob, Grep, Bash(git status:*), Bash(git fetch:*), Bash(git log:*), Bash(git diff:*), Bash(git show:*), Bash(git merge-base:*), Bash(git merge-tree:*), Bash(git range-diff:*), Bash(git ls-remote:*), Bash(git rev-parse:*), Bash(git remote -v), Bash(gh pr view:*), Bash(gh pr list:*), Bash(gh pr checks:*), Bash(gh pr close:*), Bash(gh pr comment:*), Bash(gh issue view:*), Bash(gh issue close:*), Bash(glab mr view:*), Bash(glab mr list:*), Bash(glab mr close:*), Bash(glab mr note:*), Bash(glab issue view:*), Bash(glab issue close:*), mcp__t3-code__list_thread_pull_requests, mcp__t3-code__t3_thread_read, mcp__t3-code__task_status, mcp__t3-code__unwatch_pull_request, mcp__t3-code__t3_thread_organize
---

# Catch up

The owner opens a thread after hours or days and no longer knows what it was
about. Rebuilding that context is the expensive part, so take it off them: make
the thread disappear if nobody needs it any more, or explain it so that they can
go on at once. The history alone is not enough, because the default branch, the
pull request and the work of others have moved on since.

"Pull request" also means a GitLab merge request. "Settle" means closing a thread
in T3 Code; it stays searchable and a new message reopens it.

## What the words allow

| The owner says | Allowed |
|---|---|
| "catch up", "catch me up", also misheard as "ketchup"; "hol mich ab" | Everything below, without asking again |
| A question ("worum ging es hier?", "where were we?") or "nur erklären" | Read and explain. No push, no comment, nothing closed, nothing settled |

The first row covers closing this thread's own pull requests and the issues it
opened, one comment for a teammate, a rebase of the thread's own branch with a
force push, stopping what the thread started, and settling the thread. It never
covers merging, touching a teammate's pull request beyond that comment, or
deleting branches, worktrees or files. The one exception is a temporary worktree
this run created itself.

## 1. Take stock

Read the thread first, then the live state. Never report a state from memory.

- **The last request:** what did the owner want most recently? Everything is
  measured against it, not against the title of the thread.
- **Own work:** branch, worktree, pull requests, issues. A pull request is the
  thread's own if the owner is its author and this thread opened it or took it over
  as its work. Being linked in T3 Code proves nothing: a thread that only reviewed a
  teammate's pull request has it linked too. If unsure, it is someone else's.
- **Local state:** uncommitted files and unpushed commits. Take branch and path from
  the history of the thread, not from the current directory: it may have been
  switched to other work since. If the worktree is gone, read from the main checkout
  and say that uncommitted files could not be checked.
- **Work in progress:** tasks or child threads that are still running, an open
  question to the owner. Dev servers and watchers are not work in progress; they are
  cleaned up in step 3a.
- **Live state:** fetch, then look at the pull request, its checks and reviews, and
  what landed on its base branch since the branch forked. Use `gh` or `glab`,
  whichever fits the remote. Without a remote the local default branch is the live
  state. With another host or without access, read what git
  shows, explain, and say what could not be checked.

A thread may hold several pull requests. Judge each one on its own.

## 2. Still needed?

The work is **over** only if a piece of evidence can be named:

- The pull request was merged after the last request. Take that from the forge: a
  squash merge looks unmerged to git.
- The problem is gone from the base branch. Name the commit or pull request that
  solved it, or the code that no longer exists.
- A teammate's open pull request covers the same goal and is further along.
- A thread without code: its result is stored where it lasts (file, commit,
  ticket). An answer that stands only in the thread does not count, because the
  owner may never have read it.

If the last request asked for more than the code, such as a rollout, none of these is
enough until that is shown too. The same holds for a live check the project defines
(`.compass/CAPTAIN.md`), but only for work that landed on the base branch.

It is **still needed** in every other case, above all when:

- the evidence is thin or needs a guess
- local changes or commits, pushed or not, go beyond what the evidence covers; they
  may be the only copy of unfinished work. For a merged pull request these are all
  commits after the head the forge recorded for it
- the owner still owes an answer, or work of this thread is still in progress

"Probably not important any more" is no evidence. Say it in the explanation as a
recommendation and leave the decision to the owner. A wrong "still needed" costs
one look, a wrong "over" buries work.

If only some of several pull requests are over, close those (step 3a without
settling) and explain the rest. The thread then stays open.

## 3a. Over: clear it away

In this order, because settling hides everything that went wrong before it:

1. **Close** the thread's own open pull requests and the issues it opened that the
   evidence covers, each with one line that names the evidence. Never with an
   option that deletes the branch. If a teammate's open pull request takes over,
   leave the shared issue open for theirs. Issues somebody else opened stay as they
   are; name them if they look solved.
2. **Tell the teammate,** if theirs takes over: one comment on their pull request,
   with a link to ours, that ours was closed in favour of theirs and that they
   should tell the owner directly if theirs will not be merged. Otherwise nobody
   may finish the work.
3. **Clean up** what this thread started: dev servers, watchers, tunnels, temporary
   databases. Only by the recorded handle (task id, PID after checking its command
   line, database name), never by port, process name or pattern, which can hit the
   owner's own programs. Without a handle leave it alone and name it. In T3 Code
   end a watch with `unwatch_pull_request`, if there is one.
4. **Settle** with `t3_thread_organize` as the last tool call, without a thread id,
   which means this thread. It takes effect when the turn ends, so the receipt still
   arrives. Leave the thread open and say why if anything before failed, or if it is
   pinned or coordinates other threads. Without T3 Code there is nothing to settle;
   say that the session can be closed.

Then the receipt, two or three lines: what the thread was about, why it is over
(with a link to the evidence), what was closed. Name uncommitted files, unpushed
commits and processes that were left behind, with their path. Also name what a
closed pull request had and the base branch lacks, such as a test: nobody will look
there again.

Comments that the agent writes on the owner's behalf say so in the first line:
`🤖 <model> on behalf of <owner>`. Check them for secrets and private details.

## 3b. Still needed: bring it up to date only if it matters

Every push to an open pull request starts its checks again, so being behind is no
reason by itself. Update the branch only if

- it conflicts with its base branch, or
- the base branch has changed files since the fork that this branch changes too.

Otherwise do not push; give the number of commits it is behind.

Before updating, check whether the solution still fits. A clean rebase does not prove
that: an interface, a rule or a path it relies on may have changed. If the goal
holds but the solution no longer fits, do not push. Describe the smallest rewrite
in the explanation.

When updating:

- Never the branch of a pull request that is already merged or closed. Work that goes
  on after it needs a new branch; say so in the explanation.
- Only the thread's own branch. If somebody else has committed to it, do not
  force-push; report it.
- Always work in a temporary worktree (`git worktree add --detach`). The original one
  may hold uncommitted changes or be in use, and a failed rebase must not leave traces
  there.
- Fetch, note the head of the remote branch, and start from exactly that commit. A
  stale local branch would delete commits the owner pushed from elsewhere.
- If the local branch has unpushed commits, do not update; report it. They may be
  unfinished, and nobody asked to publish them.
- Rebase, compare old and new with `git range-diff`, and run the checks for the
  touched area. If they fail or a conflict needs a decision, do not push.
- Push `HEAD:<branch>` with `--force-with-lease=<branch>:<noted head>`, so that a push
  by somebody else in between is not overwritten.
- Afterwards remove the temporary worktree, with `--force` after a failed rebase.
- Move the original worktree to the new state only if, checked again right before, it
  has the branch checked out, is clean, no task is working there, and
  `git merge-base --is-ancestor HEAD <noted head>` succeeds. The last check catches
  commits made in the meantime. In every other case leave it alone and say in the
  explanation that the local branch is still on the old commits and that a plain
  `git pull` would mix them in again. Recommend no reset; it could hit other work.
- Without a pull request, update nothing. Say in the explanation how far the branch is
  behind.

## 4. Explain

Leave the thread open. In the owner's language, in plain words, readable in 15
seconds: about 80 words in total, one or two short sentences per line, and nothing
before or after the four lines. The one exception: after a partial close, one line
per closed pull request with its evidence comes first. No commit log, no list of changed files, no account
of what was checked and found in order.

```
**Was das ist:** <one sentence: the problem and why it still matters>
**Wo es steht:** <link; what is built; updated or how far behind; checks and reviews as of now>
**Was fehlt:** <one to three points that really block or remain>
**Nächster Schritt:** <one action or one decision, recommendation first>
```

Translate the labels if the owner writes in another language. In a thread without
code the second line names the result and where it is stored. A check that did not
run is reported as "not run", a state that could not be read as "not checked".

After a question ("worum ging es hier?") the same four lines are the whole answer,
also if the work is over. The next step then is: "'catch up' closes it".
