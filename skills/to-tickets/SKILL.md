---
name: to-tickets
version: 1.0.0
license: MIT
description: "Splits a settled project into issues: narrow slices that are each complete, can be checked on their own and fit into one /goal, linked by what has to be finished first. Shows the list and creates nothing before the owner has said yes. Use it when a conversation, a plan or a large issue holds more than one session can build: 'mach Tickets draus', 'to tickets', 'zerleg das in Issues', 'split this into issues'. NOT for a single result (to-goal), NOT when the essential decisions are still missing (a grilling first), NOT for sorting existing issues, NOT for the roadmap (compass)."
argument-hint: "[<issue or plan>]"
allowed-tools: Read, Write, Glob, Grep, Bash(git status:*), Bash(git log:*), Bash(git grep:*), Bash(git fetch:*), Bash(git show:*), Bash(git remote -v), Bash(ls:*), Bash(gh issue view:*), Bash(gh issue list:*), Bash(gh label list:*), Bash(gh pr list:*), Bash(gh pr view:*), Bash(glab issue view:*), Bash(glab issue list:*), Bash(glab label list:*)
---

# To tickets

A project is settled but too large for one session. Several sessions will build it, some
of them at the same time, and none of them saw the conversation. Each ticket has to stand
on its own, leave something behind that works, and say what it has to wait for.

## 1. Collect

Read the conversation and what belongs to it: the issue or plan it started from, notes,
decisions, the rules of the repository for issues, its templates and labels.

- Decided is what the owner said or clearly accepted; the last word counts. What only an
  agent proposed is an open question, even if nobody objected.
- Check in the code what the conversation took for granted, and what exists already.
- Search open and closed issues and open pull requests for the same things. An existing
  issue is used and linked, not written a second time.

If the result is unclear, or more than three essential decisions are missing, create no
tickets; say what is missing. If it all fits into one session, say so and use `to-goal`.

## 2. Cut

**Slices, not layers.** Each ticket goes through everything it needs, from the data to what
the user sees, but does only a small piece. "Reserve one tool for one day, visible in the
list" is a slice. "Tables for reservations" is a layer: nobody can use or check it.

- **The first one is the thinnest way through the whole thing.** It shows early whether the
  idea holds.
- **Each fits into one `/goal`,** in one session, with three to eight conditions. If you
  need "and" to name it, it is probably two.
- **Each is finished by itself.** After it is merged everything works, even if the next one
  never comes.
- **Preparation comes first,** as a ticket of its own, if it makes the others clearly easier.
- **One change in very many places,** such as renaming a field, cannot be cut that way. Put
  the new beside the old, move the places over in parts, remove the old at the end.
- **What only a person can do,** such as a decision, access, a go-live or a test by hand, is
  a ticket of its own for the owner, if others wait for it. Otherwise it belongs to the
  handover.

**Waiting only where it is true.** B is blocked by A if B cannot be built or checked without
what A delivers. "Would be nicer afterwards" is no reason, and neither is touching the same
files; note that instead as "not at the same time as". Chains make everything slow: look for
what can go side by side.

**Leave open what cannot be known yet.** If a part depends on what another ticket brings to
light, do not make up tickets for it. Name it under "Später", with what it waits for. If it
becomes more than about ten, cut only up to the next state that is of use, and put the rest
there as one line each.

## 3. Show the list

Nothing is created yet. In the owner's language:

```
**<Project>: <n> Tickets, <m> davon können sofort los**

| | Ticket | Danach geht | Wartet auf |
|---|---|---|---|
| T1 | <short name> | <what somebody can do or see afterwards> | – |
| T2 | … | … | T1 |

**Übergeordnet:** <#n, bekommt einen Kommentar | neu: „<title>“ | keins>
**Später:** <what cannot be cut yet, and what it waits for>
**Nicht dabei:** <what was rejected or left out>
**Offen:** <questions that change the list, with a recommendation>

Soll ich sie so anlegen? Änderungen reichen in Stichworten, zum Beispiel „T3 weg, T4 und T5 zusammen“.
```

- **An open issue that covers a slice** is a row of the table, with its number instead of
  T<n>. It gets links. If something is missing in it, it also gets one comment; then write
  "(bekommt einen Kommentar)" after the name. Its text stays.
- **Tickets of the owner** get "(du)" after the name and do not count among those that can
  start at once. "nicht mit T4" goes into the column "Wartet auf".
- **Always name the repository,** and say if it is public or if others get a message for each
  new issue. If there is no forge, or issues are switched off there, the list is the result:
  say so, and create neither a repository nor files.

End the turn there. A yes to the list is the permission to create, link and comment exactly
what it names. The table already follows the recommendations under "Offen", so a plain yes
accepts them; a question without a recommendation needs its answer first.

An answer that only drops or merges tickets it names counts as a yes to the rest: what is
dropped moves to "Nicht dabei", the other T numbers stay, and you create. Show the list again
and wait for a yes if another ticket waited for a dropped one, or if anything else changes: a
new or split ticket, other content, another order, an answer that differs from the
recommendation. A question back is not a yes.

## 4. Create

Use the template and labels of the repository and fill in what its rules demand; what nobody
has settled is written there as "ungeklärt", not invented. If it has no place for one of the
parts below, add that part. Only labels that exist. Without a template:

```markdown
## Ziel
<what is different afterwards, for whom, and why>

## Abnahme
- [ ] <a state somebody can check, with the numbers and examples that were discussed>

## Grenzen
<what the neighbouring tickets do instead>

## Hintergrund
<decisions with links, the reason, what was rejected>

## Offen
<only if there is something: what is not decided, with the recommendation>
```

- Each text stands on its own; "as discussed" helps nobody. No file paths and no code that
  will have changed by then, unless the owner decided exactly that.
- Limits point to the ticket that does it. Two sessions building the same thing is the usual
  damage. If that ticket does not exist yet, name it by its title. Never guess a number and
  never leave a T number in an issue.
- In a public repository no names of customers, machines or accounts, nowhere any secrets.
  No `@name` that would call somebody.

**A parent issue** holds the project together: result, decisions, what was left out,
"Später". Use the one the work came from; it keeps its text, and all this goes into one
comment. Otherwise create one if there are three tickets or more. It gets no work of its own.

Create the parent first, then the tickets, those that wait for nothing first, so that the
numbers exist. **Create first, link afterwards, as two commands:** the tools create the issue
before they link it, so a failed link in one command leaves an issue behind that a second
attempt would double.

- **GitHub:** `gh issue create --repo <repo> --title … --body-file … --label …`, then
  `gh issue edit <n> --repo <repo> --parent <p> --add-blocked-by <n>,<n>`. If `gh` or the
  server does not know these options, the text "Wartet auf #n" is enough; say so.
- **GitLab:** `glab issue create --yes --repo <repo> --title … --description-file …
  --label …`. Parent and blockers go into the text; links of its own are an extra, added
  afterwards.

Also write into the text, where it applies: "Wartet auf #n", "Nicht gleichzeitig mit #n",
"Nur für den Auftraggeber". Not every tool shows the links, and the last two have none.

Write down each number as soon as it exists. If a create command fails, look for the title in
the plain list of the newest issues before you try again (`gh issue list` or `glab issue list`
without `--search`, whose index lags), and go on from there instead of starting over.

## 5. Check and hand over

Read the created issues back: number of tickets, parent, what blocks what, no circle, the
right numbers in the texts, no T number left. Then:

```
**Angelegt:** <n> Tickets unter <link of the parent>
**Kann sofort los:** <#n name, #n name>
**Danach:** <the rest in order, one line>
**Für dich:** <tickets only the owner can do; open questions>
**Nächster Schritt:** „to goal #<n>“ für das erste
```

Do not start building, and write no goal files ahead: the first ticket will change what
the next ones need.
