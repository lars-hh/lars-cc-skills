---
name: go-live
version: 1.0.0
license: MIT
description: "Brings merged work to its users and proves that it works there: finds the project's own way of rolling out, writes down the way back, rolls out, checks version, database and the changed function itself, and goes back by itself if that fails and no data is lost. Load it before the first command that changes a running system: 'ausrollen', 'ja, ausrollen', 'deploy das', 'live nehmen', 'bring es live', 'mergen und live ausrollen', 'erst Test, dann Live', 'mach einen TestFlight-Build', 'roll it out'. Also for 'ist das schon live?', 'was läuft gerade live?' and for going back ('roll das zurück'). For servers, websites, scheduled jobs and TestFlight. NOT for merging alone (full-send), NOT for setting up a new server or a first installation, NOT for the cause of an error on a live system (diagnosing-bugs)."
argument-hint: "[<what>] [nur Test | zurück]"
allowed-tools: Read, Glob, Grep, Bash(git status:*), Bash(git fetch:*), Bash(git log:*), Bash(git show:*), Bash(git diff:*), Bash(git merge-base:*), Bash(git rev-parse:*), Bash(git ls-remote:*), Bash(gh pr view:*), Bash(gh pr list:*), Bash(gh pr checks:*), Bash(gh run list:*), Bash(gh run view:*), Bash(gh run watch:*)
---

# Go live

"Rolled out" is what the script prints. Live means that a user gets the new version and
the thing that was changed works for them. The time between the two is where rollouts go
wrong, so this skill ends with a proof and not with a command.

## What the words allow

| The owner says | Then |
|---|---|
| "ausrollen", "live nehmen", "deploy", or yes to your proposal to do so | Everything that is merged, changes of the database included, after a copy. With a test environment that one first, then live |
| "mergen und ausrollen" | First the merge with `full-send` (`full-send:full-send`) and its gate, then this. If it is missing, merge only what is reviewed and green |
| "nur auf Test" | Stop after the proof there |
| "ist das live?", "was läuft?" | Only look: the live state from step 1, and step 5 as far as it changes nothing. Answer in one line with the evidence |
| "roll das zurück" | Step 1, then step 6 |
| Nothing about it | Do not roll out, also after a merge. Name it as the next step |

One yes covers one rollout. After going back, a second attempt needs a new one.

**Ask in only these two cases,** once, with everything in one message:

1. **It cannot be taken back:** data is deleted or overwritten without a copy that can be
   restored, people get messages, new costs arise, a release goes to the public.
2. **Something goes along that the owner does not know of:** changes that are in the merged
   state but not live yet, that do not belong to this task and that neither the owner's words nor
   your proposal have named. List them in one line each.

If nobody answers, nothing goes live; report "Nicht ausgerollt" with the question. When you
propose a rollout yourself, name in the proposal everything that goes along, so that the yes
covers it.

## 1. Find the way and the live state

**The way** is the one this project already has: `Rollout` and `Live-Prüfung` in
`.compass/CAPTAIN.md`, a runbook, a deploy script, a workflow, the instruction file, a skill for
exactly this deploy. Read the
script before you run it: what does it take along (a commit, or the files that happen to lie
there), what does it overwrite or delete on the other side, does it make a copy, does it check,
does it go back by itself? What it does itself, let it do. If there is no way, do not invent
one: say so, propose one and stop.

**What is live now,** read from the running system and not from a note: the commit or version,
the state of the database, since when. If the system cannot say which version it runs, use the
image, the file times or a text that only the new version has, and say so.

**Nobody else is at it.** Look for a running deploy workflow, a lock, another thread with the
same task. Wait for it, do not run beside it.

## 2. Prepare the way back

- **The target** is a commit on the default branch of the remote, freshly fetched, with green
  checks. Never the working folder. If the script copies files, run it from a clean worktree
  of exactly this commit.
- **Is the live commit part of it?** `git merge-base --is-ancestor <live> <target>`. If not,
  somebody has repaired something directly on the live system or from a branch, and this
  rollout would remove it. Stop and report it.
- **What goes along:** the merged changes between live and target. Case 2 above.
- **What the new version expects:** migrations, new or renamed settings, new services. Compare
  the names of the settings with those on the live side, never print values. A missing one
  often breaks nothing and quietly switches the function off. Set what you can; if a value is
  missing that only the owner has, do not roll out.
- **The copy:** if anything touches data, make one right before and check that it can be used:
  it opens, and the number of rows in the main tables is right. Put it where the project keeps its
  copies, otherwise next to the data, not into a temporary folder.
- **Try the target on such a copy,** away from the live system, if it can be started there: apply
  the migrations, start it, use the changed function. First make sure that the copy reaches
  nothing real: a port that is free, no live database, no mail, no paid service; its settings are
  a copy too. Test data rarely has the empty field that
  the live data has. If it fails there, nothing goes live.
- **The way back, written down as a command** that still works tomorrow, without folders of this
  session, with the version it leads to, and whether the old version runs with the changed
  database. For TestFlight and stores there is none: say so.
- **The proof, written down before:** which function you will use, at which address, and what
  must be seen. Run it now once. What is already red now says nothing later.

## 3. Test first

If there is a test environment, do steps 4 and 5 there first, completely. If it fails there,
live stays untouched, and the run ends with "Nicht ausgerollt" and the cause.

## 4. Roll out

If the merge itself sets the rollout off, steps 1 and 2 come before the merge, and the merge is
this step.

Use the project's way, with a command that ends by itself, and read its whole output. Note the
time. If it breaks off halfway, do not start it again: first find out what is running now, then
step 6.

## 5. Prove it

All three, on the running system and through the address the users use:

1. **Version:** the system itself says that it runs the target, every part of it: page, server,
   background jobs. That it answers proves nothing, the old one did too.
2. **Database:** the state of the migrations there is the one the target expects. Compare both
   numbers. "Nothing to do" is a result only if you have seen both.
3. **Function:** use what was changed, once, the way a user does: open the page, press the
   button, call the command. Look at what comes back, not at the status code: an empty list and an
   error message come with 200 as well. Then one thing that was there before.

Make a real call first and measure afterwards; some programs start their work, migrations
included, only with the first one. Get around the cache of browser and network. Do not write
into real data for the proof: use a test account, or an entry you can take back and do. If the
function sends something or costs something, prove it up to there and say so.

At the end read the log since the time of the rollout for errors that were not there before.

For TestFlight: the build is processed, the testers' group has it, and its number is the one you
built. You cannot use it on the device, so the label is "Live, nicht ganz geprüft", with the
one thing the owner should try.

If you cannot prove one of the three, the label is "Live, nicht ganz geprüft" as well.

## 6. If it fails

| What you see | Then |
|---|---|
| The rollout broke off and the old version still runs, proven as in step 5 | Leave it. "Nicht ausgerollt" |
| It fails, and going back loses nothing: no change of the database, or the old version works with the changed one | Go back at once, without asking |
| It fails, the old version cannot work with the changed database, but the change can be undone without losing a row, such as a renamed column | Write the undoing down as one script and try it on a fresh copy together with the old version. If the page works there and all rows are there, do the same live, without asking |
| It fails, and only the copy of the database helps | Only if nothing was written since the copy; check that, do not assume it. Otherwise stop here, change nothing more, and ask: what does not work, what was written since, what each way costs |
| Inside it works, only the public address does not | That is the network in between, not the version. Do not go back; look there |
| It was red before the rollout too | Not caused by it. Do not go back; report it |

Before going back save the log and the state of the failure, going back often deletes them.
Afterwards prove the old version just as in step 5. Only then is it "Zurückgerollt". The default
branch still has the broken change, and the next rollout would bring it back: say so.

Do not repair on the live system and do not try again. Look for the cause with
`diagnosing-bugs` if it is there; the repair is a new pull request.

## 7. Leave the way behind

If the project did not say how it is rolled out, checked or taken back, or said it wrong, write
down what really worked: in the place where it says so today, otherwise in `docs/rollout.md`
with a line in the instruction file. Commands and addresses, never passwords. As a small pull
request, which you do not merge.

## The report

In the owner's language, readable in 20 seconds:

```
**<Live | Live, nicht ganz geprüft | Zurückgerollt | Nicht ausgerollt>:** <what users can do now, or why not>
**Stand:** <old> → <new>, <time> · mit dabei: <pull requests, changes of the database>
**Geprüft:** Version <what the system said> · Datenbank <there = expected | nicht betroffen> · Funktion <address, what you did, what you saw>
**Zurück:** <the command> · Kopie: <where, from when>
**Offen:** <what was not checked, the question from above, the cause of the failure>
**Nächster Schritt:** <one action>
```

One line for each label; what you had to work around goes under "Offen" in a few words. Leave out
lines that would be empty, but never "Geprüft": what was not checked is named there.
With a test environment, one line for it is enough if it was green.
