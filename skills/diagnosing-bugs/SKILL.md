---
name: diagnosing-bugs
version: 1.0.0
license: MIT
description: "Finds the cause of a bug before anything is repaired: first one command that shows exactly this bug, then narrow it down, test ranked causes one at a time, fix it with a test that was red before. Start it by yourself whenever something is broken, throws, fails, hangs, is flaky or got slower, also mid-task when a test fails for a reason you do not know: 'das geht nicht mehr', 'debug das', 'warum kommt da ein Fehler', 'der Test ist manchmal rot', 'seit gestern so langsam'. A question about the cause ('woran liegt das?') gets the cause, not a repair. NOT for an error whose cause is plain to see, such as a typo or a missing import, and NOT for new features."
argument-hint: "[<symptom>] [nur Ursache]"
allowed-tools: Read, Edit, Write, Glob, Grep, Agent, Bash(git status:*), Bash(git log:*), Bash(git diff:*), Bash(git show:*), Bash(git blame:*), Bash(git grep:*), Bash(git rev-parse:*)
---

# Diagnosing bugs

A theory feels like progress and is usually where the time goes: the first plausible
cause gets repaired, the symptom moves, and nobody knows whether it was the bug. So the
order is fixed here: see it fail on command, then explain it, then repair it.

**The one test of the whole job: the same command, letter for letter, is red before and
green after.** If the caller has to do something new for it to turn green, such as pass an
option nobody passes yet, the bug is not repaired.

If the cause is plain to see and one look proves it, skip steps 1 to 5, but not the limits
in the next section. Repair it, run what failed once more, and say so. If it still fails,
begin at step 1.

## What the words allow

| The owner says | Then |
|---|---|
| "das ist kaputt", "debug das", "fix that", or a bug turns up in the task at hand | Find the cause, repair it, prove it |
| "woran liegt das?", "warum passiert das?", "nur Ursache" | Find the cause and explain it. The code stays as it was; name the repair you would make |

The repair stays in the working tree or on the branch of the task. No push, no merge.
On a system that others use, only look: no restart, no change of data or settings
without the owner's yes, no request that writes, no repeated or random runs against it.
Rebuild the case on a copy.

**Unfinished work of the owner.** Before the first edit look at `git status` and save the
diff and copies of the untracked files outside the repository. Take back only your own
edits, by hand, never with `git checkout`, `restore`, `reset`, `stash` or `clean`, which
would take their work along. Run `git bisect` and old versions in a separate worktree. If
you cannot tell your edits from theirs, stop and say so.

**Secrets.** Write `<REDACTED>` in commands, outputs and logs, and quote only the lines
that matter. Read credentials from the environment. Keep the
recordings and copies of real data that you make outside the repository and delete them
at the end, except what a red command you keep still needs; name its path. Never
move or delete what the owner gave you. A test gets made-up data of the same shape.

**Inside another skill,** such as `full-stop`, its rules for commits, pushes, questions and
the report apply, and "stop" ends only the work on this bug. A bug that is just as red on
the base branch and does not block the task is named in the report, not repaired.

## 1. One command that goes red

Build one command that shows this bug and can later show that it is gone. Roughly in this
order:

1. a failing test at the place where the bug can be reached
2. a request or a command line call with fixed input, compared with the right output
3. a script in a hidden browser that checks page, console and network
4. a recorded request, event or file, played back through the code
5. a small harness around the one part that breaks
6. many random or repeated runs, if it only happens sometimes
7. the same input through the old and the new version, or `git bisect run`
8. a script that tells a person what to click and records what they see, if nothing else
   works

The command is good enough when you have run it and it

- **goes red on this symptom,** the one the owner described, not on some error nearby. Red
  means that it fails by itself, with an assertion or an exit code. A printed value that
  somebody has to judge is not red
- **enters where the users enter,** with the same call and input as they do
- **gives the same answer every time.** Fix time, random seed, order, network. If the bug
  is random, raise its rate until a run of the command nearly always catches it
- **is fast,** seconds rather than minutes
- **runs without a person,** apart from case 8

**Random bugs:** one green run proves nothing, here and in every later step. Note how often
it failed in how many runs, and afterwards run it so often that the old rate would have
shown it several times. **Slow ones:** the command measures, several runs under the same
conditions, and is red above a limit taken from the earlier value or the owner's target.
Report both numbers.

Read the full error message, the stack trace and what you need to build the command. Do
not read on to form a theory before it is red.

**If there is no way to make it fail:** stop. Say what you tried and ask for what is
missing: access to the place where it happens, a log or recording without secrets, or
permission to add logging there. Do not repair on suspicion, and do not call it fixed.

## 2. Make it small

Remove input, data, settings and steps, one at a time, and run the command after each. Keep
only what turns it green when it is taken away.

## 3. Find out where

- **Several systems involved,** such as app, server, database or CI: note at every border
  what goes in and what comes out, run once, and look for the first border where it is
  wrong. Search only behind it.
- **It works somewhere else:** put the working and the broken case side by side and list
  every difference, also those that "cannot matter".
- **It used to work:** look at what changed since, code as well as versions, settings and
  data.
- **A wrong value deep inside:** follow it back to the place where it first is wrong. That
  is where the repair belongs, not where it shows.

## 4. Test causes one at a time

Write down three to five possible causes, the likeliest first, each with a prediction: "If
it is X, then changing Y turns the command green."

Show the list to the owner, who may know the answer, but do not wait for them.

Then test one after the other and change one thing at a time. Prefer a debugger or a look
at the running state to logs, and a few logs at the deciding places to many. Start every
temporary log line with the same unusual mark, such as `[DBG-7f3a]`, so that all of them
can be found again. For something slow use a profile or a query plan instead of logs.

The cause is found when you can switch the bug on and off with it. "It is green now" alone
does not show that.

If the whole list is refuted, go back to step 3 with what you learned and write one new
list. If that is refuted too, end as after three failed repairs. A change made
only to test a cause is taken back before the next test and is not a repair. A change
that was meant to stay and did not help is a failed repair, whatever you call it.

## 5. Repair

1. Turn the small case into a test at a place where the bug really occurs, and see it fail
   for the right reason. If there is no such place, say so instead of writing a test that
   proves nothing; that is a finding about the code.
2. Repair the cause with the smallest change. No other improvements along the way.
3. See the test pass, then run the command from step 1, unchanged, on the original, full
   case. If callers need a change for it, change them too; if they are not in reach, look
   for a repair that needs none. Guessing what a caller meant is not such a repair, even if
   it turns the command green: it is wrong for the callers who meant something else. If
   there is none, the label is "Ursache gefunden" and the next step names what the callers
   have to do.
4. Look for the same mistake in other places. Repair it only where it is the same cause,
   and name the rest.

If a repair does not help, take it back completely before the next one.

**Red only on a live system:** your repair is not there yet, so red proves nothing against
it. Prove it on a copy or with the test, and name the command to run after the release.

**The cause is not in the project's code:**

- **A wrong test:** show from the specification, the callers or the history what is right,
  correct the expectation, and show that the test still goes red when the code is wrong.
  Never loosen, skip or repeat a test to get it green. If you cannot show what is right,
  ask.
- **A dependency:** change its version or work around it in the project. Never edit the
  installed copy.
- **Data:** repair what wrote it, and prove that on a copy where the data is written anew.
  Stored data is changed only with the owner's yes. Until then the command may stay red on
  the old data; that is no failed repair, so keep it. The label is "Ursache gefunden", and
  the next step is the change of the stored data.

## 6. Clean up

At every ending, also without a repair: search for the mark of your log lines and remove
them all. After a repair run the red command again on the cleaned code, a random bug as
often as step 1 asks; if it is red, that was a failed repair. Then delete throwaway scripts
and stop what you started. If the bug is not fixed, or the command is still to be run after
the release, keep its script outside the repository and name its path.

Then run the checks of the repository. Put the cause into the commit or pull request text,
so that the next person finds it.

## After three failed repairs

Stop; a fourth attempt only adds to the damage. Take the attempts back and write a handover
for a fresh session, where the project keeps such notes, otherwise in your answer: the
command that goes red, what is proven, what is ruled out and by which observation, what
was tried, the open question. Name the model the owner's instructions foresee for hard
cases.

## The report

In the owner's language, readable in 20 seconds:

```
**<Behoben | Repariert, noch nicht live | Ursache gefunden | Nicht gefunden>:** <symptom in plain words>
**Ursache:** <one or two sentences, with file and line>
**Beleg:** <the one command, unchanged: result before, result after; or how the bug can be switched on and off>
**Geändert:** <what; other places with the same mistake>
**Nächster Schritt:** <one action>
```

If a version without the repair is still in use somewhere, the label is "Repariert, noch
nicht live", never "Behoben", also after the shortcut for plain errors.

Leave out lines that would be empty, and translate the labels if the owner writes in
another language. If a bug from the middle of another task is fixed, one line is enough;
if it is not, say so in the report of that task.
