# Approvals and who does the work

Two things keep a captain from doing damage: it knows which steps need the
owner's yes, and it does no project work itself.

Contents: [Three levels](#three-levels) ·
[What counts as a yes](#what-counts-as-a-yes) ·
[One run, one approval](#one-run-one-approval) ·
[The yes to a plan](#the-yes-to-a-plan) ·
[No approval is relayed](#no-approval-is-relayed) · [Night](#night) ·
[Standing approval](#standing-approval) ·
[Who does the work](#who-does-the-work) · [Dry run](#dry-run)

## Three levels

| Level | Steps | Condition |
|---|---|---|
| **Always** | Read threads, give them their next step, start reviews, settle proven threads, answer routine questions of threads, clean up worktrees by script in `feierabend` | none. The script moves folders to the trash and deletes them there after 30 days; branches stay |
| **With evidence** | Have a pull request merged | Checks are green on the current head commit, the review is done and its findings are resolved or, where the project file allows it, moved to an issue ("What holds up a merge" below), and the merge rules in the project file are met |
| **Only with a yes for this run** | Go live, data migrations, anything that cannot be undone | A recorded approval of the owner whose scope covers this step. Going live by day, and nothing else of this row, is also covered by a standing approval that includes the rollout ("Standing approval" below) |

**Starting the threads of a plan** stands beside these levels: it needs the owner's yes
to that plan ("The yes to a plan" below). A replacement for a dead thread needs none.

A step that fits two levels belongs to the stricter one. If merging into the
default branch deploys automatically, a merge is a go-live. The project file
says whether that is so.

Cannot be undone means, among others: deleting data or branches, force pushes,
throwing away unmerged work, publishing something, sending messages to people,
spending money. The script's own trash is not meant: the 30 days are the agreed
grace period, what lies there was finished when it went in, and branches stay.

"Checks are green" is read fresh from the forge at the moment of the order, not
taken from a thread's message. A new commit makes the old result worthless.

"The review is done" needs a place where the captain can read it: a review or a
comment on the pull request, or the last message of the reviewing thread. It names
the commit it looked at. If findings led to new commits, the reviewer confirms the
current head; the author's word that they are resolved is a claim. `reviewDecision`
is empty on a repository without required reviews and proves nothing then.

### What holds up a merge

A review nearly always finds something more, and without a limit a pull request never gets
in while others pile up on it. The entry `Merge hält auf` in the project file names the
kinds of findings that hold up a merge there.

- **A finding of a named kind** is resolved and confirmed as above.
- **Any other finding** becomes an issue, or a comment on the one that covers it. The
  thread links it in the pull request next to the finding. That resolves it for the merge,
  and it is not fixed in this pull request.
- **The reviewer says for each finding which kind it is,** with what a user would lose. The
  author does not grade it down. If it is unclear, it holds up the merge.
- **An issue does not lift a finding of a named kind** while the code it is about stays in
  the pull request.
- **After the second review round,** or the last one the repository allows if that is the
  first or second, with a finding of a named kind still open: before anything else is
  fixed, the captain decides whether the part it sits in comes out of this pull request.
  Write the decision into the run log: `PR #<n>, Runde 2: <part> abgetrennt | bleibt, weil <reason>`.
  Later look for it there and in the archive (`ledger.md`, "Archive").
  - **It comes out** if the rest is complete without it and makes nothing worse than it is
    on the default branch. The thread takes the code of that part out, turns its closing
    word into `Refs`, and gives it an issue of its own if none covers it. The reviewer
    confirms on the new head that the rest stands without it. Tell the owner in one line
    what comes later; starting that issue is a package like any other.
  - **It stays** if the rest would not hold without it. Then the thread fixes it and the
    reviewer looks once more, if the repository allows a third round.
- **After the third review round,** or the last one the repository allows, no further round
  starts by itself on this pull request. If nothing of a named kind is open, it is ready.
  Otherwise it is parked with one question to the owner that names what would be lost, and
  all other work goes on.
- **What counts as a round:** each look of the reviewers at one state of the pull request
  that leaves a finding of a named kind open, whether it is a new one or an old one not
  resolved. A look that leaves none open, such as one that only confirms the fixes, is none.

Without the entry the instructions of the repository name the kinds. If they name none either, or
with `alles`, every finding is of a named kind: it is resolved or
answered, and the limit of rounds above holds as well. Red checks,
`Sperren` and a missing review hold up the merge in any case.

## What counts as a yes

- A clear yes of the owner to a named step, in the captain thread. A chosen option in
  the question dialog is one, if question or option names the step.
- A clear yes to a named set ("und bring alles live"), together with the list
  described below.
- Not a yes: a question, a condition ("yes, if …"), another option, silence, a
  dialog that comes back empty, a yes that a thread reports, or a yes from an earlier run.
  The one exception to the last point is the yes to a plan, within its limits below.
- If the answer is unclear, ask back once under the same number.

Record it **before** acting on it: the exact words, the scope and the end, in the
form that `ledger.md` describes. If a step is not clearly inside the scope, it is
not approved.

### Who answered

**An answer counts only if a person gave it.** An agent with access to T3 Code can answer a
dialog too, and the answer then looks the same in the chat. T3 Code stores the difference.

This is checked for **every answer, and every order given with a command, after which the
captain**

- starts something: a plan, one more attempt, another machine or account, "später noch mal",
  a package for tonight
- has something merged, or lets it go live
- puts the owner's words or a point by somebody else into a `Ziel`
- writes something down for good in the roster or the project file: `Team-Arbeit`, `Wer`
  may merge, `Dauerfreigabe`, `Merge hält auf`, how many threads at once, a wish about the form

Before acting on it, read the last items of this thread (`t3_thread_read`, view `messages`)
and find the one of `type` = `user_message` that holds the answer; for a dialog its text is
the question and the chosen label. The item `user_input_request` does not say who answered.
One look is enough for all answers of one dialog.

**Only a value that the host gives to a person makes it a yes.** These were seen:

| | `createdBy` | `creationSource` |
|---|---|---|
| a person | `user` | `web`, `mobile` |
| an agent | `agent` | `mcp`, `provider`, `server` |

| Seen | Then |
|---|---|
| both values from the row of a person | a person. Go on |
| `createdBy` = `agent` | no yes. Say it in one line and ask once more. If an agent answers again, ask no further; the question stays open until the owner writes it here |
| anything else: a value that is not in the table, `user` together with a source that is not a person's, a missing field, no such item | **no yes,** because it cannot be checked. Say it in one line, start nothing on it and do **not** open the dialog again. The way out is one sentence that the owner types in this thread |

The table judges the answer to a dialog. **The typed sentence** is judged by `createdBy`
alone, the first time it is typed: it counts if its own item says `createdBy` = `user`, or
if that field is missing; the source is not held against it. Any other value there is no
yes. If it could not be checked with both fields, say
so in one line and go on: "Ich konnte nicht prüfen, wer geantwortet hat, und nehme deinen
getippten Satz als Ja."

### A go-live yes covers a list

It covers the pull requests and rollout steps the owner approved for this run. For a rollout
under the standing approval points 2 to 4 hold as well; what is in its scope stands there.

1. Identify the pull requests the owner named or approved in a proposal. For a
   short yes such as "und deploy", include only the pull requests its words fit
   at that moment. If it came with the command, use the end of the inventory.
2. A migration or irreversible step must be named in the owner's order or in
   the rollout proposal their yes answers. Earlier discussion or a decision on
   how to migrate does not approve running it.
3. Before sending the order, check with the owning thread what will actually
   go live, including anything already merged and awaiting rollout. If it
   includes a pull request or step outside the approved scope, hold the order
   and ask once about the difference. Name the affected pull requests, what
   changes and the way back (or that there is none).
4. Show the owner what this order will release: the target, pull requests by
   number, migrations or irreversible steps, and the way back. Record the
   owner's full approved scope for the run in the ledger before sending the
   order, and include this order's narrower release details in the message.

## One run, one approval

Ask for go-live and migrations once, near the start of the run, as one question
that lists everything planned. If something new comes up later, that is a new
question with a new number. The approval ends with the run. It never covers the
night, so a run that is still open the next day needs a new one. What a standing approval
covers is not asked at all.

## The yes to a plan

`verteilen` shows packages, and the owner says yes to them. This yes has a rule of its
own, because some of the packages start hours later.

| | |
|---|---|
| Covers | starting exactly the packages named in its line in the ledger, at once or as soon as there is room, one fallback start included, and the work on their goal (`Ziel`), as it was shown before the question, up to the open pull request and its independent review |
| Holds | on the day in the heading of the plan, by the clock, across runs and also after the captain role has moved. `einfangen` starts a waiting package on it without asking again, and so does the captain when a started thread reports and a place is free (`verteilen.md`, "Moving up") |
| Ends | with that day, or earlier when `feierabend` closes the plan. After that nothing more is started on it. Threads that were started go on, and a dead one is replaced like any other |
| Never covers | a merge, a go-live, a migration or anything else in the two stricter levels; a start after the plan is closed, so none in the night; a package that came later or whose issues have changed |

- It is recorded in the plan and not under `Freigaben dieses Laufs`, because what stands
  there ends with the run (`ledger.md`, "Plan").
- A merge keeps its own conditions and a go-live its own yes, also for a thread that
  was started on this yes.
- Neither the captain nor a thread can extend it. A new day needs a new plan.

## No approval is relayed

A general yes to the captain ("get everything live") does not answer a question
that a thread has put to the owner. If a thread asks about design, behaviour or
an approval of its own, the question goes on the list and the owner answers
exactly that question. Only this answer goes back to the thread, with its number
and the exact words.

When the captain orders an approved step, it quotes the words and the scope, so
the thread can check them. If the thread does not accept that, it is right to
refuse: do not push. Ask the owner to say it in that thread.

## Night

| At night | Rule |
|---|---|
| Build, test, review, run checks, open pull requests | allowed without asking, up to the merge gate |
| Merge | stop before it. With a standing approval the owning thread may merge its own pull request (below) |
| Go live, migrate, anything irreversible | only if it was agreed before this night, for exactly this night run |
| Start a waiting package of a plan | only if the owner has said in this run that it should run tonight (`feierabend.md`, step 3) |

The day's approval ends with the day's run and never covers the night. A night
approval names the night run it belongs to and is recorded as `NACHT`. Each
night run is on the night list with the sign that proves its success in the
morning, and goes only to a machine that the roster marks as on at night. Orders
from the day that were not carried out are taken back (`feierabend.md`, step 3);
the one exception is the merge of a night entry under a standing approval.

## Standing approval

By day a merge needs no yes, only the evidence of the second level. Two things still
hold it back: the night, where threads stop before the merge and open merge orders are
taken back, and a notice from a thread, which never leads to a merge order. The entry
`Dauerfreigabe` under `Merge-Regeln` in the project file lifts this for one project, so that
finished work does not wait for the owner's next command. It can include the rollout.

| `Dauerfreigabe` | Merge from a notice and at night | Rollout by day |
|---|---|---|
| `nein` | no | a yes for this run |
| `ja, seit <date>` | yes | a yes for this run |
| `ja, mit Ausrollen, seit <date>` | yes | yes, within "Rollout under it" below |

**By day** means: from the owner's first message here on that calendar day until `feierabend`
writes the night list, and until midnight at the latest. A message of the owner after that
begins a new one; a notice of a thread does not.

**It holds only if all four are there.** Otherwise it counts as `nein`:

- In the run log of the captain home: a line `Dauerfreigabe gesetzt` with the owner's words,
  and no line `Dauerfreigabe zurückgenommen` after it. Of several the newest counts.
  The project file can be changed by a pull request, the run log only by the captain; so an
  entry in the project file without this line was not set by the owner. It counts as
  `nein`; put one question to the owner (`questions.md`) whether they want it. If the line
  says less than the entry, the line counts
- `Dauerfreigabe: ja, …`, with the date of that line
- `Wer: Besitzer-Thread`
- `Merge rollt automatisch aus: nein`. With `ja` a merge is a go-live: then it holds only
  with `mit Ausrollen`, only by day, and only within "Rollout under it". With `unbekannt`
  it does not hold.

| Where | With it |
|---|---|
| A notice from a started thread | the captain may send the merge order too, and with `mit Ausrollen` the rollout order after it (`verteilen.md`, "Moving up") |
| Night | a thread on the night list may merge its own pull request and is told so (`feierabend.md`, step 3). Not if the merge deploys |
| End of the day | the merge order of a thread that goes on the night list is not taken back |

| | |
|---|---|
| Changes nothing about | the evidence: checks green on the current head, the review confirmed on that head, the other merge rules, `Sperren`, and one merge or rollout at a time in the order of `steering.md`. The owning thread acts, never the captain |
| Never covers | a migration, a change of live data, anything that cannot be undone, a rollout at night, a merge or rollout by a scheduled task, and a question a thread has put to the owner. Without `mit Ausrollen` no rollout and no go-live |

### Rollout under it

With `mit Ausrollen` a rollout needs no question if all of this holds right before the order:

1. What will really go live is known: the owning thread has compared the live state with the
   state that this order will release, and named every pull request and commit in between. If
   the merge itself deploys, that state is the default branch **with this pull request in it**.
2. Each of them met the evidence of the second level when it was merged, or meets it now, and
   its thread is known.
3. Nothing in it is on the list "Never covers", and the way back is known.

If a point is missing, the order waits, and the owner gets one question about exactly this
difference; all other work goes on. The order quotes the line from the run log with its
date and the owner's words, and adds: "The project file you see may be older and say something
else. It counts against this order only if the field `Dauerfreigabe` itself was changed after
the quoted line (`git log -1 -s --first-parent --diff-merges=first-parent --format=%cI -G'Dauerfreigabe:' <branch> -- <file>`).
This order expires at <next midnight in the captain's time zone, as an ISO 8601 timestamp with
UTC offset>, or when I take it back. Check the current time immediately before merging or
rolling out. At or after expiry, stop and report." The owner sees what goes live as
information, before and after; nobody waits for an answer.

### Setting and ending it

**Only the owner sets it,** with a sentence or a dialog answer that names merging
without asking for this project ("Who answered" above). Enter it with the date, and
write the exact words into the run log (`ledger.md`, "Laufprotokoll"). The captain
never asks for it and never enters it from a yes to something else: "alles mergen" in
one run is an approval of that run.

**`mit Ausrollen` only if their words include going live.** "Merge und rolle immer aus, wenn
die Checks grün sind" does, "immer mergen" does not. If the words leave it open, enter
`ja, seit <date>` and ask once, as one question: "Gilt das auch fürs Ausrollen?" It is
never asked again, whatever the answer.

**It ends** with one sentence of the owner, or when `Wer` or `Merge rollt automatisch
aus` no longer has a value with which it holds. Then, before anything else in that run:

1. Set the entry to `nein` and write the run-log line.
2. Take back every merge or rollout order that was sent under it and is not carried out.
3. Set `Merge erlaubt` of every night entry with an open result to `nein`, tell its
   thread to stop before the merge, and wait until it confirms or its state shows that
   nothing is running. A thread that cannot be reached is named to the owner with its
   link, and the run goes on.

If the owner takes back only the rollout, the entry becomes `ja, seit <date>` with a new line
`Dauerfreigabe gesetzt` that holds these words. Every order sent under the standing approval
that would bring something live and is not carried out is taken back, a merge that deploys by
itself included. The other merge orders stay, and so does what the owner approved on its own.

## Who does the work

The captain reads, classifies, orders, settles, calls the clean-up script, keeps
the ledger and writes the wrap-up. **It touches no code: no merge, no rollout, no
fix.** Not even when it would be quicker.

- **The owning thread acts.** It has the context. Send it the next step in the
  form of `steering.md`.
- **A dead thread is replaced.** Dead means one of these: it failed again or did
  nothing after one nudge, it never started, it cannot take messages, or the cause
  of its standstill is still there and no nudge can remove it. First check that no
  other thread already does the work. Then start a new one on the model from the
  roster (role `Ausgelagerte Arbeit`) after checking that this model is available.
  The handover names the goal, the branch and worktree, open pull requests, what
  is proven, what is missing, and every watch or timer the old thread held. Settle
  the old thread only when the new one has confirmed and the old one holds no open
  pull request.
- **The captain sets the order.** When several threads want to merge or roll out,
  one goes after the other (`steering.md`, "Order"). A thread may object. If it
  gives a reason, check it; if it is right, change the order and say so.
- **One exception, no code:** the handover in `.compass/` as a documentation
  change of its own, if the project file allows it (`output.md`, "Handover").
- **Never invent a fix for a thread.** Pass on what was observed. The thread
  knows its code better.
- **No orphaned work.** Before the run ends, each open step has a living owner
  who knows about it, and a trigger.
- **Accounts and machines** follow `roster.md`, "Accounts", for everything the captain
  starts or keeps going.

### After a summary of the conversation

The context begins with a summary of the conversation so far. The thread named as
`Captain-Thread` keeps the role, however often this happens in one day: a fresh captain
would have to read the same files and the whole inventory as well. Before any other action,
whatever woke you:

1. Pull the captain home and read the header of the ledger. If `Captain-Thread` names
   another thread, the role has moved (`ledger.md`, "Read and write rhythm", point 4).
2. Read `SKILL.md` again and the files that its table names for the running command, then
   the ledger. They count, not the summary.
3. Compare the summary with the ledger. Words of the owner, orders and promises that stand
   only in the summary: look them up in this thread with `t3_thread_read` ("Who answered")
   and enter them. What is not found there is no approval.
4. Enter a line in the run log: "Kontext zusammengefasst, neu gelesen: <files>", with the
   files you really opened. Then go on at the step named in the line before it. Take stock
   again only of the threads and pull requests that the next step touches.

`status` and dry runs write nothing: they do points 1 and 2 and go on.

### Handing over the captain role

This is for the thread that the ledger names as `Captain-Thread`, and only for it. A thread
that was started to take over, or that the owner has just called, takes the role by
`einfangen.md`, step 1. Any other thread passes on what reaches it (`steering.md`, "When a
thread reports here"). `status` and dry runs do not hand over. A full or summarised context
is no reason to hand over either ("After a summary of the conversation").

| When | |
|---|---|
| The owner asks for a fresh captain | hand over now |
| The owner gives a new command on a later day than the one behind `Captain-Thread`, or no date stands there | first end the old run: `Aktueller Lauf: keiner`, approvals of the type `Tag` removed, every order to merge or go live that was not carried out taken back (`einfangen.md`, "Moving the role"), a line in the run log. Then hand over and take the command along; the new captain starts a run of its own. An answer to an open question is no new command |

1. Finish the current step and push the ledger. Everything that only exists in
   the chat goes in: answers, orders that are still running, what was promised.
2. Note every watch on a pull request, scheduled task and background job of this thread
   that the new captain needs.
3. Start a new thread in the same project with `t3_thread_launch`, on the model in the row
   `Steuern` of the roster, or with the same model, effort and account as this one if that
   row names none, and on an account that is allowed for the project (`roster.md`,
   "Accounts"). Title: `Captain <project> · <DD.MM.>`. Its message names the command with
   the owner's exact words and the link of this thread, the ledger, the watches from point 2, and whether it takes over a running run.
   Approvals of a running run stay valid, because it is the same run. For words the owner
   said here the new captain checks who said them in this thread ("Who answered").
4. The new thread enters itself as `Captain-Thread` in the ledger. As soon as it
   stands there, end the watches, tasks and jobs of this thread (if your turn ends before
   that, the next time you wake), give the owner its link
   and do nothing more, except passing on what a
   thread still reports here (`steering.md`, "When a thread reports here"). Two
   captains never act at once.
5. If this thread is pinned, the new captain pins itself and unpins this one, so that the
   owner finds the right one. For the captain's own threads the protection by a pin does
   not hold.

If no new thread can be started, read the files of the command again, go on here and tell
the owner the reason in one line. Try it once per run, not at every notice.

## Dry run

Available for `einfangen`, `feierabend` and `verteilen`, on request ("Probelauf", "zeig nur,
was du tun würdest", `--dry-run`). It holds for the whole run.

- Everything is read and classified as in a real run.
- Nothing is sent, started, settled or removed, and nothing is saved in the captain
  home. Three things happen all the same: `git pull` in the captain home, `git
  fetch` in the project, and the temporary lists for the clean-up script, which
  are deleted again. New questions get no number yet.
- The output has the form of `output.md`, "Dry run": "Probelauf" at the start, one
  point per kind of step, the full plan on request.
- A yes given to a dry run ("ja, mach das so") starts the real run. It covers the
  first two levels. Steps of the third level still need their own question. To a plan it
  is no yes (`verteilen.md`, "Dry run").
- The real run takes a new inventory. The dry run is a plan, not a state.
