---
name: retro
version: 1.0.0
license: MIT
description: "Looks back over a coding session that was harder than it should have been and finds what in the repository let that happen: at most three proposals, each tied to a moment in the record of the session, built as a pull request after the owner's yes. Use it when the owner says 'retro', or the same in other words: 'mach eine Retro', 'was hat hier gehakt', 'warum hast du so lange gebraucht, wie verhindern wir das', 'what slowed you down here'. It changes the surroundings (a check, a pointer, a rule for the reviewer, a tool), not the feature. NOT for keeping knowledge (playbook, notes), NOT for the state or direction of a project (compass), NOT for judging the code of the session (second-look), NOT for the cause of a bug (diagnosing-bugs). NOT for a retro look or the retrospective of a team. Only when asked, never by itself at the end of a session."
argument-hint: "[<session, thread or repository>]"
allowed-tools: Read, Glob, Grep, Bash(git status:*), Bash(git log:*), Bash(git show:*), Bash(git diff:*), Bash(git fetch:*), Bash(git grep:*), Bash(git ls-files:*), Bash(git worktree list:*), Bash(git remote -v), Bash(git config --get:*), Bash(git clone:*), Bash(mktemp:*), Bash(ls:*), Bash(jq:*), Bash(*/scripts/timeline.sh:*), Bash(gh pr list:*), Bash(gh pr view:*), Bash(gh issue list:*), Bash(gh run list:*), mcp__t3-code__t3_thread_read, mcp__t3-code__t3_thread_list
---

# Retro

Something in this session took longer or went wrong. The next session starts without any memory
of it, so good intentions do not help it. Only a change to what it will find does.

**No moment, no proposal.** Every proposal points to something that happened in this session
and can be looked up: a command, an error, a correction by the owner. Advice that would fit any
project is what a retro produces when it has nothing to say.

## 1. Read the record

The session the owner names, otherwise this one. If they name a repository, look at its
sessions of the last seven days, those of its worktrees included, take the one with the most
trouble and say which one you took.

Read the record itself: what you remember of your own session is smoothed over, and after a
summary the hard part is missing. Where it is and how to shorten it stands in
`references/records.md` in the folder of this skill; read that first.

If you cannot find the record of this session, say so and work from what is still in this
conversation. If it is another session, say so and stop.

Look for these moments, in this order:

1. **The owner corrected it,** repeated themselves or got impatient.
2. **It was finished and then was not:** a repair of the repair, a check or a review that went
   red late, a revert.
3. **It went in circles:** the same command or file again and again, several attempts until one
   worked.
4. **It searched long** for something that has a fixed place.
5. **It did the same work by hand** each time: the same conflict, the same long command.
6. **It could not see something** and guessed: a log, a service, a screen.
7. **It paid too much:** huge output for one line of it.

Note for each: when, what exactly, and what it cost, counted in calls, attempts or minutes from
the record.

## 2. Find what let it happen

For each moment ask what the session could have found in its surroundings that would have
prevented it. Then fetch and read what is there today on `origin/<default branch>`, not in the
local checkout, which may be old: the instructions, the checks and what starts them, open pull
requests. Often the answer already exists and is only not connected, broken or not read. Then
connecting it is the proposal.

Without a remote the local default branch takes its place, here and in step 4, and the result
is a reviewed local branch instead of a pull request.

| What went wrong | What helps |
|---|---|
| A mistake that a machine can recognise | A check that goes red, in the cheapest place that runs anyway: a test, then the linter that is there, then the CI that is there. Something new only if there is nothing |
| A mistake only judgement recognises, and the review let it pass | A rule where the reviewer reads: the standards file of the repository, or `CODING_STANDARDS.md` with one line in the instructions that sends reviewers there |
| Long search | One line in the instructions that says where it is and when one needs it |
| An instruction was there and was not followed | Turn it into a check, or shorten what surrounds it. Saying it louder does not help |
| An instruction led astray, or is out of date | Delete or correct it |
| Something was not visible | Make it readable: write the log to a file, a command that shows the state, access for reading |
| Expensive or awkward tool, or the same handwork again | A command that does it and gives only the answer |

`CLAUDE.md` and `AGENTS.md` are loaded into every session and every line there weakens the
others. They get pointers and what nobody can see in the code, not rules that a check could
enforce.

**Try the cure before you propose it.** Rebuild the moment in a throwaway clone, once as it is
today and once with the cure, in the smallest form that shows it. Cures sound right and fail: a
list with one line per entry still conflicts when two branches add to its end.

- **The clone** gets a new folder from `mktemp -d`. Check out the commit you just read as
  `origin/<default branch>`; under that name a clone of the local checkout has its old local
  branch. Afterwards delete exactly this folder, never one that was there before.
- **It must not reach anything real.** Remove its remote first (`git remote remove origin`),
  use made-up data and no real credentials. No deploy, no message, no request that writes.
- **A check** has to be right three times: red with the mistake, green with the solution the
  session ended with (or a correct one of your own if it ended without one), and on the repository as it is red only for old places that really are
  wrong. An old check that nobody ran often raises false alarms; then repairing it belongs to
  the proposal.
- What cannot be rebuilt like that, or would take longer to try than to build, is not tried.
  Then the proposal says "nicht ausprobiert".

Drop a finding if

- the session itself already repaired it for good and that is merged, or an open pull request
  or issue plans this very change. An instruction or note that was there and did not help is no
  reason to drop it
- it will hardly happen again: an outage, a typo, something that only this task had
- its cure costs more than the thing itself, for example a slow check before every commit
- it is knowledge and not a change. Name it in one line, so that the owner can put it in their
  notes.

## 3. Propose

At most three, the one that saves most first. One is fine. If the session went smoothly, or
nothing is left after dropping, say which of the two in one or two sentences, add the line "Nur
Wissen" if there is any, and stop: a proposal made to fill the list costs every session after
it.

In the owner's language:

```
**Retro:** <session in a few words>

**1. <The change, in plain words>** · <file or place; for something installed or copied, its source>
Stelle: <when (local time) and what happened, with the command or a short quote, and what it cost; a list
if it happened several times>
Änderung: <what exactly will be different>
Dann: <what the next session will notice, and at which point>
Ausprobiert: <with the change in place: what came out with the mistake, with the solution, and on
the repository as it is; or "nicht ausprobiert" and why>

**Nur Wissen:** <one line, only if there is any>
**Weggelassen:** <number of further moments, with the reason in a few words>

Welche soll ich bauen? <recommendation with reason in half a sentence>
```

Keep each part to one or two sentences and leave out lines that would be empty. Add a line only
if the proposal reaches beyond this repository (global instructions, a skill, settings, another
repository), costs money, makes every commit slower, or needs something that so far exists only
in unfinished work. Never quote secrets, personal data or messages of other people from the
record.

End the turn there. Change nothing before the owner has chosen. A bare "ja" means the ones you
recommended, "alle" means every numbered proposal, also one marked as reaching beyond this
repository. If the owner wants one changed, try their version again and build it; ask first
only if it is unclear what they want. No choice, or an answer about something else, is no yes:
leave it and do not ask again.

## 4. Build what was chosen

Only the chosen ones, in a new worktree from the freshly fetched default branch, so that the
work of the session stays untouched. One pull request per repository. Never copy unfinished
work of the session over; what needs it is built after that is merged. A skill or tool that was
installed or copied from elsewhere is changed at its source, not in the copy.

**A check has to prove itself twice.** Bring back the mistake of the session and show that it
goes red, for this reason. Put the solution the session ended with in its place, or a
correct one of your own if it ended without one, and show that it is green on the whole
repository. Mistake and solution are there only for this proof: take both out again before you
commit, and then run the check once more. Start it through what will start it from now on, such as
the test command or the hook, not by calling the check itself; otherwise nobody sees that it is
not connected. If only the CI can start it, run the exact command line of the job before the
push, and read in its log afterwards that the check really ran.

If it finds old places that have the same mistake, do not repair them along the way: say how
many there are, and leave them out by name so that only new ones go red.

**A pointer or rule has to be true:** open every path and run every command it names. If an
instruction is replaced by a check, delete the instruction in the same pull request.

Then finish it the way the skill `full-stop` describes. Without that skill: run the checks of
the repository, have somebody else review it, open the pull request. Do not merge.

**The record of the session stays here.** Nothing from it goes into files, test data, comments,
commit messages, branch name, the brief for a reviewer or anything written on the pull request:
no quotes of the owner, no real data, no names of customers or accounts. Describe the mistake
in general terms and rebuild it with made-up data. Names of machines and internal paths only in
a private repository, and only if a pointer needs them. Read the whole diff for this before the
push.

What lies outside a repository, such as settings on this machine, you change only if a chosen
proposal named exactly that change. Show the old and the new state.

Report in the owner's language, instead of the report of `full-stop`. If the pull request is
not ready, begin with **Wartet auf dich:** or **Gestoppt:** instead, and the reason:

```
**Steht zum Merge:** <pull request, or the branch if there is no remote>
**Ab jetzt:** <what will happen differently, one line each>
**Gezeigt:** <red with the mistake, green without it; for pointers what you opened; who reviewed>
**Offen:** <only if there is something>
```
