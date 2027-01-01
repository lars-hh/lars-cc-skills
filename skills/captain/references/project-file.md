# Project file `.compass/CAPTAIN.md`

The skill knows how a captain works. This file knows the project: what live
means, who may merge, what must not be touched. Read it at the start of each run.

Contents: [Where it is](#where-it-is) · [Versioned or not](#versioned-or-not) ·
[Template](#template) · [If it is missing](#if-it-is-missing)

## Where it is

1. `.compass/CAPTAIN.md` in the main checkout. In a linked worktree that is the
   folder above `git rev-parse --path-format=absolute --git-common-dir`.
2. If it is not there: `projects/<project>.md` in the captain home.

If both exist and differ, the one in the main checkout counts. Show the
difference to the owner once, then refresh the copy in the next writing run.

## Versioned or not

| Repository | Where the file goes |
|---|---|
| Own repository in which `.compass` is versioned | in the repository, like the other compass files |
| The same, but the project has a `Begleitpflicht` | in the captain home until a thread has brought it into the repository by pull request (`output.md`, "Companion files"). Never uncommitted in the main checkout |
| Repository that excludes `.compass`, own or team | uncommitted in the main checkout, plus a copy in the captain home |
| Team repository that does not exclude `.compass` | only the copy in the captain home. Tell the owner, and do not change the ignore rules |

`git check-ignore -q .compass/CAPTAIN.md` returns 0 if the path is excluded. A team
repository is one that other people commit to as well. There the file is **never**
committed: only one person coordinates with it. If it is unclear whether it is a
team repository, treat it as one.

**What goes into a repository counts as public** unless you know that only the owner
can read it. Then the file there holds no names of machines, accounts, models or
customers, no host names or addresses, no paths outside the repository, no quotes and
no thread links. Entries that need one of these, such as the `Befehl` of the live
check, `Nachschlagen` or `Pflichtlektüre für neue Threads` outside the repository,
or `Nie anfassen`, say "siehe Captain-Home" there. `Konten und Rechner` refers to
abilities from the roster, for example "a machine with `Live-Prüfung`"; entries that
need a thread link, such as `Dauerläufer`, say "siehe Captain-Home" and stand in the
copy there. For these entries the copy counts. Read the file again before any commit that takes it
along, and correct it; if that is not possible, do not commit.

The captain commits nothing in the project except the handover, and that only if
`Übergabe-Commit` says `ja`. That commit covers all of `.compass/` and takes this
file along. With `nein` a versioned file that was changed stays uncommitted until
the owner commits it or has a thread do so; name it as open in the wrap-up.

## Template

Field names are fixed and in German, like in the ledger.

```markdown
# Captain-Projektdatei: <project>

- Kurzname: <short name, as in the captain home>
- Repository: <host>/<owner>/<repo>
- Hauptzweig: `main`
- Versioniert: ja | ja, Datei im Repo steht noch aus | nein, Kopie im Captain-Home
- Übergabe-Commit: nein | ja, direkt | ja, als PR
- Begleitpflicht: <files or command that a change under `.compass/` needs in the same commit> | keine
- Nachschlagen: <documents or notes that explain machines, checks and operations> | keine

## Live-Prüfung

- Befehl: `<command that shows which commit is live>` | keine
- Live heißt: <what the output must show>
- Sichtprüfung: <how to see a change as the owner sees it: page, account, read only> | keine
- Geht von: jedem Rechner mit `Live-Prüfung` | <other condition>
- Zeitgesteuerte CI: `<workflow file>`, `<workflow file>` | keine

## Rollout

- Skripte: `<path>` | keine
- Reihenfolge: <for example backup, test, live, proof>
- Merge rollt automatisch aus: ja | nein
- Migrationen: <where they are, what has to happen before>

## Merge-Regeln

- Wer: Besitzer-Thread | nur der Besitzer selbst
- CI: <checks that must be green>
- Review: <how many, by whom, which fallback is allowed>
- Merge hält auf: alles | nur <kinds of findings>, sonst Issue
- Sperren: <when nothing may be merged> | keine
- Dauerfreigabe: nein | ja, seit <YYYY-MM-DD> | ja, mit Ausrollen, seit <YYYY-MM-DD>

## Neue Threads

- Branch- und PR-Regel: <how branches are named, how a pull request names its issue, for example `Closes #n` or `Teil von #n`, what its text must hold> | keine
- Pflichtlektüre für neue Threads: <files in the repository, in the order of reading> | keine

## Geschützt

- Dauerläufer: <thread link, why> | keine
- Nie anfassen: <threads, branches, worktrees> | keine

## Grenzen

- Threads gleichzeitig: <number>
- Team-Arbeit: ja | nein
- Konten und Rechner: <what is excluded for this project, or tied to a condition> | keine Einschränkung
```

| Field | Used by |
|---|---|
| `Live-Prüfung` | evidence for Done, `classification.md` |
| `Sichtprüfung` | what may be told to the owner as live and visible, `classification.md`, "Live is what the owner can see" |
| `Merge hält auf` | which findings of a review hold up a merge and which become an issue: `approvals.md`, "What holds up a merge". Only the owner sets it |
| `Rollout`, `Merge-Regeln` | the three levels, `approvals.md`; `Sperren` and order of merges, `steering.md` |
| `Dauerfreigabe` | whether a merge may be ordered on a thread's notice and carried out at night, and with `mit Ausrollen` a rollout by day, without the owner's next command: `approvals.md`, "Standing approval". `ja, seit` alone means merging only. Only the owner sets it |
| `Zeitgesteuerte CI` | whose last run is looked at in every inventory: `inventory.md`, "Scheduled CI runs" |
| `Geschützt` | protection, `classification.md`; also the clean-up, `worktrees.md` |
| `Threads gleichzeitig` | how many threads may work at once, replacements and packages of a plan included |
| `Branch- und PR-Regel` | goes into the brief of every thread started from a plan. Whatever it says, the issue numbers stand in thread title and branch: the next plan recognises by them that an issue is taken |
| `Pflichtlektüre für neue Threads` | what such a thread reads before it starts. `Nachschlagen` is for the captain, this is for the threads |
| `Team-Arbeit` | whether the work belongs to a team. With the roster it decides which accounts are allowed: `roster.md`, "Accounts" |
| `Konten und Rechner` | narrows that choice further |
| `Übergabe-Commit` | whether the captain commits the handover after `feierabend`, and how: `output.md`, "Handover". Without an entry it is `nein` |
| `Begleitpflicht` | who writes the handover and how this file gets into the repository: a thread by pull request, `output.md`, "Companion files" |
| `Nachschlagen` | where the captain looks before it asks the owner, `questions.md` |

No secrets, and nothing that changes daily. States belong in the ledger. A field that
is missing in an existing file counts as `unbekannt`, `Übergabe-Commit` and
`Dauerfreigabe` as `nein`, `Merge hält auf` as what the instructions of the repository say,
otherwise as `alles`. `Zeitgesteuerte CI` counts as `keine` and is filled in when the file is
next written.

## If it is missing

- **`status` and dry runs** go on without it and write nothing. The line `Geprüft` says
  "keine Projektdatei". Done then rests on merge or commit only; say that live was
  not checked and that long-running threads are unknown.
- **Writing commands fill it in themselves as far as they can,** and never show the
  template to the owner. Three kinds of entries:

| Entry | How it gets its value |
|---|---|
| Can be read from the repository, the forge or T3: `Kurzname`, `Repository`, `Hauptzweig`, `Versioniert`, `Nachschlagen`, `CI`, `Zeitgesteuerte CI` (the workflows with `schedule:` in `.github/workflows`), `Skripte`, `Begleitpflicht`, `Branch- und PR-Regel`, `Pflichtlektüre für neue Threads`, `Übergabe-Commit: nein`, `Dauerfreigabe: nein`, `Merge hält auf` (what the instructions of the repository say, otherwise `alles`) | set without asking. `Dauerfreigabe` is never asked for; the owner says it by themselves. `Begleitpflicht` and the two entries for new threads stand in the instructions of the repository (`CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`); if they say nothing about it, `keine`. How pull requests name their issue can also be seen in the last merged ones |
| Holds up this run | one question each, in the form of `questions.md`, see below |
| Everything else | `unbekannt`. It is asked only when a step needs it, then alone |

**What holds up a run:**

1. **Long-running threads,** as soon as there is something to settle, nudge or ask.
   "Welcher Thread soll immer offen bleiben?" The options are the candidates from the
   inventory, with a recurring scheduled task or named as a coordinator, and "Keiner".
   Recommend one only with a reason that was seen.
2. **Who may merge,** as soon as a pull request is open. "Wer darf hier mergen?" The
   thread that owns the work, after checks and review, or only the owner.
3. **How many threads at once,** only for `verteilen`, and there before the plan. "Wie
   viele Threads dürfen hier gleichzeitig arbeiten?" Without the number nobody can say
   what starts and what waits. No other command asks for it.
4. **Whether this is team work,** only for `verteilen`. "Ist dieses
   Projekt Team-Arbeit?" That other people commit to the repository is a reason to
   recommend yes, and never enough to enter it without asking.

Ask 1 and 2 first, in the same dialog as other questions that hold up the run. 3 and 4 are
one dialog of their own, before the plan. Look who answered (`approvals.md`, "Who
answered"), then write the file from the answers and what was read, and save it before
acting.

**What `unbekannt` means until it is asked:**

| Entry | Then |
|---|---|
| Live check | threads with merged work stay Unproven. If nothing else keeps one from being settled, ask this entry alone: is merged enough here (`keine`), or how can live be checked? |
| `Merge rollt automatisch aus` | a merge counts as a go-live and needs its own yes |
| `Wer` | no merge is ordered |
| `Sichtprüfung` | nobody has looked as the owner: say that with everything that is reported as live |
| `Review` | one independent review, as `approvals.md` asks for |
| `Threads gleichzeitig` | start no more than one replacement at a time. `verteilen` asks before it plans; its dry run shows the order without saying how many start at once. What takes a place is in `verteilen.md`, step 3, "Room" |
| `Team-Arbeit` | `verteilen` asks before it plans and starts nothing until then. Everywhere else it counts as `ja`; if no account is left that way, ask this entry alone |
| `Konten und Rechner` | no further restriction |
| `Branch- und PR-Regel`, `Pflichtlektüre für neue Threads` | the brief tells the thread to follow the instructions of the repository. No question |
| `Dauerläufer` | nothing is settled, nudged or replaced |

As long as the owner has not answered these questions, nothing is settled, sent or
started that depends on them. On a first run that is intended. The ledger is kept as usual: the inventory and the
questions of the threads with their numbers.

**Never guess.** An entry that was read is marked with its source in brackets, so the
owner can correct it.

If a run shows that an entry is wrong, report the difference and ask. The owner
decides about rules; the captain only writes them down.
