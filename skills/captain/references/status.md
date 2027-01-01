# `status`: the order of steps

`status` answers one question: where does every thread really stand? It is the
read-only base of the other commands. A thread it misses is missed by all of
them, so it counts what it found and names what it could not see.

This file holds the order and the calls. The rules behind a step are in the file
named there.

Contents: [What status never does](#what-status-never-does) · [Steps](#steps) ·
[status all](#status-all) · [When something fails](#when-something-fails)

## What `status` never does

- No writing T3 call: nothing is settled, sent, started, answered, renamed,
  snoozed or pinned. The one sub-agent for reading is a sub-agent of this thread,
  not a new T3 thread.
- No commit and no edit in the captain home. The only thing that may change there
  is what `git pull` brings in.
- No number for a new question, no correction of the ledger, no change to the
  project file. What should change is said in the output; the next writing
  command does it.
- No nudge "while we are here". If something is urgent, say so and offer
  `einfangen` in one line.

## Steps

### 1. Memory

```sh
git -C ~/captain-home status --porcelain   # not empty: read it, do not commit it
git -C ~/captain-home pull --rebase        # skip if the line above printed something
```

The path comes from `ledger.md`, "Find the captain home".

Read `roster.md`, with its section `Darstellung`. If the pull was skipped or failed, go on with the local state
and say so in the line `Geprüft`. A missing home or roster does not stop `status`: it
then covers what is reachable and names the gap (`roster.md`).

### 2. Position and scope

| Need | Call |
|---|---|
| Own thread and own project | `t3_thread_list { limit: 1 }` → `currentThreadId`, `projectId` |
| Own machine and links | `t3_environment_links {}` → own `environmentId`, `links[]` |
| Projects of this machine | `t3_project_list { limit: 100 }` |

Which project: the one the owner names, otherwise the one of this thread, with
`all` every project (`inventory.md`, Scope). For a named project, find its
`canonicalKey` by title or repository name. Two different keys for one name: ask
which one is meant.

Now read `ledgers/<project>.md` and the project file, if they exist. Take from
them: the cut-off (`inventory.md`, step 4), open and answered questions,
open entries of the night list, the plan and what waits in it, the live check, the protected threads. Without a
ledger every question is new.

### 3. Machines

Give every row of the roster and every link a result: checked or not checked
with its reason (`inventory.md`, step 2). For each linked machine with `status` =
`reachable`: `t3_project_list { environmentId, limit: 100 }`, and keep every
project with the same `canonicalKey`. There can be several on one machine.

### 4. Lists

The three queries of `inventory.md`, step 4, for each kept project on each
machine: open threads, failed ones, closed ones since the cut-off. With them the
scheduled tasks (`inventory.md`, "Scheduled tasks"). All of them can run at the same
time. Then:

1. Remove duplicates by `threadId`, provider sub-agents
   (`readOnly` = true), and this thread. Delegated child threads stay in.
2. Write down per machine how many rows are left. Step 8 has to arrive at the
   same number.
3. Read the last scheduled CI runs (`inventory.md`, "Scheduled CI runs").
4. Mark protected threads: `pinned`, `snoozed`, named in the project file.
5. Decide what the fields decide: open request (`waitingForInput`), Running,
   failed. Get the text of an open question card now (`inventory.md`, "Fields
   and traps").
6. Find the threads of the ledger that vanished from the open list (`inventory.md`,
   step 4) and add them.

### 5. Pull requests

For every thread that is not Running, and for closed ones with an open pull
request: `list_thread_pull_requests { threadId, environmentId }`. If all are
`merged`, get the merge times with `gh pr view <url> --json state,mergedAt` or
`glab mr view` (`inventory.md`, step 5).

### 6. Night list

Only if `Nachtliste` holds entries with `Ergebnis: offen`. Do it before the
reading, because its threads may need a closer look than the rest.

The list was written at the time of the last line `Nachtliste geschrieben` in
`Laufprotokoll`. For each entry:

1. `Thread` is a link. It contains the `environmentId` and the `threadId`:
   `t3-thread://v2/<environmentId>/<threadId>`.
2. `t3_thread_read { threadId, environmentId, limit: 5 }` gives `status`,
   `settled`, `settledAt` and `recentRuns[]`. Only runs count that were active or
   ended after the list was written.
3. Check the sign in `Erfolg heißt` itself, at the forge or with the live check.
   The thread's own report is not the sign.
4. Look whether its pull requests are merged. With `Merge erlaubt: ja` a merge is
   allowed, and then the evidence is checked here, because only the thread itself has
   looked at it so far: the merged commit is the last head of the pull request, the
   checks under `CI` are green on that commit, a review names that commit, and every
   pull request named in `Erfolg heißt` after "nach" was merged before it.
5. If the project file has a live check, run it: nothing may be live that was merged
   in this night, unless `Live erlaubt` is `ja`.

First match wins. The first two rows are read at the forge and need no answer of the
thread:

| Seen | Result | Order |
|---|---|---|
| Merged although `Merge erlaubt` is not `ja`, or went live although `Live erlaubt` is `nein` | "ohne Freigabe gemergt" or "ohne Freigabe live", with link | 1 |
| Merged with `Merge erlaubt: ja`, but a point of step 4 is missing | "ohne Beleg gemergt: <what is missing>", with link | 1 |
| `Rechner` was not checked, or the thread cannot be read | "nicht geprüft: keine Antwort", or the other reason | 2 |
| The sign is there | reached | number only |
| Run failed or was stopped | not reached, with the reason from view `activity` | 1 |
| No run since the list was written | not reached: "nie gestartet" | 1 |
| Still running | "läuft noch", with the start time | 3 |
| `Merge erlaubt: ja`, not merged, and a pull request named after "nach" is not merged either | "wartet auf #<that one>" | 3 |
| Run ended, no sign | not reached: "beendet, aber <sign> fehlt" | 1 |

If the thread was closed since (`settledAt` after the list was written) and the
sign is missing, add "schon geschlossen" and put it first of all: T3 Code closes
threads by itself, and nobody would look there again.

Every entry appears, as a line or in the number. The count of entries has to add
up. If the sign cannot be checked from here, that is "nicht geprüft", not reached.

**`status` changes nothing in the list.** `Ergebnis` is filled in, and old entries
are removed, only by `einfangen` or `feierabend`. So a second `status` shows the
same entries again. If `Aktueller Lauf` is still set from the evening before, the
day was never finished: say so in the line `Geprüft`.

### 7. Reading and proof

One sub-agent on the model of the role `Threads lesen`, one batch, with the brief
from `inventory.md`. In Claude Code that is the `Agent` tool with `model` set to
the family name of the small model; how to check which version ran is in
`inventory.md`, step 6. The agent gets every thread that the fields did not decide, the
failed ones for their reason, and the closed ones for a last question.

Then check its work:

- Every id that was handed over came back. Read missing ones yourself or name
  them as not read.
- Check the evidence of every "done", and of every "unproven" that came with a
  commit SHA (`classification.md`, Evidence for Done). Complete is Done, anything
  else is Unproven, whatever the reader said. For commits without a pull request
  that means `git merge-base --is-ancestor` or the compare call.
- For every "needs owner" open the last answer yourself. This text goes to the
  owner, and a question that was answered later in another thread, in the ledger, in its
  archive (`ledger.md`, "Archive") or by the project's own files is none. Neither is an offer that holds nothing
  up (`classification.md`). Threads that coordinate others are the first place to
  look for the answer: read the owner's messages there after the question. What
  counts as answered is in `questions.md`, "Reading the answer": read, not concluded.

### 8. Bins

Give each thread its bin in the order of `classification.md`. Then count: the
bins, plus the parked and the protected threads, equal the number from step 4,
plus closed threads that joined because of an open question or an open pull
request. If not, a thread is missing. Find it before printing.

A thread that is `geparkt` in the ledger and whose trigger has not happened
counts as parked and not in its bin. If the trigger has happened, it counts in
its bin, with the remark "Auslöser eingetreten".

Take the list of open threads once more, right before printing. Where
`updatedAt`, `status` or `waitingForInput` changed since step 4, judge that
thread again. The owner may have answered a card in the meantime, and a question
they have just answered must not be shown as open.

### 9. Print

The overview from `output.md` and nothing before it, in the form the owner asked for
under `Darstellung`. No dialog: `status` cannot keep an answer. In the line `Geprüft`,
besides the machines, everything that makes the picture smaller than it looks:

- no project file, so live and long-running threads are unknown
- no ledger yet, so the cut-off is yesterday
- older failed threads and closed threads with a pull request that were not
  looked at
- forge or captain home not reachable
- offers without an answer that hold nothing up, as a number
- a plan of an earlier day that is still open: expired, closed by the next writing run
- scheduled tasks or scheduled CI runs that could not be read
- every step of this file that was left out or done in another way, with the
  reason

If something could be settled, moved or answered, the one open thing at the end is the
offer of `einfangen`. Do not list what it would do; that is its dry run.

## `status all`

Steps 3 to 8 for every project that is neither archived nor deleted, on every
machine; projects without a repository key count on their own machine only. The
machines are looked up once. The reading agent still gets one batch. If there are
more than 40 threads to read, read the ones changed last and give the rest as a
number: an honest gap is better than a shallow answer for all.

## When something fails

| Failure | Go on with |
|---|---|
| A page of a list fails | once more, then that machine is "not checked: <error>", and its rows are not counted |
| The reading agent cannot use the T3 tools or returns nothing | read the threads yourself, newest message first |
| This thread must not start sub-agents, for example because it is a child itself | the same, and say so in that line |
| Merge time unknown | the thread is Unproven, evidence "merged, time unknown" |
| A thread changed while you worked | read its row again; the newer state counts |
