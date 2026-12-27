# Roster format

The roster lists the owner's machines, which model takes which role, which model
stands behind each strength, and how the owner wants to read what the captain writes.
The skill itself names no machine, no model and no person, so the owner can change
all of them without a new skill version.
The file is `roster.md` in the captain home; `ledger.md` next to this file explains
how to find and update the home.

The owner maintains the roster by hand. The captain reads it before each run
and never changes it on its own; the one exception is the section `Darstellung`
("Presentation" below). If reality differs from an entry, report the difference and
continue with what was observed.

Without a usable roster (missing file, or only the placeholder text), `status`
covers the current machine and the ones linked to it, under the labels T3 Code
gives them, and says that machines without a link are therefore unknown. Writing commands stop and ask for the roster.

## Machines

```markdown
## Rechner

| Rechner | T3-Kennung | Nachts an | Erreicht | Konten | T3-Links |
|---|---|---|---|---|---|
| <label-a> | `<environment id>` | meist | Live-Prüfung, private Forge, Team-Forge | <account label> | <label-b> |
| <label-b> | `<environment id>` | ja | private Forge | <account label> | <label-a> |
| <label-c> | ungeprüft | nein | private Forge | <account label> | keine |
```

| Column | Meaning | Allowed values |
|---|---|---|
| `Rechner` | Label used in ledgers and output | Short and unique |
| `T3-Kennung` | The `environmentId` under which T3 Code knows the machine. The match goes by this, not by the name | The id, or `ungeprüft` |
| `Nachts an` | Usually on at night | `ja`, `meist`, `nein` |
| `Erreicht` | What can be checked from there | Any of `Live-Prüfung`, `private Forge`, `Team-Forge`, or `nichts` |
| `Konten` | Accounts signed in there | Labels from the section `Konten` ("Accounts" below), never credentials |
| `T3-Links` | Machines whose threads are visible from there | Labels from the first column, or `keine` |

How the captain uses it:

- Every machine in the table appears in the line `Geprüft` of the output, either as checked or
  as not checked with the reason. A machine without a link from the start
  machine is not checked. Never leave one out silently.
- Match a machine by `T3-Kennung`: `t3_environment_links` returns the id of this
  machine and of every linked one. The label in T3 is free text and can differ
  from the roster. For `ungeprüft` see `inventory.md`, step 2; report the id that
  was found, so that the owner can enter it.
- A night run goes only to a machine with `ja` or `meist`. With `meist`, name
  the remaining risk in the night list.
- "Done" that depends on a live check can only be proven from a machine that
  has `Live-Prüfung`. From elsewhere the thread stays unproven.
- The table describes the usual state. Check that a machine answers before
  relying on it.

## Accounts

```markdown
## Konten

| Konto | Team-Arbeit | Instanz je Rechner |
|---|---|---|
| <account label> | ja | <label-a>: `<instance id>`, <label-b>: `<instance id>` |
| <account label> | nein | <label-a>: `<instance id>`, <label-b>: ungeprüft |
```

`Team-Arbeit` says whether work that belongs to a team may run on this account. `ja` allows
it. **Everything else means no:** `nein`, `ungeprüft`, a missing row, a missing section.

`Instanz je Rechner` holds the id under which T3 Code runs this account on that machine:
`providerInstanceId` in `orchestrator_capabilities { environmentId }`. The same id can stand
for another account on another machine.

- **Only this entry connects an account with an instance.** Never go by a similar name or by
  the name shown in the list. Without an entry for the machine, or with `ungeprüft`, the
  account cannot be used there.
- If that is why a start is not possible, say which ids the machine offers and with which
  names, and ask the owner to enter the right one here. The captain does not enter it.

**Which accounts are allowed for a project.** Every start follows this rule: packages and
their fallback starts, replacements, reviews, night runs, delegated tasks, the thread for the
handover and a new captain thread.

1. The project file says under `Team-Arbeit` whether the project is team work. If it is,
   only accounts with `ja` here are allowed. If it is not, all of them are.
2. `Konten und Rechner` in the project file and the owner's notes in the roster can take
   accounts or machines away, or tie them to a condition such as "only after asking". They
   never add one. A condition that calls for asking is a question of its own before the
   start.
3. A machine is allowed if one of the accounts that are left is signed in there and has its
   instance entered.

If nothing is left, nothing starts; say why. Never take the next best account.

### A thread on another account

In a project with `Team-Arbeit: ja`, a thread can run on an account that is not allowed,
because somebody continued it there. Its `providerInstanceId` (`t3_thread_read`, the newest
run counts) shows it; an instance that stands in no row for its machine is not allowed
either. The captain does not keep such a thread going:

- no nudge, no next step, no stop question, no place on the night list
- one line to the owner, with its link and the account: "<thread link> läuft über
  <account label>, das für dieses Projekt nicht zugelassen ist. Ich stoße ihn nicht an."
- `Letzte Aktion` notes `Konto nicht zugelassen, gemeldet`, so that it is not said twice
- at the end of the day it is `geparkt`, with the owner as `Besitzer` and "Entscheidung über
  das Konto" as `Auslöser`. One that is still running is not interrupted
  (`feierabend.md`, step 2)

Reading it, and settling it once it is done, stay as for any other thread.

## Model roles

```markdown
## Modelle je Rolle

| Rolle | Modell | Ausweichmodell |
|---|---|---|
| Steuern | Modell des Captain-Threads | keins |
| Ausgelagerte Arbeit | Stärke `normal` | siehe „Stärken“ |
| Review | <second model> | <fallback model> |
| Threads lesen | <small model> | <model> |
```

| Role | Used for |
|---|---|
| `Steuern` | The captain thread itself. It keeps the model it was started with. A handover starts the next one on the model named here, otherwise on the same (`approvals.md`, "Handing over the captain role") |
| `Ausgelagerte Arbeit` | Threads the captain starts to replace a dead one. The row points to the strength `normal` ("Strengths" below); an older roster may still name a model here, and then that one counts for this role |
| `Review` | An independent second look. A fallback is required. |
| `Threads lesen` | Inventory: read a thread, return only its bin and evidence. For a plan: read issues and sort them. Where the host takes only a family name for it, see `inventory.md`, step 6 |

- Check that a model is available before handing work to it.
- If it is not, use the fallback and tell the owner about the switch. Without a
  fallback, ask.
- A child thread that failed to start is `Hängt` at once.

## Strengths

```markdown
## Stärken

Stand: vorgeschlagen, vom Besitzer noch nicht bestätigt | bestätigt am <YYYY-MM-DD>

| Stärke | Modell | Stufe | Ausweichmodell | Wofür |
|---|---|---|---|---|
| klein | <small model> | <effort> | <model>, Stufe <effort> | <what kind of work, in a few words> |
| normal | <strong model> | <effort> | <model>, Stufe <effort> | <…> |
| schwer | <strongest model> | <effort> | <model>, Stufe <effort> | <…> |
```

A strength says how demanding a package of work is. `Stufe` is the effort at which the
model runs. The three words are fixed.

- **The captain picks a strength, never a model.** It gives a reason of half a sentence
  from the work itself. Which model that is stands only here.
- **One row holds everything a start needs:** model, effort and fallback. Always pass
  the effort along; the default of the host can be lower.
- The row names the model, not the account ("Accounts" above).
- **Is the model there?** Ask for the machine the work will run on, because the offer
  differs between machines. If model or effort is missing there, take the fallback of
  the row once and tell the owner in one line. If that is missing too, ask. Never go on
  to another strength on your own.
- As long as `Stand` says `vorgeschlagen`, the values are used, and every plan says in
  one line that the owner has not confirmed them. Only the owner changes that line.
- **Without this section** every package is `normal`, and the plan says so. `normal` is
  then the model in the row `Ausgelagerte Arbeit`. If no model stands there either, ask;
  never take one from memory.

## Presentation

```markdown
## Darstellung

- Gelesen wird: <where, for example on a phone>
- Fragen: <how they should be asked>
- Länge: <how much text>
- Nicht: <what does not work for the owner>
```

The section stands in the roster and not in a file of its own, because every command
reads the roster at every start anyway: one place, and none that can be forgotten.

- Free points, the field names are a suggestion. What stands here goes before the
  neutral standard in `output.md` and `questions.md`. If the section is missing, the
  standard holds; that is no reason for a question.
- It changes the form, never the substance: evidence, approvals, what a yes will cover,
  machines that were not checked and steps that were left out are still named.
- **The one part the captain may write.** If the owner says during a run how they want
  something shown (`approvals.md`, "Who answered"), follow it at once and add it here in
  their words with the date, in a commit of its own. Nobody should have to say it twice. `status` and dry runs write
  nothing: they follow the wish and say that the next writing run will record it.
- It is private. Nothing of it goes into a project repository, an issue, a handover or
  a message to a thread.

## What never goes in

No passwords, tokens or keys. Host names, addresses and access routes only if
the owner puts them there.
