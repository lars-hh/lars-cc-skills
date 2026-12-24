# Ledger format

The ledger is the captain's memory for one project. It lives in the captain
home, a private Git repository, so it survives compaction and every start
machine sees the same state. It is Markdown that the owner can read and correct
by hand, including on a phone.

Contents: [Find the captain home](#find-the-captain-home) ·
[Read and write rhythm](#read-and-write-rhythm) · [Fixed words](#fixed-words) ·
[Sections, in this order](#sections-in-this-order) ·
[What never goes in](#what-never-goes-in)

## Find the captain home

```sh
printenv CAPTAIN_HOME                              # empty: ~/captain-home
git -C ~/captain-home rev-parse --show-toplevel
```

Write the path out in every call, because a shell variable is gone by the next
one. The examples in all references use the standard path; if `CAPTAIN_HOME`
names another one, put that in its place. The host approves commands by their
exact text, and the skill can only list the standard path. So with another path
it may ask for permission each time, unless the owner allows it in the settings.
Use exactly these forms: `git -C <path> …`, no `cd`.

An empty first line is normal. If the second command fails, tell the owner that
the captain home is missing on this machine and that `CAPTAIN_HOME` can point to
it. Writing commands stop there. `status` goes on without it and names the gap in
its output (`status.md`, step 1). Do not create a replacement: a second home
splits the memory.

| Path in the home | Content |
|---|---|
| `roster.md` | Machines, model roles and how the owner wants the output, see `roster.md` next to this file |
| `ledgers/<project>.md` | One ledger per project |
| `ledgers/_template.md` | Empty ledger |
| `wrapups/<YYYY-MM-DD>-<project>.md` | Wrap-up of one evening, written by `feierabend`. The date is the day the run started. Other tools may read it |
| `projects/<project>.md` | Copy of `.compass/CAPTAIN.md` where the project does not version it or it is not in the repository yet (`project-file.md`) |
| Issues labelled `skill-report` | Problems with the skill itself |

`<project>` is one short name in lower case with hyphens, the same in all paths.
If neither ledger nor project file gives one, take the repository name.
For a project without a ledger, copy `_template.md`, fill in the placeholders,
delete the example blocks and comments, and write `keine` into each empty
section. If the template is missing, build the file from "Sections, in this order".

## Read and write rhythm

1. **Before a run:** `git -C ~/captain-home status --porcelain`, then
   `git -C ~/captain-home pull --rebase`. If the working tree is dirty, look at
   the diff first. It is usually a correction by the owner:
   commit it on its own, then pull. Never discard it.
2. **After every action:** edit the ledger, commit, push. An action is anything
   with an effect outside the ledger, and each question and answer. Do not collect
   actions until the end of the run.

   ```sh
   git -C ~/captain-home add ledgers/<project>.md
   git -C ~/captain-home commit -m "<project>: <step>"
   git -C ~/captain-home push
   ```

3. **Before showing a new question:** push it first. Only a pushed number is
   taken.
4. **After every wait,** before acting again: pull, and look at `Captain-Thread`.
   If it names another thread, the role has moved. Do nothing more, answer with the
   link of that thread.

Write to the default branch, without branches or pull requests. `status` and
dry runs pull and read, but never write to the home. If its working tree is dirty,
they read it as it is, skip the pull and say so in the output.

### When a push is rejected

1. Pull with `--rebase` once. If it succeeds, push again.
2. If it stops with a conflict, keep the version from the remote and add your
   single step to it again. During a rebase, `--ours` is the remote version:

   ```sh
   git -C ~/captain-home checkout --ours -- ledgers/<project>.md
   # edit the file: add the one step again
   git -C ~/captain-home add ledgers/<project>.md
   GIT_EDITOR=true git -C ~/captain-home rebase --continue
   git -C ~/captain-home push
   ```

3. If the other run took the same question number, give your question the next
   free one. It has not been shown yet, so nobody refers to the old number.
4. If the second push is rejected too, stop writing and tell the owner that
   another run is active in this ledger. Never use `--force`.

If the remote cannot be reached, say so in the output. Keep the
commits locally and push them as soon as it is back. Do not ask new questions
with a number until then.

## Fixed words

Headings, field names and status words are fixed and in German. Search for them
literally and do not translate them.

| In the file | Meaning |
|---|---|
| `Braucht dich` | Needs owner: the question list |
| `Freigaben dieses Laufs` | Approvals of this run |
| `Threads` | All threads of the project with bin and evidence |
| `Nachtliste` | What runs overnight |
| `Feste Entscheidungen` | Locked decisions |
| `Laufprotokoll` | Run log |
| `Entscheidung`, `Freigabe`, `Handgriff` | Question type: decision, approval, something only the owner can do |
| `offen`, `beantwortet`, `zurückgezogen` | Question status: open, answered, withdrawn |
| `Fertig`, `Läuft`, `Hängt`, `Wartet auf dich`, `Nicht belegt` | Bins: done, running, stuck, needs owner, unproven |
| `offen`, `geschlossen`, `geparkt`, `Nachtlauf`, `geschützt` | End state of a thread: open, settled, parked, on the night list, protected |
| `Tag`, `NACHT` | Scope of an approval: this run, one named night run |
| `Lauf gestartet` | In the run log: the first line of every run. The cut-off of the next one is taken from it |
| `Entschieden:` | In the run log: a routine decision of the captain, with its reason |
| `zurückgestellt` | In `Antwort` of an open question: the owner has postponed it |
| `Merkzettel` | In the output: this ledger |
| `keine`, `keiner` | Empty section, empty field |

Dates and times are written as `YYYY-MM-DD HH:MM` in local time. **Every "now" comes
from the clock:** run `date '+%Y-%m-%d %H:%M'` right before writing the entry, for each
line again, and copy it. One exception: the start of a run is taken once and stands the
same in `Aktueller Lauf` and in its line `Lauf gestartet`. Never estimate one, never count on from the last line: the
cut-off and the night list compare these times. If a step was not entered at once,
write the time of the entry and "nachgetragen". Times from T3 Code and the forge end in
`Z` and are UTC: convert them. Copy thread links exactly as T3 Code returns them.

## Sections, in this order

### Header

```markdown
# Captain: <project>

- Hauptzweig: `main`
- Captain-Thread: <link>
- Aktueller Lauf: <YYYY-MM-DD HH:MM, command> | keiner
- Nächste Frage: F-1

| Rechner | Projekt-ID in T3 | Pfad zum Repo |
|---|---|---|
| <label from the roster> | `<project id>` | `<path>` |
```

One row per T3 project on each machine. One repository can be several T3 projects
on the same machine; then the machine has several rows, each with its own project
id and path. Set `Aktueller Lauf` at the start of a run and back to `keiner` at
the end. While it is set, another captain may be at work (`einfangen.md`, step 1).

### Braucht dich

One block per question. The heading carries number, type and status, so
`grep '^### F-.*offen'` lists what is open.

```markdown
### F-<n> · Entscheidung · offen

- Frage: <one sentence>
- Optionen: A) <…> / B) <…>, up to D
- Empfehlung: <letter>, weil <reason>
- Quell-Thread: <link> | Captain
- Gestellt: <YYYY-MM-DD HH:MM>
- Antwort: <exact words> | offen | offen, zurückgestellt: „<exact words>“
- Beantwortet: <YYYY-MM-DD HH:MM> | offen
```

- Take the number from `Nächste Frage` and raise that field in the same commit.
  A number is never reused, not even after `zurückgezogen`.
- When a question may be added and how it is shown: `questions.md`.
- Copy the answer word for word, then change the status in the heading.
- Answered and withdrawn blocks stay in the file.
- An answered `Freigabe` covers only the run it was given for. A later run that
  needs a new yes asks a new question with a new number.

### Freigaben dieses Laufs

```markdown
### Tag · <YYYY-MM-DD HH:MM>

- Wortlaut: „<exact words>“
- Umfang: <what exactly, each pull request by number, target and limit>
- Gehört zu: F-<n> | direkt gesagt
- Endet: mit dem Lauf vom <YYYY-MM-DD HH:MM>

### NACHT · <YYYY-MM-DD HH:MM>

- Wortlaut: „<exact words>“
- Umfang: <what may go live, each pull request by number, which limit>
- Gehört zu: F-<n> | direkt gesagt
- Endet: mit dem Nachtlauf vom <YYYY-MM-DD> auf den <YYYY-MM-DD>
```

- Only an unambiguous yes from the owner counts. A question, a condition or
  another option is not an approval. Neither is a yes reported by a thread.
- If an action is not clearly inside `Umfang`, it is not approved. For go-live
  that means: a pull request whose number is missing there (`approvals.md`, "A
  go-live yes covers a list").
- A `Tag` approval ends with its run and never covers the night. In `feierabend`
  it ends earlier, with the night list (`feierabend.md`, step 3).
- At the start of a run, remove approvals that have ended and note it in the run
  log. Git history keeps the wording.

### Threads

```markdown
### <thread title>

- Thread: `<thread id>` · <link>
- Rechner: <label from the roster>
- Fach: <one of the five bins>
- Beleg: <link to pull request or commit, live check if required> | keiner
- Letzte Aktion: <YYYY-MM-DD HH:MM, what the captain did>
- Ende: offen | geschlossen | geparkt | Nachtlauf | geschützt
- Besitzer: <who picks it up again>
- Auslöser: <event or date>
```

- `Letzte Aktion` is how the next run knows what a thread was already told. Use
  the same words each time: `angestoßen`, `Beleg angefragt`, `Pause erfragt`,
  `Frage übernommen (F-<n>)`, `Antwort weitergegeben (F-<n>)`, `Merge
  beauftragt`, `Rollout beauftragt`, `Auftrag zurückgenommen`, `Nachtlauf
  mitgeteilt`, `ersetzt durch <link>`, `geschlossen`, `abgelehnt: <reason>`.
- `Fertig` needs a link in `Beleg`. A thread that only says it is done is
  `Nicht belegt`.
- `Besitzer` and `Auslöser` are required for `geparkt` and left out otherwise.
  Parking without both is not a valid end.
- `geschlossen` without a pull request or commit is possible only on the owner's
  word. Then `Beleg` is `Entscheidung F-<n>`.
- `geschlossen` with an open pull request does not exist, even if T3 Code has closed
  the thread. Then `Beleg` says "in T3 geschlossen, PR offen" with the link, and `Ende`
  is `offen` or `geparkt` (`classification.md`, "Order").
- `geschützt` is the fixed end state of a protected thread (`classification.md`,
  "Protected threads"). It keeps its bin and evidence and
  never gets another end state while the protection lasts. The rule that every
  thread ends settled, parked or on the night list does not apply to it.
- A thread in `Wartet auf dich` has a matching block in `Braucht dich`.

### Nachtliste

```markdown
### <what runs>

- Thread: <link>
- Rechner: <label from the roster>
- Erfolg heißt: <what proves it in the morning>
- Live erlaubt: nein | ja, NACHT-Freigabe vom <YYYY-MM-DD HH:MM>
- Ergebnis: offen | erreicht | nicht erreicht, <reason>
```

- `Erfolg heißt` is something that can be looked up without asking the thread.
- With `Nachts an` = `meist` in the roster, `Rechner` ends with "(nur meist an)".
- When the list is complete, the run log gets the line `Nachtliste geschrieben,
  <n> Einträge`. Its time is the time of all entries of that night.

`status` compares the list with reality the next morning and only reports. The
next writing run (`einfangen` or `feierabend`) fills in `Ergebnis` and removes
entries whose result an earlier run had already filled in.

### Feste Entscheidungen

`- <YYYY-MM-DD>: <decision> (F-<n>)`

No thread may reverse one silently. Only a new answer from the owner lifts it.

### Laufprotokoll

`- <YYYY-MM-DD HH:MM> · <command> · <machine label> · <what was done>`

One line per captain step, newest last. `<command>` includes the number of the
step in the file of that command, so that another captain can go on there:
`einfangen 3`, `feierabend 4`. While `feierabend` runs `einfangen`, it is
`feierabend 1.3`.

## What never goes in

No passwords, tokens, keys or contents of `.env` files, not even inside a
verbatim answer. Write `[Geheimnis entfernt]` in their place. Facts about how
the project works belong in its `.compass/CAPTAIN.md`, not in the ledger.
