# Roster format

The roster lists the owner's machines and which model takes which role. The
skill itself names no machine and no model, so the owner can change both without
a new skill version. The file is `roster.md` in the captain home; `ledger.md`
next to this file explains how to find and update the home.

The owner maintains the roster by hand. The captain reads it before each run
and never changes it on its own. If reality differs from an entry, report the
difference and continue with what was observed.

Without a usable roster (missing file, or only the placeholder text), `status`
covers the current machine and the ones linked to it, under the labels T3 Code
gives them, and says in its header that machines without a link are therefore
unknown. Writing commands stop and ask for the roster.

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
| `Konten` | Accounts signed in there | Labels only, never credentials |
| `T3-Links` | Machines whose threads are visible from there | Labels from the first column, or `keine` |

How the captain uses it:

- Every machine in the table appears in the output header, either as checked or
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

## Model roles

```markdown
## Modelle je Rolle

| Rolle | Modell | Ausweichmodell |
|---|---|---|
| Steuern | Modell des Captain-Threads | keins |
| Ausgelagerte Arbeit | <strong model>, <effort> | <model> |
| Review | <second model> | <fallback model> |
| Threads lesen | <small model> | <model> |
```

| Role | Used for |
|---|---|
| `Steuern` | The captain thread itself. It keeps the model it was started with. |
| `Ausgelagerte Arbeit` | Threads the captain starts to replace a dead one |
| `Review` | An independent second look. A fallback is required. |
| `Threads lesen` | Inventory: read a thread, return only its bin and evidence |

- Check that a model is available before handing work to it.
- If it is not, use the fallback and tell the owner about the switch. Without a
  fallback, ask.
- A child thread that failed to start is `Hängt` at once.

## What never goes in

No passwords, tokens or keys. Host names, addresses and access routes only if
the owner puts them there.
