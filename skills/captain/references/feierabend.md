# `feierabend`: the order of steps

`feierabend` ends the working day of one project. It is `einfangen`, then every
thread is brought to its next pause, the finished worktrees go, the night list
is set, and the wrap-up says in six parts how things stand.

**The wrap-up is the last thing the owner sees.** It exists only after the
end-state check in step 5 has passed. Until then there is only the state of
things. A wrap-up written too early describes a day that is still going on.

| Step | Calls | Writes |
|---|---|---|
| 1 `einfangen` | those of `einfangen.md` | ledger |
| 2 Next pause | `t3_thread_send`, `t3_thread_wait`, `t3_thread_read`, `t3_thread_organize` | ledger: `Threads`, `Braucht dich` |
| 3 Night list, end of the plan | `t3_thread_read`, `gh pr view`, `t3_thread_send`; `t3_thread_launch` only for packages the owner wants tonight | ledger: `Nachtliste`, `Plan`, `Freigaben dieses Laufs` |
| 4 Worktrees | `scripts/wt_sweep.py`; on other machines through `delegate_task` | trash folder; ledger: `Laufprotokoll` |
| 5 End-state check | `t3_thread_list` | nothing |
| 6 Learnings | `compass capture`, `gh issue create` | `.compass/`, issues of the captain home |
| 7 Handover | `compass wrap` | `.compass/HANDOFF.md`, `wrapups/` in the captain home, ledger |
| 8 Wrap-up | none | nothing |

Save after every action, as in `einfangen`.

Contents: [Steps](#steps) · [Dry run](#dry-run) ·
[When something fails](#when-something-fails)

## Steps

### 1. `einfangen`

Run `einfangen.md` completely, without its step 6: it stays one run, and its
approvals stay valid until step 3.

**One part is left out, in its step 3 and in its step 5: no waiting package is
started,** also if an answer has just made room for one. A thread that
begins now would only have to be stopped again. The overview says in one line how many
wait and that they will not start today. That is no question. An open question
about packages that were not started, such as the start question, is not shown again and
needs no answer: step 3 withdraws it.

What the owner sees now is the overview, with the last line that says why the day
is not over yet (`output.md`, "Overview"), and then the questions (`questions.md`, "Form").

**Every open question needs an answer or a place to rest.** The owner can park
one instead of answering it (the option "Morgen entscheiden" or "Mach ich morgen", which in
`feierabend` every question has), or all of them at once
("park den Rest"). The question then stays `offen`, and its thread gets `geparkt` with the
owner as `Besitzer` and "Antwort auf F-3" as `Auslöser`, or the date they named.
In the question block `Antwort` becomes `offen, zurückgestellt: „<exact words>“`.
That also covers questions of the captain itself, which have no thread to park. If
"park den Rest" covers questions that were not shown yet, say how many in your
answer, so that the owner can still ask for them.
As long as one question has neither, there is no wrap-up. If the owner does not
come back tonight, the run stays open; the ledger holds everything and `status`
shows it in the morning.

If the owner answers something, do what follows from it (`einfangen.md`, step 5)
before going on.

### 2. Bring everything to its next pause

For every thread that is Running, Needs owner, Stuck or Unproven, and not protected,
and for a Done one that could not be settled because a scheduled task is bound to it.
A pause is one of these:

- its work is merged, and live where the project file asks for it
- its pull request is ready and only the merge or the go-live is missing
- its question is on the list and nothing else can be done without the answer
- it is parked with owner and trigger

Order what can still be finished today as usual: open pull requests get their next
step, merges go in their order (`steering.md`).

**No stop question goes to** a thread with an open question card, a closed thread, a
protected one, or one on an account that is not allowed here (`roster.md`, "A thread on
another account"). A thread whose question is on the list, and that can do nothing else
without the answer, is at its pause already. To all others send the stop question, as the lines `Asked` and `Done when` of the message form in
`steering.md`:

```
Asked: we are ending the day. Do not break off and do not hurry; finish the step
you are in. Then tell me:
1. What can still be done safely without the owner? Do that first.
2. If nothing: who takes this up again, and which event or date starts it?
3. What exists only on this machine? Commit it to your own branch, never to the
   default branch, and push it. Name files that must not be committed.
Done when: your last message answers 1 to 3, and what you committed is on the remote.
```

The answer decides:

| Seen | End |
|---|---|
| Done, with evidence | settle it (`einfangen.md`, step 3) → `geschlossen` |
| Can go on alone, needs no owner | night list, if step 3 allows it → `Nachtlauf` |
| Ready, but merge or go-live has no approval | `geparkt`, trigger "Antwort auf F-<n>" |
| Waits for another thread, a release, a date | `geparkt`, trigger is that event |
| Done, but a scheduled task is bound to it | `geparkt`, owner is the thread, trigger is the task with its time. No message needed |
| A new question | on the list, back to step 1 |
| No answer, refused, or nobody can say who goes on | question to the owner: close, park or go on. Never park it silently |

- Name as `Besitzer` only somebody who knows about it. A thread has been told by a
  message, the next captain run by the ledger, a person by the owner's word.
- A trigger must be something that can be checked: a merge, an answer, a date.
- A parked thread stays open in T3 Code. **Do not snooze it:** a snoozed thread is
  protected, and the next run would no longer touch it.
- If work is still running, wait for its pause (`steering.md`, "Sending"). If
  nothing wakes the captain, end the turn with the overview and say what it is
  waiting for. Go on when a thread or the owner reports.
- A thread that will not come to a pause today and may not run at night gets the
  owner's decision, not an interruption by the captain.

A closed thread with an open pull request that nobody finishes today is parked
without a message (`classification.md`, "Order").

### 3. Night list

**A thread may go on overnight only if all of this holds:**

1. The machine has `Nachts an` = `ja` or `meist` in the roster.
2. The work needs no owner: build, test, review, checks, pull requests up to the
   merge gate. With a standing approval for this project (`approvals.md`,
   "Standing approval") the merge of its own pull request too.
3. There is a sign of success that can be checked in the morning without the
   thread's word: "PR #12 open, all checks green on its last commit".
4. No merge happens by itself: `autoMergeRequest` of its pull requests is empty.
   If it is set, or cannot be read on another forge, the owning thread switches it
   off or confirms that it is off. This holds with a standing approval too: the
   thread merges a commit it has checked, the forge would merge whatever is there.
5. It runs on an account that is allowed for this project (`roster.md`, "Accounts" and "A
   thread on another account").

Look at `runtimeMode` from `t3_thread_read` as well. A thread in a mode that asks
for permission may go on the list, but it can stop at the first prompt. Say so in
the heading of its entry.

**Scheduled tasks** (`inventory.md`, "Scheduled tasks") that fire before the next
morning are night runs too, although nobody starts them now. Point 1 to 5 hold for
them, and the captain cannot read what they will do. So ask the thread they are bound
to, together with the stop question, what the task does and whether it merges or goes
live. A go-live that no `NACHT` approval covers becomes a question to the owner. So does
every merge by a scheduled task: the standing approval does not cover it, because
the captain cannot hand a task the conditions below. A task that fires later is only a trigger for parking.

**Go-live at night** only if the owner has agreed to exactly this night run; a standing
approval with `mit Ausrollen` holds by day only. If
one is wanted, ask a question of its own, type `Freigabe`, that names the run, the
steps with each pull request by number, and the limit. The yes is recorded as
`NACHT`. A yes from the day does not count, not even one to "alles live".
Before sending the order, apply the same scope check and visible-change
`Done when` as by day (`steering.md`, "Open pull requests").

For each entry:

1. Write it into `Nachtliste` with the fields from `ledger.md` and save. With
   `meist`, add "(nur meist an)" behind the label in `Rechner`.
2. Tell the thread: it may work through the night, up to where, and what the sign
   is. It stops before the merge. It asks nobody; a question goes into its last
   answer. With a `NACHT` approval: the exact words and the scope.
   With `Merge erlaubt: ja` it does not stop there. First put the night entries that may
   merge into **one chain** by `steering.md`, "Order", steps 1 and 2, so that each has
   exactly one place and no two can merge at once. Step 1 looks at every open pull
   request of the project: an entry that needs a pull request which is not in the chain,
   or that `Merge-Regeln` puts behind one, gets `Merge erlaubt: nein` and stops before the merge. The message replaces a merge
   order from the day and says so. It holds all of this:
   - the line `Dauerfreigabe` of the run log with its time and the owner's words, so
     the thread can check the approval
   - `CI`, `Review`, `Merge hält auf` and `Sperren` from the project file, word for word. How many
     reviewers look, for how many rounds and which findings hold up a merge comes from the
     instructions of the repository instead, if they say so
   - a closing word such as `Closes #12` stays only after `sign-off`, as in step 7 of `full-stop`
   - every pull request before it in the chain, by number, or "you are first"
   - it may merge its own pull request, by its own call and never by auto-merge, exactly
     the head commit for which it has read at the forge, right before the merge: every
     check of `CI` green on that commit, the review that `Review` asks for confirmed on
     that commit, no condition of `Sperren` holding, every pull request before it merged.
     If the project file is in the repository, it reads `Merge-Regeln` and `Rollout`
     there on the default branch at that moment, and merges only if they still say
     `Wer: Besitzer-Thread` and `Merge rollt automatisch aus: nein`,
     and `CI`, `Review`, `Merge hält auf` and `Sperren` as in this message. `Dauerfreigabe:
     nein` there stops it only if this field itself was changed after the quoted line of the
     run log (`git log -1 -s --first-parent --diff-merges=first-parent --format=%cI -G'Dauerfreigabe:' <branch> -- <file>`);
     an older one has not caught up yet
   - if one of these is missing, it leaves the pull request open and names in its last
     answer which one
   - nothing follows the merge: no rollout, no migration, no change of live data

   The sign of such an entry is `PR #<n> gemergt, nach #<a>, #<b>` (`ledger.md`,
   "Nachtliste"). A pull request left open because one before it was not merged is no
   failure of this thread; `status` says which one held the chain.
3. The thread gets `Ende: Nachtlauf`.

**Then the plan of the day ends.** Apply `ledger.md`, "Closing a plan", even if there
is room by now. The wrap-up names the issues that did not start and the unresolved
requests that still reserve their issues. A new plan needs a new yes. Apply the same
closing rule to any earlier plan if the run crossed midnight.

One exception, carried out **before** the plan is closed: the owner has said **in this run** that waiting
packages should run tonight (`approvals.md`, "Who answered"). Then add their words as a
further line under `Ja des Besitzers`, and start those that meet two lists: the conditions in `verteilen.md`, step
5, room and date included, and points 1 to 5 above. Each one gets its entry on the
night list like any other. What cannot start is closed with the rest.

**Then the approvals of the day end.** Take back every merge or go-live order that
was given and not carried out, except the merge of a thread that is on the night list
with `Merge erlaubt: ja`, and wait until the thread confirms or its state
shows that nothing is running. Without this somebody could go live at three in
the morning on the strength of a yes from the afternoon. Such a thread is then
parked.

At the end write one line into the run log: `Nachtliste geschrieben, <n>
Einträge`. `status` takes the time from it in the morning.

### 4. Worktrees

Only now, because the script has to know which threads are settled. The rules and
the exact calls are in `worktrees.md`.

1. **Two lists per machine,** what stays and what is settled (`worktrees.md`, step
   1). What stays comes from the ledger and the list of open threads, what is settled
   from the complete list of closed threads in T3 Code.
2. **Dry run on every reachable machine that supports it:** here directly,
   elsewhere through a delegated task.
3. **Show:** per machine how many go, how many stay, and the reasons, grouped.
4. **Apply,** again per machine. It needs no further yes: the folders go to the
   trash for 30 days and branches stay. Report from this second output.
5. The delegated tasks are threads of this project. Settle each one as soon as its
   result has been read; the result is in the run log.

A machine that cannot run the script, or whose task refuses the order of an agent, is
"nicht aufgeräumt" with its reason, as one line in the wrap-up (`worktrees.md`, "On
another machine"). That does not hold up the end of the day.

### 5. End-state check

Take the list of open threads again, for every project id on every checked
machine (`t3_thread_list { settled: false }`), and hold it against the ledger.
Every thread must have one of four ends:

| End state | Ledger | Holds if |
|---|---|---|
| settled | `geschlossen` | it is no longer in the list of open threads, and none of its pull requests is open |
| parked with owner and trigger | `geparkt` | `Besitzer` and `Auslöser` are filled in. Closed threads with an open pull request belong here too |
| on the night list | `Nachtlauf` | it has an entry with `Ergebnis: offen` |
| protected | `geschützt` | it is protected (`classification.md`, "Protected threads"). Listed with bin and evidence, untouched |

Besides that:

- Every open question carries `zurückgestellt` in its field `Antwort`.
- No plan is `offen` any more, and no package `wartet`.
- A thread that vanished from the open list although the captain did not settle it has
  been read once more (`inventory.md`, step 4).
- No order to merge or go live is still open, except the merge of a night entry with
  `Merge erlaubt: ja`.
- The captain's own thread does not count.

**If something is missing, there is no wrap-up.** Name each thread with its link
and what it lacks, and go back to step 2 for it. This includes threads that were
started while the run was going on. Then steps 3 to 5 again for the threads
concerned; the approvals of the day have ended, so a merge that goes live or a
rollout now needs a new yes. The owner can always end it with one word:
"park den Rest" gives every remaining thread the next captain run as `Besitzer`
and a date as `Auslöser`, tomorrow if they name none. A thread that is still
running and may not run at night is asked for its pause first.

A machine that was reachable at the start and is not now: its threads without a
proven end are named and need the same word. A machine that was never reachable
does not block, because nothing is known about it; the wrap-up says so.

### 6. Learnings

Look back at the run: what broke, what surprised, what had to be corrected.

- **About the project:** through `compass capture` into its `.compass/`. With a
  `Begleitpflicht` not here but with the pull request of step 7. The owner
  has asked for that with `feierabend`. Never into the memory of this machine or
  account; the other machines do not read it. A new rule for the captain in
  `CAPTAIN.md` is a proposal, the owner decides.
- **About this skill:** one issue in the captain home (`output.md`, "Learnings").
  The captain does not change the skill.

Nothing learned is a valid result. Do not invent anything to fill the part.

### 7. Handover

1. Write the text of the wrap-up in the form of `output.md`. Do not show it yet.
2. **Merges before the handover.** No ordered merge is still under way, and an open
   pull request that changes `.compass/` itself is merged, parked or takes the
   handover along (`output.md`, "Handover").
3. **Project:** the skill `compass:compass` with `wrap`. It writes
   `.compass/HANDOFF.md` in the main checkout. If the project has a `Begleitpflicht`,
   a thread does this in a worktree of its own instead, and it gets its end in the
   ledger like any other. What it gets as input, what must be
   left out and whether the captain commits it is in `output.md`, "Handover". If
   that opens a pull request, add its link to the text now, under
   `Offen und geparkt`, because the owner merges it. In `HANDOFF.md` it is
   missing; do not write that file again for it. From here on the text is final.
4. **Captain home:** the final text as `wrapups/<YYYY-MM-DD>-<project>.md`. The date
   is the day on which the run started, also after midnight. If the file is
   there from an earlier run that day, replace it. Git keeps the old one.
5. **Ledger:** `Aktueller Lauf: keiner`, remove the approvals of the type `Tag`, a line
   in the run log. Commit the ledger, the wrap-up and, if it changed,
   `projects/<project>.md`, and push.

Open pull requests appear only with number and link, never with a state. In the
morning the state is old, and `status` reads it fresh.

### 8. Wrap-up

Print the short form (`output.md`, "Wrap-up"); the complete one is in the captain
home. The run ends with it: no further call and no offer. If 7
failed in part, the wrap-up says which place is missing.

If something still happens afterwards, for example a thread reports, correct the
affected part in the file and tell the owner that one line.

## Dry run

Everything is computed and shown, nothing is sent, settled, moved, started or
saved. What runs all the same is in `approvals.md`, "Dry run". On top of the dry
run of `einfangen`:

| Step | In the dry run |
|---|---|
| 2 | the end each thread would get, or "würde nach der Pause fragen" |
| 3 | the entries that would be possible, with machine and sign, and what speaks against the others; the waiting packages that would be closed |
| 4 | the script without `--apply`, on this machine only. In the settled list are the threads that are closed and those that would be, in the keep list all others. Elsewhere a task would have to be started: "nicht vorab geprüft" |
| 5 | which threads would hold up the end of the day |
| 6 to 8 | only the places that would be written. No wrap-up, because there is no result yet |

## When something fails

| Failure | Go on with |
|---|---|
| compass is not installed here | write the wrap-up into the captain home and say that the handover in the project is missing |
| The remote of the captain home cannot be reached | commit locally, say so in the wrap-up. New questions cannot get a number, so their threads are parked with the next captain run as owner and "Captain-Home wieder erreichbar" as trigger. The other machines do not see this evening yet |
| The script ends with code 1, 2 or 3 | `worktrees.md`, "Reading the output". No other way to clean up |
| The delegated task fails, refuses or cannot start | that machine is "nicht aufgeräumt". Do not try a second way |
| The context was summarised on the way | `approvals.md`, "After a summary of the conversation", then go on here at the same step |
