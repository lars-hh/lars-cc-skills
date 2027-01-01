---
name: second-look
version: 1.1.1
license: MIT
description: "Has somebody else look at a piece of work and works through what they find: an independent reviewer, preferably another model, reviews, the findings are checked and fixed, then it is reviewed again, for at most three rounds. Never commits to a shared branch, pushes or merges. Use it when the owner says 'second look' (dictation also writes 'secondlook'), or the same in other words: 'schick da nochmal einen separaten Opus drüber', 'lass Codex das gegenprüfen', 'have another model review this'. For a plain question ('ist das so okay?', 'was hältst du von dem PR?') and for other people's work it only reports. Also used by full-stop. NOT for finishing a task up to the pull request (full-stop), NOT for checking facts or numbers in a text against sources."
argument-hint: "[<what>] [two reviewers] [nur prüfen]"
allowed-tools: Read, Edit, Glob, Grep, Agent, Bash(git status:*), Bash(git fetch:*), Bash(git log:*), Bash(git diff:*), Bash(git show:*), Bash(git merge-base:*), Bash(git rev-parse:*), Bash(git ls-files:*), Bash(gh pr view:*), Bash(gh pr diff:*), Bash(glab mr view:*), Bash(glab mr diff:*), mcp__t3-code__orchestrator_capabilities, mcp__t3-code__delegate_task, mcp__t3-code__task_status, mcp__t3-code__pull_request_read
---

# Second look

Whoever wrote something overrates it. So somebody without that history looks at it,
the findings are worked through, and then it is looked at again, because fixes bring
defects of their own.

## What the words allow

| The owner says | Then |
|---|---|
| "second look", or asks for a check by another model, about work of this thread or their own | Review, fix, review again |
| A question ("ist das so okay?"), or "nur prüfen" | One round, report the findings, change nothing |
| Any of it about somebody else's work, such as a teammate's pull request | One round, report the findings here. Change nothing, post nothing |

No push, no merge, no comment on the forge. Fixes stay in the working tree, unless the
calling skill wants them committed.

Fix only in a checkout of the branch the work is on. If another thread is working on that
branch, only report. If nobody is, take a separate worktree and name its path in the
report.

## 1. Decide what is looked at

What the owner names. Otherwise the work of this thread: everything that differs from
the freshly fetched base branch, uncommitted and untracked files included. Changes that
do not belong to it stay out; if they sit in the same files, say so. If there is
nothing to look at, say that and stop.

It need not be code. A plan, a text or a skill is held against its purpose in the same
way.

Run the checks that exist first and fix what they show; if you may only report, pass the
result on instead. A reviewer should not spend their attention on what a test finds.

## 2. Choose who looks

One reviewer, or as many as the calling skill, the repository or the owner asks for.

1. The second model that the owner's instructions name, in the way they name it. Code,
   plans and texts may go to another provider only where these instructions allow it. If
   they say nothing about this repository or this kind of content, it does not go there.
2. Otherwise, or if that model is missing or at its limit, a fresh agent on the
   strongest model of your own provider.
3. With two reviewers: one fresh agent and one second model, or its substitute.

A reviewer gets no history of this thread and starts no agents of its own. In T3 Code
use `delegate_task` with the role `review` for another provider's model.

## 3. The brief

Before you write it, look for the files in which this repository says how work on it is
done: `CODING_STANDARDS.md`, `CONTRIBUTING.md`, the instructions for agents and what they
point to inside the repository, also in the folders the change touches. Name the ones that
apply to the change.
For a plan or a text these are the rules for that kind of text.

```
Review only. Do not edit, commit, push, comment or start agents.
Where: <absolute path>, base <merge-base sha>; diff with `git diff <base>`, plus these untracked files: <list>
Goal: <one or two sentences: what shall be true afterwards, and for whom>
Decided, not up for debate: <decisions of the owner>
Rules of this repository: <paths, or "none found">
Out of scope: <…>
Checks: <what ran and what came out; what did not run>

Read the code around the change too. Look for real defects, broken callers, lost data,
gaps between goal and result, and files that do not belong in the change. Walk through
concrete cases, and try them out where that is possible, in a new folder from `mktemp -d`. Delete
only that folder, nothing that was there before you. Leave out
style, but hold the change against the rules named above: a broken rule counts if this change
breaks it, you quote it with its file, and no tool already checks it. Ask for a test only
if you name the regression it would catch. Prefer the smallest fix, and say what can be
removed. If the rules name findings that do not hold up a merge, say for each finding whether it is
one of them, and what a user would lose.

VERDICT: APPROVE or CHANGES
F1 [blocker|should|nit] <file>:<line> <defect>. Case: <input or situation, wrong result; or the broken rule, quoted>. Fix: <smallest change>
```

Do not give the reviewer your own opinion or your doubts; that narrows what they look
for.

If a review tool takes no brief of its own, start it with `TMPDIR` set to a new folder from
`mktemp -d`, otherwise run it as it is, and judge its findings against the goal yourself. Do
not use a tool that writes its working files to a shared place all the same. It counts only for what it saw. If it sees only commits or
only uncommitted changes, run it once for each part and check that every file from step 1
was covered. If that is not possible, take a fresh agent instead. Rounds two and three
always need a reviewer that takes the brief.

A review takes minutes. Start it in the background or with a time limit of at least ten
minutes, two reviewers at the same time, unless the instructions want one after the other. If the host wakes the thread when they are done,
end the turn after saying what is running and in which round. Change nothing until all of
them are back, otherwise their findings fit no state.

Before each review note the head and save the diff and copies of the untracked files
outside the repository, and compare afterwards. If the reviewer changed something, that
review does not count. Take back exactly their edits by hand, never with `git checkout`,
`restore`, `reset`, `stash` or `clean`, which would take unfinished work along. If you
cannot tell the edits apart, stop and say so.

**A review counts only if it ended with a verdict or findings.** A tool that stopped at
a usage limit, an error or an empty answer has not approved anything. Take the next
reviewer from step 2 and mention it in the report.

## 4. Work through the findings

Check each finding against the code before believing it, best by reproducing its case.
The severity is a suggestion as well.

- **Right:** the smallest fix, and show that the case is gone. Then look for the same
  mistake in other places of the change.
- **Wrong:** decline with evidence: a line, a test, an output.
- **Outside this work** or **held up by no rule** (step 5): name it in the report or put it where
  the repository says, do not build it.

If the fixes start to outgrow the change itself, stop. Then the approach is the problem,
and that is a question for the owner.

## 5. Look again

Another round follows if a blocker or a "should" was fixed, declined or lowered to a nit,
or if any fix changed behaviour. It is not needed if only nits were fixed without a change
to behaviour, or if a fix was taken over word for word as the reviewer proposed it and
changes no behaviour.

Take a fresh reviewer with the same brief, plus: the earlier findings with what became of
each, the reasons for the declined ones, and the diff since the last round. Ask to mark
each old finding as `resolved` or `still open: <reason>`, and then to look for new
defects in what changed.

First sort out what does not count. These findings go into the report and never hold up
the approval, not even if the reviewer repeats them in every round:

- **Outside this work:** its case, run the same way, gives the same result on the base
  branch, whether that result is wrong or the finding is, and the goal does not cover it.
  Show that on the base branch, never on an earlier commit of this work. If the case needs
  something the change added, such as a new caller, it is part of the work. What the
  change was meant to fix is always part of it.
- **Held up by no rule:** the instructions of the repository say that a finding of this kind
  does not hold up a merge. It goes where they say, such as into an issue. The reviewer says that
  it is of this kind, not you; if that is unclear, it holds up the approval.
- **Without a case:** you checked it and declined it with evidence, it names neither an
  input or situation that goes wrong nor a part of the goal that is missing nor a file that
  does not belong nor quotes a rule from the files in the brief that it says this change
  breaks, and the next round, asked for one, brings none either. A finding you confirmed or
  fixed is never one of these.

It is **approved** when every reviewer asked for has delivered a review that counts, no
other blocker or "should" is open, and behaviour has not changed since the last review.
A finding that was fixed, declined or lowered stays open until a later reviewer who got
your fix or your evidence marks it `resolved`, and no other one of the same round marks it
`still open`. Otherwise you would approve your own work. The only exception is a fix that
needs no further round, as above: it counts as resolved.

It ends after three rounds, or after as many as the repository or the owner allows. What was
fixed after the last review is unreviewed, so it is not approved, unless that fix needed no
further round. The owner decides, with both views in front of them.

## 6. Report

In the owner's language, readable in 20 seconds:

```
**<Freigegeben | Nur geprüft | Nicht einig>:** <what>, <n> Runden, geprüft von <models>, Stand <commit or "uncommittet">
**Behoben:** <the defects that mattered, in plain words>
**Abgelehnt:** <finding and reason, only where the owner might see it differently>
**Offen:** <what is left; what nobody checked>
**Nächster Schritt:** <one action>
```

After a question or for somebody else's work, the findings take the place of "Behoben",
the most serious first, each with its case. Leave out empty lines, and translate the
labels if the owner writes in another language. If another skill called this one, hand it
the same facts instead: verdict, rounds, models, reviewed commit, open points.
