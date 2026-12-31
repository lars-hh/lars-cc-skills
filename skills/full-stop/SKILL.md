---
name: full-stop
version: 1.4.0
license: MIT
description: "Finishes a coding task without supervision, from wherever it stands to a reviewed pull request that is ready to merge, and stops there. It never merges. Use it when the owner says 'full stop' (dictation also writes 'fullstop' or 'full-stop'), also as the closing words of a task, or asks for the same in other words: 'mach das fertig bis zum PR, ich merge selbst', 'take this to a ready PR'. NOT when the owner wants it merged as well (full-send), NOT for a bare 'stop' or 'stopp', which means halt, NOT for a whole milestone with its own goal condition (/goal), NOT for several threads (captain). Needs the skill second-look."
argument-hint: "[<task>]"
allowed-tools: Read, Edit, Write, Glob, Grep, Agent, WebFetch, WebSearch, Bash(git status:*), Bash(git fetch:*), Bash(git log:*), Bash(git diff:*), Bash(git show:*), Bash(git add:*), Bash(git commit:*), Bash(git merge-base:*), Bash(git merge-tree:*), Bash(git range-diff:*), Bash(git rev-parse:*), Bash(git ls-remote:*), Bash(git remote -v), Bash(gh pr view:*), Bash(gh pr list:*), Bash(gh pr checks:*), Bash(gh pr create:*), Bash(gh pr edit:*), Bash(gh pr ready:*), Bash(gh run view:*), Bash(gh run list:*), Bash(glab mr view:*), Bash(glab mr list:*), Bash(glab mr create:*), Bash(glab mr update:*), Bash(glab mr note:*), Bash(glab ci status:*), Skill(second-look:second-look), Skill(ui-check:ui-check), Skill(grill-with-docs:grill-with-docs), mcp__t3-code__link_pull_request, mcp__t3-code__pull_request_create, mcp__t3-code__pull_request_read, mcp__t3-code__pull_request_respond, mcp__t3-code__pull_request_update, mcp__t3-code__watch_pull_request, mcp__t3-code__unwatch_pull_request, Skill(sign-off:sign-off)
---

# Full stop

The owner hands over a task and leaves. When they come back, a pull request is
waiting that they can merge without checking it again themselves. So finish the
work, prove it, have it reviewed, and stop before the merge.

"Pull request" also means a GitLab merge request. Use the pull request tools of the
host if it has any, otherwise `gh` or `glab`, whichever fits the remote.

## What the words allow

| Allowed without asking | Never |
|---|---|
| Commit, push and rebase on the branch of this task, with `--force-with-lease=<branch>:<sha>` after a rebase | Merge, turn on auto-merge, join a merge queue, or have somebody else do it |
| Open the pull request, edit it, answer its review threads, turn it into a draft and back | Push to the default branch, touch other branches or a teammate's pull request |
| Tests, builds, dev servers, a browser | Go live, migrate or delete data, message people, spend money |
| A simulator or emulator, if the change touches a mobile app | Weaken, skip or delete a test to get it green |

`<sha>` is the remote head of this branch that your branch contained before the rebase;
note it before you start. Never read it from the remote just to get the push through. If
somebody else has pushed, take their commits over
first and have them reviewed like your own.

The instructions of the repository still say how to test, what a commit looks like
and what must not be touched. The browser runs in the background with the test tools
of the project, not in the owner's own window. A simulator can load a machine for
hours: use one of your own, name it by its id, and shut down only that one.

## 1. Settle the goal while the owner is still there

Read the task, the thread and what already exists: branch, commits, open pull
request, plan or goal file. Then say in two or three lines what will be true at the
end and how that will be shown.

If it is undecided what will be seen, which rule holds or what happens to the data, do not
build and open no branch: load the skill `grill-with-docs` (`grill-with-docs:grill-with-docs`)
and come back here with its decisions. A bug whose right behaviour is known, or a small change
that leaves nothing open, does not need that.

If something else decides the result and only the owner knows it, or that skill is missing, ask
now, in one message. A question after ten seconds costs nothing, the same question after an hour
costs the hour. If nothing is open, start without waiting for an answer.

Look ahead for steps that only a person can take (see "What only the owner can do").
What the work or its proof needs, or the merge if this run may merge, goes into the same
message; meanwhile start with everything that does not depend on it. The rest waits for the report.

Check that the skill `second-look` is there. Without it, stop and say that it is missing;
do not make up the review.

Check now that you may push: `git push --dry-run <remote> HEAD:refs/heads/<branch>`. A
refusal or a permission prompt then comes up while somebody can still answer it. The answer
`[rejected]` with `fetch first` or `non-fast-forward` is no missing permission: the remote
branch has commits that yours does not contain. Fetch, look at them, take over what is not
yours before you build on, and go on.

If a pull request exists already, read whether auto-merge is on
(`gh pr view --json autoMergeRequest`, on GitLab `merge_when_pipeline_succeeds` in
`glab mr view -F json`) or it is in a merge queue (GraphQL `isInMergeQueue`),
and turn off what is on:

- Auto-merge: `gh pr merge <number> --disable-auto`. It merges nothing and is the only use of
  `gh pr merge` this skill allows.
- Queue: the GraphQL mutation `dequeuePullRequest`. The command above does not leave a queue,
  although it ends without an error.
- GitLab, both: `POST projects/:id/merge_requests/<iid>/cancel_auto_merge` through `glab api`,
  before 19.5 `cancel_merge_when_pipeline_succeeds`.

Then read the state again. If it is still on, tell the owner now and push nothing to this
pull request until it is off. Go on locally meanwhile. If it is still on when you would push,
end with the reviewed local branch and report it; this also holds for the exception in step 4.

## 2. Finish the change

Work on a branch of its own that starts from the freshly fetched default branch of the
remote, or continue the branch of the task. Commits that exist only locally and do not
belong to the task stay out. If the checkout holds changes that do not belong to the
task or another task is using it, take a separate worktree and leave those changes
alone. Make the smallest change that reaches the goal.

Where a test makes no sense, such as layout, a text, a plain setting or the removal of
something nobody uses, decide before you build how you will show it in step 3. For every
other new or changed behaviour **the test comes before the code**: write the test, run it
and see its expectation fail, not merely an import or a name that does not exist yet (an
empty function gets you past that). Then write the code until it passes, then the next
behaviour. A test written afterwards describes what the code does, not what was asked for.
If the code is already there, leave it, write the test and see it red the way step 3 says.
If the repository has no tests, do not bring in a framework: use what the language has
built in, or a throwaway script that goes red first.

Add files to a commit by name, never all at once. Before each push read the list of
changed files against the remote base: caches, build output, throwaway files and notes
of the owner do not belong in it, and neither tests nor reviewers will report them.

Decide routine questions yourself and note the decision for the report. If the same
obstacle stands after three different attempts, stop there (see "When it does not
work out").

## 3. Prove it

Show for every part of the change that it works: the failing case before and after,
the checks of the repository, for a user interface the running app: load the skill `ui-check`
(`ui-check:ui-check`) if it is there. Look at the
result instead of trusting the exit code; a run with zero tests is green too. Delete
throwaway tests, unless they guard against something that could really come back.

A test that you add and keep must be able to fail for the right reason. If you did not see
it red before the code was there, see it red now, without the change or with the line it
guards broken, best in a throwaway copy. These three stay green or turn red for the wrong
reason, so rewrite or drop them:

- It works out the expected value the way the code does. Take the value from somewhere
  else: an example worked out by hand, the specification, a real record.
- It knows the inside: private functions, the order of internal calls. It breaks when
  somebody tidies up, although nothing changed for the user.
- Its stand-in for a foreign service answers in a way the real one never does. Take the
  answer from a recorded one or from the documentation of the service.

This is about your own tests. Tests that were there before stay; name a worthless one in
the report.

## 4. Have it reviewed, before the push

Load the skill `second-look` (in Claude Code `second-look:second-look`) and follow it. The
instructions of the repository, otherwise those of the owner, decide how many reviewers look, when
and for how many rounds. If neither says anything, take **two reviewers**, a fresh agent and a second model; for a change without
behaviour, such as a typo in a text, one is enough. If one of them is to look only right before the
merge, the approval of the other is enough for the push, and the last one looks in step 7.

Commit before the first review, and commit the fixes before each further round, so that
the last review covers a commit. Push only if HEAD is that commit, or differs from it only
by fixes that `second-look` lets pass without another round, and `git status` shows
nothing of this task left over. The one exception is a run that did not work out: then
push to save the work, but turn an existing pull request into a draft first.

Go on only when it ends with an approval; findings that `second-look` sorted out as not
counting do not change that. If it ends without one, or the fixes outgrow the change, this
is the end of the run (see "When it does not work out"). Note the reviewed commit, the
models and the declined findings; the pull request and the report need them.

## 5. Open the pull request

Look for an existing one for this branch first. Open it ready for review, not as a
draft, so that checks and review bots run. In T3 Code link it to the thread.

- **Title:** what gets better, in the form recent merges in this repository use.
- **Text:** first the problem in plain words, then the solution. Not a list of
  changed files.
- **Verification:** what was run and what came out, with a picture for anything visible.
  Which tests were seen red, before the code or afterwards with a line broken, or why there
  is none. What was not checked, and what the owner should look at themselves.
- **If it goes wrong:** who or what the merge can hit, and whether a revert brings the old
  state back. It does not if data was rewritten or deleted, something was sent or
  published, or others already build on a new interface. Then say what stays behind.
- **Only a person can do:** what has to happen before the merge or before it goes live, one
  line each, with what happens to somebody who uses the change before that is done. Leave
  it out if there is nothing.
- **Last line:** `Written by <model>. Reviewed by <models>, up to commit <sha>.` Bring it
  up to date after each review; hours later nobody remembers the commit.

Check title, text and pictures for secrets and private details before sending.

## 6. Stay until the checks are through

In T3 Code answer what is already there, call `watch_pull_request` and end the turn;
it wakes the thread. A wake is only a hint, so read the state again. Elsewhere wait with `gh pr checks <number> --watch` or
`glab ci status --wait`. No own polling loops.

Checks take a moment to appear after a push. An empty list means "no checks" only if
nothing is configured for pull requests and recent ones had none either. Then do not
watch, nothing would wake the thread; go on to step 7.

Treat findings of review bots like those of the reviewers in `second-look`. Fixes made
after the approval go through it again before the push, as a new run on the difference
since the reviewed commit. If three such pushes each brought up a new blocker or "should",
stop. A check that fails for a
reason outside the change may be started again once; say so in the report. If it fails
again, it is real until shown otherwise.

Answer a review thread when it is settled: the fix with its commit, once that is pushed,
the reason for declining, or the answer to a question. If only the owner can answer it,
leave it open and name it in the report. Comments written on the owner's behalf say so in
the first line,
`🤖 <model> on behalf of <owner>`, so that nobody takes them for the owner's own words.
Check them for secrets and private details. Leave a person's thread for them to resolve.

Every push starts the checks again. Collect fixes and push them together, and take
over the base branch only if there is a conflict, if it changed files that this
change touches too, or if the repository requires it.

## 7. Stop at the gate

Read all of this fresh from the forge, for the current head commit:

- The pull request is open, not a draft, without conflicts, auto-merge is off,
  and it is in no merge queue.
- The forge would let it be merged now: `mergeStateStatus` is `CLEAN` or `HAS_HOOKS` on GitHub
  (`mergeable` only means "no conflicts"), `detailed_merge_status` is `mergeable` on GitLab.
  - `BEHIND` or `need_rebase`: take over the base branch and go back to step 6, at most three
    times. After that the gate is not passed: leave the pull request ready and report
    "Wartet auf dich", with updating the branch as the step.
  - `UNKNOWN`, `unchecked`, `checking` or `preparing`: read it again after a moment, at most
    five times. Then the gate is not passed: do not merge, leave the pull request ready, and
    report "Wartet auf dich" with this state as the thing to look at.
  - Blocked only by something a person has to give, such as an approval or resolving their
    own thread: that is a step for a person.
  - Any other block: find the reason. If you cannot remove it, stop and name it.
- All checks are done and green, and they ran on this commit, not on the one before
  the last push. If the repository has none, say so and give the local
  results for this commit.
- The review covers this commit, by every reviewer asked for. After later changes to behaviour a reviewer has
  looked at the difference since the reviewed commit. If no record names that commit,
  have the whole diff reviewed again.
- Nobody still asks for changes, and every review thread has an answer.
- The merge closes no issue that is not done. For each closing word (`Closes #12`) in this pull
  request, or in one that it bundles, load the skill `sign-off` (`sign-off:sign-off`) for this
  commit, once per issue; a sign-off of the same commit still counts if nothing has changed. If a criterion is not met, the gate is not passed. The word stays only if the result is
  "vollständig" and nothing in `sign-off` speaks against closing, such as open children or an issue
  of somebody else. Otherwise, or without the skill, it becomes `Refs`; in a pull request of another
  thread that thread changes it, and you read it back. What stays open there goes into the
  report and is not asked a second time.
- No step that only the owner can take has to come before the merge and is still open. If
  the merge goes live by itself, or you cannot show that it does not, a step before going
  live is one of these, also if the change merely keeps quiet without it.

If one point is open, the answer is not "ready". Go back to step 6, or say what is
missing. If all hold, or only something is open that a person has to give, end the watch,
stop the processes this run started, by their recorded handle and never by port or name,
and report.

## What only the owner can do

Signing in, a second factor, a key from somebody else's dashboard, a payment, a
signature. First make sure that it really needs them: with a command line tool, an
interface or an access that is already there you do it yourself, if the table above allows
it. What it forbids, such as a migration, a rollout or a change to a running system,
belongs in this list too.

A step comes before going live if, without it, what the owner asked for does not work for
the first person who uses it, or something that works today breaks, is lost or happens
twice. Building the change so that it does nothing until then does not move the step: a
mail that was not sent is missing, even if nothing crashes. The merge and the rollout
themselves are not such steps. The change may go live first only if the owner asked for it
to start switched off, or knows what will not work until then and has agreed. A step that
is only possible once the change is live needs that agreement too.

Do not scatter these steps over the run. Hand over everything that step 1 did not settle
once, in the report, in the order it has to be done, with the form in "The report".

Open the current documentation for each path. If you cannot confirm it, say so in that
step; an invented button costs the owner more than a gap. A password or key never goes
through the chat or the pull request, and not into a command line that lands in the
history of the shell. Only right after the owner has answered the message from step 1,
use the private input of the host (in T3 Code `request_secret`). For everything later,
name in the report the place where they enter it themselves.

## If the owner disagrees

As soon as the owner objects or asks for changes while the pull request is open, turn
it into a draft first and look into it afterwards (`gh pr ready --undo`,
`glab mr update --draft`). Otherwise somebody may merge what is still being discussed.
A mere question about it needs only an answer. When the matter is settled and proven,
have the difference reviewed, mark the pull request ready again and return to step 6.

If it was merged in the meantime, say so at once and change nothing.

## When it does not work out

Stop if the goal turns out to be unclear or wrong, the change cannot be proven, the
gate cannot be passed, or the next step is not allowed above. If the change is
built, proven and reviewed and only a step for the owner is missing, that is no such case:
leave the pull request ready and report "Wartet auf dich". Otherwise first finish everything
that does not depend on it. Leave the pull request as a draft, or the branch pushed,
so that nothing is lost. Then ask through the channel the owner uses for questions
that can wait: the obstacle, the evidence, the options, the recommendation.

Without a remote or without permission to push there is no pull request. Then the end is a reviewed local branch,
and the report says so.

## The report

In the owner's language, short enough to read in 20 seconds, the steps for the owner aside:

```
**<Bereit zum Merge | Wartet auf dich | Gestoppt>:** <link>, <short commit>
**Was jetzt geht:** <one or two sentences, seen by the user>
**Geprüft:** <proof, checks, who reviewed; what was not checked>
**Selbst entschieden:** <only decisions the owner might have made differently>
**Nicht zurückzunehmen:** <what a revert after the merge does not bring back>
**Nur du kannst das:**
1. <damit ich weitermachen kann | vor dem Merge | bevor es live geht | danach> · <direct link> · <path, button by button: "Settings → API keys → Create key"> · <what goes where>
   Geklappt, wenn: <what the owner sees>. Nachgelesen: <link to the page you opened, or what you tried to open and what came back>.
   Achtung: <costs money or cannot be undone>. Danach mache ich: <what you do once this is done>
**Nächster Schritt:** <one action>
```

"Wartet auf dich" means that everything is done except something only a person can
give, such as a required approval, the yes to going live or a step before the
merge. Leave out lines that would be empty. In a step only "Achtung" and "Danach mache
ich" may be missing; for a link or path you did not find write "nicht gefunden".
Translate the labels if the owner writes in another language.
