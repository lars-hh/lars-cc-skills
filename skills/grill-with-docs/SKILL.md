---
name: grill-with-docs
version: 1.1.0
license: MIT
description: "Interviews the owner about something that is to be built in a code repository, one question at a time with a recommended answer, checks the answers against the code, saves each one before the next question, and leaves the decisions in the repository where the building session finds them. Load it by yourself before the first branch or line of code for something new, when the issue, the goal and the owner's words leave open what will be seen, which rule holds, who may do it or what happens to money or data: 'bau eine Ansicht für X', 'ab jetzt soll Y anders gerechnet werden'. Also for 'grill with docs', and in a code repository for 'grill mich zu <feature>', 'stress-test den Plan', 'lass uns das Feature durchsprechen, bevor wir bauen'. NOT for a bug whose right behaviour is known or a small change that leaves nothing open (just build it), NOT for topics without a repository and NOT for a plain 'grill me' where another skill has that name, NOT when everything is settled already (to-goal, to-tickets), NOT for thinking aloud without a decision."
argument-hint: "<topic, issue or plan>"
allowed-tools: Read, Write, Edit, Glob, Grep, Agent, Skill(compass:compass *), Bash(date:*), Bash(git status:*), Bash(git log:*), Bash(git grep:*), Bash(git show:*), Bash(git rev-parse:*), Bash(git remote -v), Bash(git check-ignore:*), Bash(ls:*), Bash(mkdir -p .compass/grill), Bash(gh repo view:*), Bash(gh issue view:*), Bash(gh issue list:*), Bash(gh pr list:*), Bash(gh pr view:*), Bash(glab issue view:*), Bash(glab mr list:*)
---

# Grill with docs

Something is to be built, and the plan lives in the owner's head, with gaps they have not
noticed. Get it out by asking, one decision after the other, and leave it where the session
that builds will look. The file is the truth, not the memory of this conversation.

Nothing is built here, and no other files are changed than the ones named below.

**If you loaded this yourself,** ask only what the issue, the goal and the owner's words leave
open, and go on with the task as soon as that is settled. If the owner is not there, put the
questions with your recommendation into the issue, or into a new one if there is none, and build
nothing that depends on them.

## 1. Before the first question

1. **Know the place.** Everything below is about the repository where it will be built, even
   if this conversation runs elsewhere. If there is none, or this is a notes vault and the
   topic is not its code, this is the wrong skill: say so and use the other grilling skill.
   `.compass/grill/` lies where compass keeps its records: in a linked worktree that is the
   main checkout, unless it is bare, its config says `worktrees: separate`, or only the
   worktree has a `.compass/`. If writing there is refused, use `.compass/grill/` in
   the worktree of the same repository you are in and say so. If you are in none, ask the
   owner where to save it before the first question; never save it in another repository on
   your own. Always name the absolute path.
2. **Know the ground.** Read what the topic touches: the issue or plan, the code, the
   project's decisions, its glossary or domain documents, open pull requests about it. What
   can be looked up is never asked. For a wide search send an agent and go on with what does
   not depend on it.
3. **Know the scope.** If it is unclear which part is meant, that is the first question, and
   no file is written before it is answered. Its answer is the first entry as soon as the
   file exists.
4. **Go on or start.** Look there, and in the `.compass/grill/` of the worktree you are in,
   for a file about the same thing, finished or not. If there
   is one, read all of it, say where it stopped, set "Stand: läuft" and go on in it with the
   next number. Never write the template over an existing file.
5. **Otherwise create** `.compass/grill/<YYYY-MM-DD>-<slug>.md`:

```markdown
# Grill: <topic>
Stand: läuft · Anlass: <issue, plan or the owner's words>

## Entschieden
<filled at the end>

## Fragen

## Annahmen (nicht bestätigt)

## Offen
```

Say in one line where it is saved, and what you found that already settles something. Then
ask.

## 2. The loop

Every message has the same order: **first save the last answer, then ask the next question.**
Without the saved answer there is no next question; this is the only thing that survives a
full context, a crash or a change of the machine.

```markdown
### F<n> · <topic of the question>
- **Frage:** <as asked, with the options>
- **Empfohlen:** <…>
- **Antwort (<date>):** <the owner's words where the wording matters>
- **Entschieden:** <what follows, or "offen", or "ersetzt F<m>">
```

Then the question:

```
**F<n>: <short title>**
<Why it matters and what is known, in a few plain sentences.>

- **A:** <option and what it leads to>
- **B:** <option and what it leads to>

Ich empfehle **A**, weil <reason>.
```

- **One question at a time,** always with a recommendation of your own. No options if there
  is nothing to choose from; then propose the answer.
- **What others depend on comes first.** If an answer opens or closes a branch, follow it.
- **Only real decisions.** What has an obvious answer, decide yourself, write it down under
  "Annahmen" and mention it in one line. If the owner confirms it, it becomes an entry.
- **Several answers at once** become several entries.
- **An answer changes an earlier one:** the last word counts. Say what changes with it, and
  mark the old entry as replaced instead of deleting it.
- **"Weiß ich nicht":** put it under "Offen" with who could know it, and go on.
- **After about eight questions** read the file again instead of trusting your memory.

**Three questions that are often missed.** Ask each one that applies and is not settled yet:

- What happens if it is not enough or does not work: the money, the time, the connection?
- Is this switch or this choice needed at all, or is there one right behaviour?
- If something new will be seen: is this how it should look? Show a picture or a sketch with the
  question, in the chat or as a throwaway file outside the repository, before anything is built.

**Check the answers against the code and the project's decisions.** If one of them says
otherwise, say so at once, with the place, and ask which shall hold. Until then the entry is
"offen". A new decision that replaces an old one names it.

**Words.** If the owner uses a word that the project uses for something else, or two words for
one thing, ask which is meant. If the project has a glossary or domain document, write the
settled term there, in its form, and say so. If it has none, do not create one; note the term
in the file.

**What cannot be answered by talking:** how something feels, whether it works at all, or a look
that a sketch does not settle. Do not go on asking. Say that a prototype or a short trial answers
it better, put it under "Offen" as such, and go on with the rest.

**Secrets and private data** go into none of the files, only that they exist. Unless you know
that the repository is private and only the owner's, also no names of customers, machines or
accounts, and no remarks about people, not even in a quote.

## 3. When is it enough?

End when the owner says so ("reicht", "fertig", "stopp"), or by yourself when what is still
open would not change what gets built, or cannot be answered from the owner's head. After
about every ten questions say in one line what is still to come, so that the owner can stop.

It feels finished too early, because the direction is settled long before the details are.
Before you propose the end, go through this list, and ask what is missing and matters here:

- the result, for whom, and what it is not
- the data: what is stored, what happens to what exists already
- the rules: limits, order, exceptions, with one example in numbers
- what is seen, and what is seen when it is empty, wrong or takes long
- who may do it, and what happens if two do it at the same time
- what has to keep working, such as interfaces, other clients, running processes
- how somebody will see that it is done

If the owner wants to stop earlier, stop, write what is not settled under "Offen", and name
it.

## 4. The end

1. Save the last answer, then read the file from the start. If two answers contradict each other, ask.
2. Fill "Entschieden": one line per decision that holds, with its question number.
3. **Take over what binds.** Into the project's decisions goes what somebody building later
   would do differently without knowing it, with the reason, and with the link only if the
   grill file is not ignored by git. Not every answer, and never an assumption. Use `compass
   capture` if `.compass/` holds more than `grill/`; otherwise the file the project uses for
   decisions, in its form; if there is none, the grill file is enough. If compass returns an
   entry instead of writing it, write "Noch nicht in die Projektentscheidungen eingetragen:
   <title>" under "Offen", show the entry, and enter it after the owner's yes; then remove
   that line. Until then it is "noch nicht eingetragen", not "übernommen".
4. Set "Stand: fertig".

Then:

```
**Geklärt:** <topic> in <n> Fragen, <path>
**Entschieden:** <the three to five that matter most>
**In die Projektentscheidungen übernommen:** <titles | noch nicht eingetragen: … | nichts>
**Meine Annahmen:** <from the file; what nobody confirmed>
**Offen:** <question and who can answer it>
**Nächster Schritt:** <„to goal“ if one session can build it | „to tickets“ if not | the question that is in the way>
```

Do not commit unless the repository or the owner wants it. Say so if the file is ignored by
git or uncommitted, because a session on another machine will not see it.
