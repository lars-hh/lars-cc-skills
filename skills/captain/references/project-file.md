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
| Repository that excludes `.compass`, own or team | uncommitted in the main checkout, plus a copy in the captain home |
| Team repository that does not exclude `.compass` | only the copy in the captain home. Tell the owner, and do not change the ignore rules |

`git check-ignore -q .compass/CAPTAIN.md` returns 0 if the path is excluded. A team
repository is one that other people commit to as well. There the file is **never**
committed: only one person coordinates with it. If it is unclear whether it is a
team repository, treat it as one.

In a public repository do not write machine, account or customer names into it.
Refer to abilities from the roster instead, for example "a machine with
`Live-Prüfung`".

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
- Versioniert: ja | nein, Kopie im Captain-Home
- Übergabe-Commit: nein | ja, direkt | ja, als PR
- Nachschlagen: <documents or notes that explain machines, checks and operations> | keine

## Live-Prüfung

- Befehl: `<command that shows which commit is live>` | keine
- Live heißt: <what the output must show>
- Geht von: jedem Rechner mit `Live-Prüfung` | <other condition>

## Rollout

- Skripte: `<path>` | keine
- Reihenfolge: <for example backup, test, live, proof>
- Merge rollt automatisch aus: ja | nein
- Migrationen: <where they are, what has to happen before>

## Merge-Regeln

- Wer: Besitzer-Thread | nur der Besitzer selbst
- CI: <checks that must be green>
- Review: <how many, by whom, which fallback is allowed>
- Sperren: <when nothing may be merged> | keine

## Geschützt

- Dauerläufer: <thread link, why> | keine
- Nie anfassen: <threads, branches, worktrees> | keine

## Grenzen

- Threads gleichzeitig: <number>
- Konten und Rechner: <what is allowed for this project, or excluded>
```

| Field | Used by |
|---|---|
| `Live-Prüfung` | evidence for Done, `classification.md` |
| `Rollout`, `Merge-Regeln` | the three levels, `approvals.md`; `Sperren` and order of merges, `steering.md` |
| `Geschützt` | protection, `classification.md`; also the clean-up, `worktrees.md` |
| `Threads gleichzeitig` | how many threads may work at once, replacements included |
| `Konten und Rechner` | where replacements, reviews and night runs may go |
| `Übergabe-Commit` | whether the captain commits the handover after `feierabend`, and how: `output.md`, "Handover". Without an entry it is `nein` |
| `Nachschlagen` | where the captain looks before it asks the owner, `questions.md` |

No secrets, and nothing that changes daily. States belong in the ledger.

## If it is missing

- **`status` and dry runs** go on without it and write nothing. The header says
  "keine Projektdatei". Done then rests on merge or commit only; say that live was
  not checked and that long-running threads are unknown.
- **Writing commands** ask **once**, as one question in the form of
  `questions.md`. Look up first what the repository shows by itself: default
  branch, checks, rollout scripts, existing instructions. Put that in as a
  proposal and ask only for the rest. The question shows the template filled in,
  open entries marked with "?": "Passt das so als Projektdatei? A) ja · B) mit
  diesen Änderungen: …". Then write the file from the answer.
- **Never guess.** What the owner leaves open goes in as `unbekannt`. Unknown
  live check: threads with merged work stay Unproven. Unknown merge rules: no
  merge is ordered. Nothing is settled before the owner has named the
  long-running threads or said that there are none.
- As long as the owner does not answer, nothing is settled, sent or started. The
  ledger is kept as usual: the inventory, this question, and the questions of the
  threads with their numbers. So the owner can answer all of them in one go, and
  none is shown first without a number and then again with one.

If a run shows that an entry is wrong, report the difference and ask. The owner
decides about rules; the captain only writes them down.
