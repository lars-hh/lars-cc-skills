# Ledger format

The ledger is the captain's memory for one project. It lives in the captain
home, a private Git repository, so it survives compaction and every start
machine sees the same state. It is Markdown that the owner can read and correct
by hand, including on a phone.

Contents: [Find the captain home](#find-the-captain-home) ·
[Read and write rhythm](#read-and-write-rhythm) · [Fixed words](#fixed-words) ·
[Archive](#archive) · [Sections, in this order](#sections-in-this-order) ·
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
| `roster.md` | Machines, model roles, strengths and how the owner wants the output, see `roster.md` next to this file |
| `ledgers/<project>.md` | One ledger per project |
| `ledgers/archiv/<project>-<YYYY-MM>.md` | What the ledger no longer needs, moved there by script ("Archive" below). Search it, never read it whole |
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
   actions until the end of the run. **Enter as done only what has succeeded:** `geschlossen`
   after the settle call, not before it. If an entry turns out wrong, correct that entry
   and leave the lines about things that did happen, such as a failed start.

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
| `Plan` | Packages of issues, from the proposal to the started thread |
| `Threads` | All threads of the project with bin and evidence |
| `Nachtliste` | What runs overnight |
| `Feste Entscheidungen` | Locked decisions |
| `Laufprotokoll` | Run log |
| `Entscheidung`, `Freigabe`, `Handgriff` | Question type: decision, approval, something only the owner can do |
| `offen`, `beantwortet`, `zurückgezogen` | Question status: open, answered, withdrawn |
| `Fertig`, `Läuft`, `Hängt`, `Wartet auf dich`, `Nicht belegt` | Bins: done, running, stuck, needs owner, unproven |
| `offen`, `geschlossen`, `geparkt`, `Nachtlauf`, `geschützt` | End state of a thread: open, settled, parked, on the night list, protected |
| `offen`, `geschlossen` | State of a plan: it still counts, or its day is over |
| `vorgeschlagen`, `wartet`, `gestartet`, `gestrichen`, `nicht gestartet` | State of a package: proposed, approved and waiting, started, dropped, never started |
| `vergeben`, `möglicherweise erledigt`, `unklar` | Why an issue is not in a package: taken, possibly done, no checkable result |
| `Fehlstart` | A start of a package that failed before any work |
| `Nutzungsgrenzen` | Accounts at their usage limit |
| `angenommen: ja`, `angenommen: nein` | First line of the answer of a thread started from a plan; goes into the field `Angenommen` |
| `klein`, `normal`, `schwer` | Strength of a package, see `roster.md`, "Strengths" |
| `Tag`, `NACHT` | Scope of an approval: this run, one named night run |
| `Lauf gestartet` | In the run log: the first line of every run of `einfangen` and `feierabend`. The cut-off of the next one is taken from it |
| `Verteilen gestartet` | In the run log: the first line of a run of `verteilen`. It is no cut-off, because that command looks only at open threads |
| `Nachrücken` | In the run log: the command of a pass on a notice (`verteilen.md`, "Moving up"). It is no cut-off |
| `Entschieden:` | In the run log: a routine decision of the captain, with its reason |
| `zurückgestellt` | In `Antwort` of an open question: the owner has postponed it |
| `Merkzettel` | In the output: this ledger |
| `keine`, `keiner` | Empty section, empty field |

Dates and times are written as `YYYY-MM-DD HH:MM` in local time. **Every "now" comes
from the clock:** run `date '+%Y-%m-%d %H:%M'` right before writing the entry, for each
line again, and copy it. One exception: the start of a run is taken once and stands the
same in `Aktueller Lauf` and in the first line of the run in the log. Never estimate one, never count on from the last line: the
cut-off and the night list compare these times. If a step was not entered at once,
write the time of the entry and "nachgetragen". Times from T3 Code and the forge end in
`Z` and are UTC: convert them. Copy thread links exactly as T3 Code returns them.

## Archive

The ledger is read at every start and after every handover, so it holds only what is still
needed. At the start of `verteilen` and `einfangen`, and with it of `feierabend`:

```sh
python3 <script> ~/captain-home/ledgers/<project>.md --apply
```

`<script>` is the path of the archive script exactly as `SKILL.md` writes it, with its
quotes. Then add `ledgers`, commit and push. It moves answered questions, closed threads,
closed plans and lines of the run log that are older than today and than the start of the
previous run. It keeps what an open thread or plan still refers to, and stops by itself if
a line would get lost. Never cut the ledger by hand.

- **Something is missing in the ledger?** `grep` for its number in `ledgers/archiv/`.
  Archived answers count like the others.
- **Any exit code but 0:** nothing was changed. Go on without it and name it as a problem
  with the skill.
- **"still large":** read the ledger in sections. Of the run log read the last 40 lines and
  `grep` it for `Lauf gestartet`, `Dauerfreigabe` and `Nachtliste geschrieben`, because
  rules depend on those lines however old they are.
- **A note that has to last** belongs under `Feste Entscheidungen`. Written below a finished
  question, thread or log line it goes into the archive with it.

## Sections, in this order

### Header

```markdown
# Captain: <project>

- Hauptzweig: `main`
- Captain-Thread: <link>, seit <YYYY-MM-DD>
- Aktueller Lauf: <YYYY-MM-DD HH:MM, command> | keiner
- Nächste Frage: F-1
- Nutzungsgrenzen: <account label>, gesehen <ISO timestamp with offset>, bis <ISO timestamp with offset> | bis unbekannt | keine

| Rechner | Projekt-ID in T3 | Pfad zum Repo |
|---|---|---|
| <label from the roster> | `<project id>` | `<path>` |
```

One row per T3 project on each machine. One repository can be several T3 projects
on the same machine; then the machine has several rows, each with its own project
id and path. Set `Aktueller Lauf` at the start of a run and back to `keiner` at
the end. While it is set, another captain may be at work (`einfangen.md`, step 1).
The date behind `Captain-Thread` is the day on which that thread took the role. An older
ledger may lack it; then it counts as an earlier day. It says
when the role has to move on (`approvals.md`, "Handing over the captain role").

`Nutzungsgrenzen` holds one entry per account, separated by a semicolon. An entry goes when
its end has passed, when a thread has worked on that account after it, or when the owner
says so. With `bis unbekannt` it holds for the day on which it was seen. When the usage
reader sees an exhausted account-wide window, keep its check time and use its reset,
if known. Store new check and reset times with their offset. Read existing entries
without an offset as local times. If several windows are exhausted, the reader selects
the latest effective end. Preserve any active entry with a later end, regardless of its source. For comparing
ends, `bis unbekannt` lasts to the end of the local day of that observation.
A positive or unknown cache reading does not clear an entry. When the owner or evidence
of successful work clears a limit, add `Nutzungslimit aufgehoben: <account label> ·
<evidence timestamp>` to the action in `Laufprotokoll`. Use the evidence timestamp
with seconds and an offset, independently of the minute in the log line's heading.
For a limited cache reading, look up the latest marker for that account in the active
and archived run log covering the check time through now. A reading checked at or before
that evidence timestamp cannot set the limit again. The start rules are in `verteilen.md`, "Usage limit". An older ledger may lack the
line; add it when needed.

### Braucht dich

One block per question. The heading carries number, type and status, so
`grep '^### F-.*offen'` lists what is open.

```markdown
### F-<n> · Entscheidung · offen

- Frage: <one sentence>
- Optionen: A) <…> / B) <…>, up to D
- Empfehlung: <letter>, weil <reason>
- Quell-Thread: <link> | Captain
- Hält auf: <threads, pull requests, packages that cannot go on without the answer> | nichts
- Gestellt: <YYYY-MM-DD HH:MM>
- Antwort: <exact words> | offen | offen, zurückgestellt: „<exact words>“
- Beantwortet: <YYYY-MM-DD HH:MM> | offen
```

- Take the number from `Nächste Frage` and raise that field in the same commit.
  A number is never reused, not even after `zurückgezogen`.
- When a question may be added and how it is shown: `questions.md`.
- What `Hält auf` does not name goes on while the question is open.
- Copy the answer word for word, then change the status in the heading.
- Answered and withdrawn blocks stay until the script archives them.
- An answered `Freigabe` covers only the run it was given for. A later run that
  needs a new yes asks a new question with a new number. The one exception is the yes to
  a plan, which holds for the day of the plan (`approvals.md`, "The yes to a plan").

### Freigaben dieses Laufs

```markdown
### Tag · <YYYY-MM-DD HH:MM>

- Wortlaut: „<exact words>“
- Umfang: <target and limit, each pull request by number, each approved migration or irreversible step and its way back>
- Gehört zu: F-<n> | direkt gesagt
- Endet: mit dem Lauf vom <YYYY-MM-DD HH:MM>

### NACHT · <YYYY-MM-DD HH:MM>

- Wortlaut: „<exact words>“
- Umfang: <target and limit, each pull request by number, each approved migration or irreversible step and its way back>
- Gehört zu: F-<n> | direkt gesagt
- Endet: mit dem Nachtlauf vom <YYYY-MM-DD> auf den <YYYY-MM-DD>
```

- Only an unambiguous yes from the owner counts. A question, a condition or
  another option is not an approval. Neither is a yes reported by a thread.
- If an action is not clearly inside `Umfang`, it is not approved. For go-live,
  check each pull request, migration and irreversible step separately
  (`approvals.md`, "A go-live yes covers a list").
- A `Tag` approval ends with its run and never covers the night. In `feierabend`
  it ends earlier, with the night list (`feierabend.md`, step 3).
- At the start of a run, remove approvals that have ended and note it in the run
  log. Git history keeps the wording.
- The yes to a plan does not stand here but in the plan itself, because it outlives the
  run (see "Plan").

### Plan

One plan per project and day. It is stored before it is shown, so a plan survives a
lost chat, and it stays the place where each started package is found again.

```markdown
### PLAN-<YYYY-MM-DD> · offen

- Erstellt: <YYYY-MM-DD HH:MM>
- Auswahl: <what the owner named: numbers, label, milestone> | alle offenen
- Gelesen: #<n>, #<n>, #<n>
- Von anderen verfasst: #<n> (<login>) | keine | nicht geprüft
- Threads gleichzeitig: <number>
- Stärken: bestätigt | vorgeschlagen | fehlen, alles `normal`

#### P-1 · gestartet · <title>

- Issues: #<n>, #<n>
- Ziel: <one or two sentences in the captain's words: what will be different, how it is checked> | offen, F-<n>
- Punkte von anderen: <point>, <login>, Issue #<n> | Kommentar zu #<n>, offen | dabei laut F-<n> | weggelassen laut F-<n>
- Gebündelt, weil: <the file both name, or which issue names the other> | entfällt
- Überschneidung vermutet: P-<n>, <what both may touch>, offen | P-<n>, getrennt laut F-<n> | keine
- Stärke: klein | normal | schwer, weil <half a sentence>
- Rechner: <label from the roster> | <label>, nur dort, weil <reason>
- Konto: <account label>
- Position: <number>
- Baut auf: P-<n> | nichts
- Grund: <why it was dropped or never started>
- Thread: `<thread id>` · <link>
- Gestartet: <YYYY-MM-DD HH:MM>
- Anfrage: `<request id>`
- Startwahl: <account label> · `<environment id>` · `<project id>` · `<modelSelection as JSON>`
- Anfrage nach Planschluss: offen
- Branch: `<branch>`
- Modell: <model, effort> | <model, effort>, Ausweichmodell, weil <reason>
- Angenommen: offen | ja | nein, F-<n>
- Fehlstart: <YYYY-MM-DD HH:MM> · `<request id>` · `<branch>` · `<thread id>` | kein Thread · <reason>
- Weiterer Versuch: F-<n> | direkt gesagt · offen | verbraucht

#### Nicht eingeplant

- #<n> · vergeben · <link to the thread or pull request>
- #<n> · möglicherweise erledigt · <link to the merged pull request>
- #<n> · unklar · <what is missing> · F-<n>

#### Ja des Besitzers

- <YYYY-MM-DD HH:MM> · deckt P-<n>, P-<n> · F-<n> | direkt gesagt · „<exact words>“
```

**States of a package.** They stand in the heading right after the number, so
`grep '^#### P-[0-9]* · wartet'` lists the queue.

| State | Meaning | Next |
|---|---|---|
| `vorgeschlagen` | in the plan, no yes yet | `wartet`, `gestrichen`, `nicht gestartet` |
| `wartet` | the owner's yes covers it; no room yet, or its predecessor is not merged | `gestartet`, `gestrichen`, `nicht gestartet` |
| `gestartet` | a thread exists | stays, also when the thread is done: how it is doing stands under `Threads`. Back to `wartet` only if its start failed and no attempt is left |
| `gestrichen` | the owner took it out, or it went into another package | final |
| `nicht gestartet` | the owner did not choose it, its issue was closed or taken by somebody else in the meantime, or the plan was closed before its turn | final. Its issues need a new package and a new yes |

**Which lines a package has.** `Issues` to `Baut auf` always, with two exceptions: `Punkte
von anderen` only if there are any, separated by a semicolon, and `Konto` only in a project
that is team work. `Grund` only with `gestrichen` and `nicht gestartet`. `Thread` to `Angenommen` only with `gestartet`;
`Anfrage`, `Startwahl` and `Branch` already go in right before the start, for private
projects too (`verteilen.md`, "Call"). `Startwahl` stores the actual account label and
T3 launch selection for that request. It contains no credentials.
`Anfrage nach Planschluss` only for an unresolved launch when its plan closes. Remove it
once the original thread is entered or the request is confirmed to have ended
without a thread (`verteilen.md`, "Requests from closed or expired plans").
`Fehlstart` only after a start that failed, one line for each. `Weiterer Versuch` only
after an answer that allows one (`verteilen.md`, "Attempts"). Leave out the others.

- **Every issue under `Gelesen` stands in a package or under `Nicht eingeplant`,** never
  in both and never nowhere. Two packages share an issue only if it was split, and
  the title then says which part, if one of them went into the other, or if the thread of
  the first one was closed without a merge.
- `Threads gleichzeitig` is copied from the project file, so that the plan can be read
  later. For counting, the project file holds.
- `Ziel` is what the yes covers. What may go into it is in `verteilen.md`, step 3, "Goal".
  Every thread of the package gets it word for word (`steering.md`, "Brief for a package"),
  so it does not change after the yes.
- A number `P-<n>` is given once per plan and never reused. A package that is changed
  keeps its number. After a merge the other one is `gestrichen` with `Grund: in P-<n>
  aufgenommen`; after a split the new part gets the next free number. `Position` is
  the order of starting and may change.
- **The yes, word for word, with the packages it covers.** One line for each yes. Only
  `P-<n>` listed there may go to `wartet` or `gestartet`. A package that is added, or
  whose issues or `Ziel` change after the yes, needs a new one. If the dialog gave the
  answer, the words are the chosen label (`questions.md`, "Reading the answer") and
  `F-<n>` holds the question. The yes covers starting these packages and the work inside
  them, no merge and no go-live.
- **Started means entered at once:** thread id, machine and request id, before the next
  package starts. The thread list does not say who started a thread. The thread also gets
  its block under `Threads`, with the line `Paket`.
- The request id has a fixed form: `<project>-PLAN-<YYYY-MM-DD>-P-<n>-<attempt>`. So a
  start that was cut off before its entry can still be looked up by it.
- After a failed start, `Thread` to `Modell` describe the fallback start, and
  `Fehlstart` keeps what the first one left behind. When no attempt is left, only the
  `Fehlstart` lines stay, the lines `Thread` to `Angenommen` go, and the package is
  `wartet` again.
- `Angenommen` is filled from the thread's own answer, never from the notice that it has
  ended.
- **A second call on the same day** goes on in the same plan: new packages get the next
  numbers, new issues are added to `Gelesen`. Which issues are not planned again:
  `verteilen.md`, step 2, group 1. Packages that are still `vorgeschlagen` are planned anew under
  their number. If `feierabend` has closed the plan already, its heading becomes `offen`
  again; what is `nicht gestartet` in it stays so.
- **The plan counts on the day in its heading,** by the clock. It never goes on to the
  next day by itself. On its day waiting packages move up when a place is free
  (`verteilen.md`, "Moving up").
- An older ledger may lack this section. Then there is no plan; add the section here
  when the first one is stored.

#### Closing a plan

1. Heading `geschlossen`. Everything `vorgeschlagen` or `wartet` becomes `nicht
   gestartet`, with `Grund: Tag vorbei` or `Grund: Feierabend`. A `wartet` package
   with an unresolved `Anfrage` keeps that state and gets
   `Anfrage nach Planschluss: offen`. Its issues stay reserved until resolved. Never
   resend that request after closure, even if the plan is reopened that day.
2. Open questions about what was not started become `zurückgezogen`: the start question,
   overlaps, unclear issues, points by somebody else, and a package that failed to start. They are neither shown
   again nor postponed. A question of a thread that was started, such as a refusal,
   stays open like any other.
3. Save, and say it in one line of the next output, with the issue numbers: "Plan vom
   <date> geschlossen, nicht gestartet: #14, #15." Include issues whose request still
   needs to be resolved. If every package was started, no line.

Threads that were started from it go on; closing the plan says nothing about them.

| Who | Closes | When |
|---|---|---|
| `verteilen`, `einfangen` | plans of earlier days | in step 1, before anything is planned or started |
| `feierabend` | the plan of today, and what is left of earlier ones | step 3, with the night list |
| `status`, dry runs | nothing | they name an expired plan in the output |

A closed plan of an earlier day goes into the archive with the next run, once none of its
threads is open under `Threads` and it has no `Anfrage nach Planschluss: offen`
("Archive"). Until then, the inventory needs its failed and unresolved requests.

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
- Paket: PLAN-<YYYY-MM-DD>, P-<n>
```

- The block of a failed start gets "(Fehlstart <attempt>)" behind the title in its heading,
  so that it is not taken for the thread that works on the same issue.
- `Letzte Aktion` is how the next run knows what a thread was already told. Use
  the same words each time: `gestartet`, `angestoßen`, `Beleg angefragt`, `Pause erfragt`,
  `Frage übernommen (F-<n>)`, `Antwort weitergegeben (F-<n>)`, `PR-Schritt beauftragt:
  <row of "Open pull requests"> @ <short head sha>`, `Merge
  beauftragt @ <short head sha>`, `Platz mitgeteilt: nach #<n>`, `Rollout beauftragt`, `Auftrag zurückgenommen`, `Nachtlauf
  mitgeteilt`, `Konto nicht zugelassen, gemeldet`, `ersetzt durch <link>`, `geschlossen`, `abgelehnt: <reason>`.
- `Fertig` needs a link in `Beleg`. A thread that only says it is done is
  `Nicht belegt`.
- `Besitzer` and `Auslöser` are required for `geparkt` and left out otherwise.
  Parking without both is not a valid end.
- `Paket` stands only with threads that were started from a plan, their replacements
  included.
- `geschlossen` without a pull request or commit is possible only on the owner's
  word. Then `Beleg` is `Entscheidung F-<n>`. One exception: a start that failed before
  any work, `Beleg: Fehlstart, P-<n>` (`verteilen.md`, step 5).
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
- Merge erlaubt: nein | ja, Dauerfreigabe seit <YYYY-MM-DD>
- Live erlaubt: nein | ja, NACHT-Freigabe vom <YYYY-MM-DD HH:MM>
- Ergebnis: offen | erreicht | nicht erreicht, <reason>
```

- `Erfolg heißt` is something that can be looked up without asking the thread.
- `Merge erlaubt` is `ja` only with a standing approval (`approvals.md`). An entry
  without this field counts as `nein`.
- With `Merge erlaubt: ja`, `Erfolg heißt` reads `PR #<n> gemergt, nach #<a>, #<b>` with
  every night merge before it in the chain, or `PR #<n> gemergt, als erster`
  (`feierabend.md`, step 3). A pull request that stayed open because one before it was
  not merged gets `Ergebnis: nicht erreicht, wartet auf #<n>`.
- With `Nachts an` = `meist` in the roster, `Rechner` ends with "(nur meist an)".
- When the list is complete, the run log gets the line `Nachtliste geschrieben,
  <n> Einträge`. Its time is the time of all entries of that night.

`status` compares the list with reality the next morning and only reports. The
next writing run (`einfangen` or `feierabend`) fills in `Ergebnis` and removes
entries whose result an earlier run had already filled in.

### CI-Läufe

Runs the forge started by itself and that were not green (`inventory.md`, "Scheduled CI
runs"). An older ledger may lack the section; add it when needed.

`- <workflow> · [<run id>](<url>) · <conclusion> · <YYYY-MM-DD HH:MM> · Besitzer: <thread link> | F-<n> · offen | ausgewertet: <cause>, <link to the issue, pull request or comment that names this run>`

One line per run. A line that is `ausgewertet` is removed once its run is older than
`geprüft bis`; before that the next inventory would enter it again. In
front stands one line per workflow, which stays: `- <workflow> · geprüft bis <updatedAt of the
latest run seen>`.

### Feste Entscheidungen

`- <YYYY-MM-DD>: <decision> (F-<n>)`

No thread may reverse one silently. Only a new answer from the owner lifts it.

### Laufprotokoll

`- <YYYY-MM-DD HH:MM> · <command> · <machine label> · <what was done>`

One line per captain step, newest last, **at most 200 characters.** It says what the captain
did and where the evidence is: a number, a link, a commit. Test counts, causes and check
results stand in the pull request or the thread; whoever needs them reads them there. Only
the owner's words are never shortened. A standing approval is entered as
`Dauerfreigabe gesetzt: „<the owner's words>“`, with the rollout as `Dauerfreigabe gesetzt, mit
Ausrollen: „<words>“`, and ended as `Dauerfreigabe zurückgenommen:
„<words>“ | <condition that no longer holds>`, with the command of the run it came in. `<command>` includes the number of the
step in the file of that command, so that another captain can go on there:
`einfangen 3`, `feierabend 4`. While `feierabend` runs `einfangen`, it is
`feierabend 1.3`.

## What never goes in

No passwords, tokens, keys or contents of `.env` files, not even inside a
verbatim answer. Write `[Geheimnis entfernt]` in their place. Facts about how
the project works belong in its `.compass/CAPTAIN.md`, not in the ledger.
