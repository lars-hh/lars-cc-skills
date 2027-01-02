# `einfangen`: the order of steps

`einfangen` takes stock like `status` and then acts: it closes what is proven,
moves on what is stuck, and collects what only the owner can decide. It can run
at any time of the day. It does not clean up worktrees and writes no wrap-up.

This file holds the order and the calls. The rules behind a step are in the file
named there.

| Step | Calls | Writes in the ledger |
|---|---|---|
| 1 Start | Git in the captain home | header, `Freigaben dieses Laufs`, `Laufprotokoll` |
| 2 Take stock | those of `status` | `Threads`, `Nachtliste` |
| 3 Act per bin, then start waiting packages | `t3_thread_organize`, `t3_thread_send`, `t3_thread_launch` | `Threads`, `Plan`, `Braucht dich`, `Laufprotokoll` |
| 4 Show and ask | question dialog | `Laufprotokoll` |
| 5 Answers | `t3_thread_send`, `t3_pending_request` | `Braucht dich`, `Freigaben dieses Laufs`, `Feste Entscheidungen`, `Threads` |
| 6 End | none | header, `Laufprotokoll` |

**Save after every action,** with a commit and push of its own (`ledger.md`, "Read
and write rhythm"). If the run breaks off, the next one has to
know what was already sent.

Contents: [Steps](#steps) · [Dry run](#dry-run) ·
[The captain's own context](#the-captains-own-context) ·
[When something fails](#when-something-fails)

## Steps

### 1. Start

1. Note the time with `date`: it is the start of the run, before any line this run
   writes. Find and pull the captain home (`ledger.md`). Read `roster.md`. Without
   a home or a roster the command ends here.
2. Open `ledgers/<project>.md`, or create it from the template. Of a large one read only
   the header for now; the rest after point 4, when it is smaller.
3. **Is another captain at work?** Compare `Aktueller Lauf` and `Captain-Thread`.
   The first matching row counts:

   | Seen | Then |
   |---|---|
   | A run is set, and this thread was started to take it over | go on with it as described under "The captain's own context". Of point 4 only `Captain-Thread` with today's date is entered and the archive step done |
   | A run is set in another thread, and that one is active (`status` as in Running) | stop and give the owner its link |
   | A run is set in another thread that is open and waits, for the owner or for threads | the owner's command here moves the captain role to this thread, see below |
   | A run is set in this thread, or in one that is settled or failed | that run is over. Note it in the run log |

   **Moving the role.** The waiting run ends, and its approvals with it. An order
   to merge or go live that was not carried out yet is taken back, or gets a new
   yes here. Read the old captain thread from its last ledger line on, and enter
   answers of the owner that are missing. Tell the owner in one line that answers
   now belong here, and show the open questions in full once, because their text
   stands in the other chat. After point 4 unpin and settle the old captain thread; the
   ledger is its evidence.
4. **Close plans of earlier days** by the rule in `ledger.md`, "Closing a plan".
   The overview names packages that did not start and any unresolved requests that
   still reserve their issues. Nothing of an old plan is started. The plan of today
   stays as it is.
   Remove approvals that have ended. Enter `Aktueller Lauf` with the time from
   point 1 and `Captain-Thread` with today's date, save. The cut-off follows from it
   (`inventory.md`, step 4). The first line in the run log starts with the fixed words
   `Lauf gestartet`; the next run looks for them. Then move what is finished into the
   archive (`ledger.md`, "Archive").
5. Read the project file. If it is missing, fill in what can be read and note the one
   or two entries that hold up the run (`project-file.md`, "If it is missing"). They
   are asked first in step 4. Step 2 still runs, and the questions of the threads
   still go on the list. What depends on those entries in step 3 waits for the
   answer, the notes to threads as well.
6. If the owner has approved something with the command itself ("und bring alles
   live"), record the exact words now (`approvals.md`, "Who answered"). The list of pull
   requests follows at the end of step 2 (`approvals.md`, "A go-live yes covers a list").

### 2. Take stock

Steps 2 to 8 of `status.md`, complete, without its output. Then write into the
ledger, in one commit:

- **`Threads`:** one block per thread with bin and evidence.
- **`Plan`:** for each package that is `gestartet` with `Angenommen: offen` and whose
  thread has ended a run, enter the first line of its answer (`verteilen.md`, "When a
  thread reports"). One whose start failed: "After a failed start" there.
- **`Nachtliste`:** fill in `Ergebnis`. Remove entries whose result an earlier run
  had already filled in. A thread that was `Nachtlauf` goes back to `offen` and is
  treated by its bin like any other.
- **Parked threads:** has the trigger happened? If yes, back to `offen` and to its
  bin. If not, leave the thread alone and count it as parked.
- **`CI-Läufe`:** a line for each scheduled CI run that was not green and has none yet
  (`inventory.md`, "Scheduled CI runs"). Set a line to `ausgewertet` only if the place it
  links names this run and its cause. When such a line goes: `ledger.md`, "CI-Läufe".
- **Closed threads with an open pull request:** `Ende` is `offen` until the pull
  request gets its next step or the thread is parked (`classification.md`, "Order"),
  never `geschlossen`.
- **Approval given with the command:** identify and record the pull requests
  it covers at the end of this inventory. Check the release steps and show the
  approved scope before sending the rollout order (`approvals.md`, "A go-live yes covers a list").

### 3. Act per bin

In this order, the least risky first. **Right before each action read the thread
again** (`t3_thread_read { threadId, environmentId, limit: 3 }`). If a message or
a run was added since step 2, judge it anew. In team work a thread on an account
that is not allowed is not set to work, whatever its bin says: `roster.md`, "A thread on
another account".

#### Done: settle

1. The evidence is in `Beleg` and pushed. For several threads one commit is
   enough, because nothing has happened yet.
2. Look once more for an open question: in the last answer, in `Braucht dich`, and
   at `pendingRequestCount`. If there is one, the thread is not settled. The same if
   a pull request is still open or an enabled scheduled task is bound to it. With such a
   task enter `Ende: geparkt`, the thread as `Besitzer`, title and time of the task as
   `Auslöser`.
3. `t3_thread_organize { action: "settle", threadId, environmentId }`, one thread
   after the other. It is the last call for this thread; do not send a farewell,
   because a message opens it again.
4. When the call has succeeded: `Ende: geschlossen`, save. If it failed, the
   thread stays `offen` with the reason.

At the end take the list of open threads once more. None of the settled ones may
be in it.

#### Needs owner: take over the question

1. Go through "Is it a question for the owner?" in `questions.md`. If the
   answer is found or the question is routine, answer the thread and note it.
2. Otherwise search `Braucht dich`. If the question is there, add this thread as
   a source. If not, enter it with the next number and push.
3. Tell the thread once that the answer comes through the captain
   (`questions.md`). Not if it has a question card open, is closed already, or has
   refused to take orders from an agent.

An open permission approval cannot be taken over. It becomes a `Handgriff` with
the link of the thread.

#### Stuck: one nudge or one replacement

| Seen | Action |
|---|---|
| A later thread has finished the work | none, name that thread. If this one is still open, it goes into the question about closing (see Unproven), with the later thread as the reason to close it |
| Open pull request | its next step (`steering.md`, "Open pull requests") |
| Not nudged since it got stuck, and a nudge can help | nudge |
| Dead (`approvals.md`, "Who does the work") | replacement |
| Replacement failed too, or only the owner can remove the cause | question |

A child that never started is Stuck even if it is closed. Check first whether its
work is still missing.

#### Unproven: ask for the evidence once

| Seen | Action |
|---|---|
| Open pull request | its next step (`steering.md`, "Open pull requests") |
| Merged, but not live | rollout, with an approval of this run or the standing one only. Otherwise it goes into the approval question |
| Live state cannot be checked from here | none, say from which machine it can |
| Claims a result, no evidence, not asked yet | ask once: push it and name the pull request or commit, or say that there is none |
| Asked before without result, or no code result by nature | into **one** question for all such threads: close, park or go on |

Never settle such a thread by itself. If the owner answers "close", their answer
is the evidence: `Beleg: Entscheidung F-<n>`.

#### Running, protected, parked

List and count. No message. Two exceptions:

- A thread that is Running only because it watches its pull request: that pull
  request gets its next step (`steering.md`, "Sending").
- A parked thread that was never told who continues it: that is corrected.

#### CI runs without an owner

Each open line in `CI-Läufe` gets somebody who reads the log of that run and names the
cause, before the questions are shown. That is an open thread whose work the failure
touches or that works on its issue, and that may get a message (`steering.md`, "Sending"): a
routine order, with a comment that names the run and its cause as `Done when`. If there is
none, it is a question to the owner whether a thread shall be started for it.

#### Waiting packages: start the next one

After the bins, because a place may be free by then and a merge may have set a package
free. Not in a dry run, and **not as part of `feierabend`**.

Only if the plan of today has packages that are `wartet`: go through them by
`verteilen.md`, step 5, with all its conditions, and start as many as may start now. The
owner's yes to the plan covers that; no further question. A plan without a yes starts
nothing. What still waits is named with its reason: no room, or #<n> not merged yet.

#### The approval question

If go-live steps or migrations are waiting that neither an approval of this run nor the
standing approval covers, they become **one** question of the type `Freigabe` that names every step with its
link, pull requests with their number. Check what a short yes covers in
`approvals.md`, "A go-live yes covers a list", before sending any rollout order.

### 4. Show and ask

1. Everything that needs no answer is done and saved. Work of threads that does not
   depend on an answer goes on by itself.
2. The overview from `output.md`, as a message of its own.
3. The questions that hold up the run, at most four, as dialog or as text
   (`questions.md`, "Form"). Note in the run log which numbers were shown.

Without a question the turn ends after the overview. With questions as text it ends
after that message.

### 5. Answers

For each answer of the owner, one after the other:

1. Match it to its question (`questions.md`, "Reading the answer").
2. Record the exact words: in the question block, a lasting decision also under `Feste
   Entscheidungen`, an approval also under `Freigaben dieses Laufs` once it is clear who
   gave it (`approvals.md`, "Who answered"; that rule covers more answers than approvals).
   Save **before** anything is sent.
3. Pass it on to exactly the threads named as its source, with number and
   wording. An open card is answered through `t3_pending_request`.
4. A yes to the questions shown answers those questions. "Mach alles fertig" answers
   none of them.
5. Act on what the answer sets free: next step, next place in the order,
   replacement, parking. A waiting package only in `einfangen` itself or on a notice
   (`verteilen.md`, "Moving up"), never while it
   runs as part of `feierabend`, and never because a question was postponed
   (`verteilen.md`, "Room").

Then the questions that are still waiting, as dialog or as text, decided anew
(`questions.md`, "Form"), until each one has an
answer or is postponed. After the last one a short message: only what changed.

### 6. End

The run lasts until nothing is waiting any more, neither an answer nor an order,
or until the owner gives the next writing command. Then `Aktueller Lauf: keiner`,
a line in the run log, save. Approvals of the type `Tag` end with it.

As the first part of `feierabend` this step is left out: it stays one run.

## Dry run

Steps 1 and 2 without writing, then for every thread what would follow and why.
The rules are in `approvals.md`, the form in `output.md`. The only difference to
the real run: nothing is sent, started, settled or saved. So:

- No ledger yet: work with the empty template in mind, create nothing.
- Another captain is active: say so and go on, a dry run disturbs nobody.
- Waiting packages: which ones would start now, and what the others wait for. A plan of
  an earlier day is named as expired, not closed.
- No dialog opens. Questions are named by their subject, nudges and replacements with
  their text in one line.
- What depends on an answer or on the outcome of an earlier action is marked
  "danach", not predicted.

## The captain's own context

After a summary of the conversation the captain stays in its thread (`approvals.md`, "After a
summary of the conversation"). When and how to hand over is in `approvals.md`, "Handing
over the captain role". Do it
between two actions, never in the middle of one, and say it in one line: "Ich übergebe an
<link>, dort geht es weiter. Noch offen: 2 Fragen."

A fresh captain that takes over a running run starts at step 1, keeps the approvals and
goes on at the step named in the last line of the run log (`ledger.md`, "Laufprotokoll"). It takes a
new inventory first; it does not trust a state from the message. When it has taken
over, it unpins and settles the old captain thread, as soon as nothing runs there any more.

The captain's own thread is not part of the count. It stays open at the end,
because answers to open questions arrive there.

## When something fails

| Failure | Go on with |
|---|---|
| Push of the ledger rejected | `ledger.md`, "When a push is rejected". No further action before it is solved |
| A linked machine allows less than `full-access` | read and list its threads. What cannot be settled or sent is reported with that reason |
| `t3_thread_send` or `settle` fails | once more with the same `clientRequestId` where the call has one. Then report it, the thread keeps its state |
| It is unclear whether a message went out | read the thread. Only if it is not there, send it again |
| A thread does not answer | it keeps its bin. The next run sees in `Letzte Aktion` that it was asked |
| The owner does not answer, or the dialog comes back empty | the question stays open. Never act on the recommendation |
| The dialog is missing or fails | the same questions as text (`questions.md`, "Form") |
