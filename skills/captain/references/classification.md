# Classification

Every thread of the inventory gets exactly one bin, one line of evidence and, if
it applies, a protection mark. At the end nothing is left over: the bins add up
to the number of threads found.

A wrong "still open" costs the owner one look. A wrong "done" buries work. When
in doubt, choose the bin that keeps the thread open.

Contents: [Order](#order) · [Evidence for Done](#evidence-for-done) ·
[Work without a code result](#work-without-a-code-result) ·
[What follows from a bin](#what-follows-from-a-bin) · [Parking](#parking) ·
[Protected threads](#protected-threads)

## Order

First match wins. The German word is what goes into the ledger and the output.

| # | Bin | Matches when |
|---|---|---|
| 1 | **Running** · `Läuft` | `waitingForInput` is not true, and: `status` is `running`, `waiting`, `queued`, `starting` or `preparing`; or `pendingBackgroundTasks` is not empty; or it watches an open pull request; or a child thread is still active |
| 2 | **Needs owner** · `Wartet auf dich` | `waitingForInput` is true, `pendingRequestCount` is above 0, or the last answer asks the owner for a decision, an approval or an action only they can do |
| 3 | **Stuck** · `Hängt` | `status` is `failed`, `interrupted` or `cancelled`; or the last answer names a next step that did not happen and nobody was asked |
| 4 | **Done** · `Fertig` | the evidence below is complete |
| 5 | **Unproven** · `Nicht belegt` | everything else |

Why this order:

- **A question beats Done.** A merged pull request with an open question under it
  is Needs owner. Settling it would hide the question.
- **Running comes first,** so nobody disturbs work in progress. A question in the
  text of a running thread is picked up when it stops.
- **An open request is not running.** While a question card is open, T3 Code keeps
  `status` = `running`, but the turn stands still until somebody answers. So
  `waitingForInput` = true decides before `status`: the thread is Needs owner.

Details that decide edge cases:

- `cancelled` with `startedAt` = null in the newest run: a waiting message was
  cancelled, not the work. Judge by the run before it.
- A child thread that failed to start is Stuck at once, also if it is settled.
  Its parent often does not know. Say which work was therefore never done.
- An open permission approval sets `waitingForInput` as well and is Needs owner.
  Only the owner can grant it, in that thread. How to tell it from a question card
  is in `inventory.md`, "Fields and traps".
- `rolled_back` was never observed. Read the thread, and never call it Done.
- A child on a machine that was not checked: the parent is not Done.
- A delegated child (`parentThreadId` is set) is judged by the same table. If it ended
  without a code result, its parent gave the job and knows what became of it: ask the
  parent for the evidence, not the child.
- A thread that is already closed but has an open pull request is never Done. If
  it asks the owner nothing and no open thread has taken the pull request over
  (linked there, or named as its next step), it is Stuck: nobody will merge it.
  If one has, it keeps the bin its last answer gives it, with that thread named.
  **Its end in the ledger is never `geschlossen`** while the pull request is open.
  Either the pull request gets its next step, which opens the thread again, or the
  end is `geparkt`: owner is the thread that has taken it over, otherwise the next
  captain run, trigger is "PR #<n> gemergt oder geschlossen". It gets no message only
  to be parked. Its worktree stays (`worktrees.md`, step 1).
- A thread that has refused its order (`angenommen: nein`) is Needs owner, although its
  fields say `completed` and it asks nothing. Its reason is the question.
- A routine question that the project's own files answer is no Needs owner. See
  `questions.md` for what the captain answers itself.
- An offer, or a question whose thread says itself that nothing changes without an
  answer, holds nothing up and is no Needs owner. The rest of the thread decides
  its bin. `status` gives such offers as a number, so that they are not lost.
  It is no offer if the last request itself was left undone for want of the
  answer, for example because the thread does not accept it from another thread.
- A failed thread whose work a later thread has finished stays Stuck, because the
  fields say so. Name the later thread and what it reached in its line. It is
  never nudged or replaced: that would do finished work again. If it is still open,
  the owner is asked once whether to close it (`einfangen.md`, step 3).

## Evidence for Done

One of the two ways, and the live check if the project file defines one.

**A. Pull requests**

1. At least one is linked, and all linked ones have the state `merged`. One that
   was closed without a merge breaks this way.
2. The newest merge is later than the last request. The merge time comes from
   the forge.

**B. Commit on the default branch, without a pull request**

1. The thread names a commit it made, or its branch holds at least one commit of
   its own. An empty branch is contained in every default branch and proves
   nothing.
2. After `git fetch`, `git merge-base --is-ancestor <sha> origin/<default>`
   succeeds in a checkout of the project. Without a checkout at hand:
   `gh api repos/<owner>/<repo>/compare/<default>...<sha> --jq .ahead_by`
   returns `0`. If `git remote` prints nothing, the repository has no other
   default branch than the local one: check against `<default>` without a fetch.
   With a remote, a merge that exists only locally is no evidence.
3. The commit is later than the last request: `git show -s --format=%cI <sha>`.
   One exception: if the last request was to bring exactly this commit to the
   default branch, the commit is older by nature. Then point 2 answers it.

**Live check, for both ways:** the command from the project file shows that this
change is live. It only counts from a machine that can run it (see `roster.md`).
Merged but not live, or not checkable from here, is Unproven with the evidence
"merged, live not shown".

**Live is what the owner can see.** A new version on the server proves the rollout, not
that the change shows. Before you tell the owner that something visible is live, have it
looked at the way they would see it (`Sichtprüfung` in the project file): the place, with
their data, today. Read only, and without asking the owner first. Then say where it is to be seen and what it depends on. If it
does not show yet, that is the first sentence: "Ausgerollt, aber bei dir erst ab Januar
sichtbar, weil deine Ziele dann beginnen." If nobody has looked: "Ausgerollt. Ob du es
siehst, ist nicht geprüft." This changes what you say; for the bin the live check above
counts. If they asked for several things under one name, answer for each part.

**The last request** is the newest message that asks for work, from the owner
(`createdBy` = `user`) or from the captain passing on the owner's answer. A
thread started by another thread has no owner message; there the assignment
counts. Messages between threads that only inform do not count. Neither does a
plain "thanks" from the owner. If it is not clear whether a message is a
request, it is one.

What is never evidence: the thread says it is finished, the run ended without an
error, tests passed in the thread, the pull request looks green, nothing has
happened for a long time.

### Reading a live system

Have the owning thread do the detailed live checks, including `Sichtprüfung`.
The captain may read the live version and health using the project's documented
check, or make the exact read the owner directly asks for. Apply the project's
access and data limits in either case.

- Use a read-only operation and read only what answers the question. For logs
  and data, limit the output at the source to counts, IDs and paths. Read
  contents only when the owner asks for those contents and the project permits
  it. Apply the same limits to what you pass on.
- Put a time limit where the work runs: inside the remote host or container
  for a command, in the database for a query that can outlive its client.
  A timeout on the local connection does not stop that work. If you cannot
  bound the read there, leave it to the owning thread.
- After the call, verify that its command or query ended, including after a
  timeout or a lost connection. If you cannot verify that, report the check
  as unverified and name the call that may still be running. Tell the owning
  thread only if the run and `steering.md`, "Sending", allow the message. In
  `status`, a dry run or any other case where it cannot be sent, tell the owner.

## Work without a code result

Research, answers and analyses leave no pull request, so they stay Unproven.
The captain does not settle them by itself. It asks the thread once for its
evidence. If there can be none, several such threads go into one question to the
owner: settle, park or continue. If the owner says settle, their answer is the
evidence.

## What follows from a bin

`status` stops after the bin. Writing commands go on:

| Bin | Next |
|---|---|
| Done | Settle it with `t3_thread_organize`, as the last action on this thread, after everything before it succeeded. If anything failed, leave it open and say why |
| Running | Leave it alone and count it. If it only watches a pull request, that one gets its next step (`steering.md`, "Sending") |
| Stuck | If a later thread has finished the work, name it and ask about closing. Otherwise nudge it once. If that fails or the thread is dead, start a new thread with a short handover (`steering.md`). If that does not help either, it becomes a question |
| Needs owner | Goes on the question list (`questions.md`) |
| Unproven | With an open pull request: its next step (`steering.md`). Otherwise ask once for the evidence: pull request, commit or live check. Without an answer it stays open and is reported |

Check the thread again right before settling. If a new message or run arrived
since the inventory, the old bin no longer counts.

**Nothing is closed for its age.** Old and quiet is also how finished work looks
that nobody picked up. T3 Code itself settles threads after a merge or after
some idle days. That setting belongs to the owner: do not change it, do not undo
it, and do not use it as an argument.

## Parking

Parking is a valid end for work that should go on later. It needs both:

- **Owner:** who picks it up. A thread, a person or the next captain run, and
  they have been told.
- **Trigger:** the event or date that wakes it. "Later" is no trigger.

An enabled scheduled task that is bound to the thread is such a trigger; name its title
and time. A thread that would be Done but still has one is parked on it, not settled:
the next run of the task writes into it.

Without both the thread stays in its bin. Do not snooze a parked thread in T3
Code: snoozed means protected, and no later run would pick it up. A thread with an
open pull request can be parked, but it is not settled while the pull request is
open, because reviews and checks reach only that thread. Parked is an end state,
not a sixth bin; the format is in `ledger.md`.

## Protected threads

The end state in the ledger is always `geschützt`.

| Protected | How to know |
|---|---|
| Pinned | `pinned` is true |
| Snoozed | `snoozed` is true |
| Long-running, or never to be touched | named in the project file; T3 has no field for it |

Protected threads are listed with bin and evidence like all others. The captain
never acts on them, except on a former captain thread, which the new captain unpins and
settles (`approvals.md`, "Handing over the captain role"): no message, no settling, no replacement, no answer passed on.
If one is stuck or waits for the owner, show it with its link and say that it is
protected; the owner answers in that thread.

The day's goal, every thread settled, parked or on the night list, expressly
leaves them out. A protected thread never counts against a clean desk.
