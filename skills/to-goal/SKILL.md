---
name: to-goal
version: 1.0.0
license: MIT
description: "Turns what has already been discussed into a goal file for /goal, without another interview: goals/<slug>/goal.md with the state to be reached, a proof for each condition, the limits and what is still open. Use it at the end of a conversation, a grilling or an issue discussion that settled what shall be built: 'mach daraus ein Goal', 'to goal', 'schreib das Ziel dafür', 'turn this into a goal'. NOT when the essential decisions are still missing (plannotator-setup-goal or a grilling first), NOT for splitting a large project into many tickets (to-tickets), NOT for the roadmap of a project (compass), and it never starts /goal itself."
argument-hint: "[<slug or issue>]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(git status:*), Bash(git log:*), Bash(git fetch:*), Bash(git grep:*), Bash(git show:*), Bash(git ls-tree:*), Bash(git worktree list:*), Bash(git remote -v), Bash(ls:*), Bash(gh issue view:*), Bash(gh issue list:*), Bash(gh pr list:*), Bash(gh pr view:*), Bash(glab issue view:*), Bash(glab mr list:*)
---

# To goal

A long conversation has settled what shall be built. Another session, which never saw
it, is going to build it, and `/goal` checks after each step whether it is done, seeing
nothing but the transcript of that session. So the file has to carry what was decided and
make "done" something that can be shown.

Write down what was settled. Do not interview, and do not fill gaps with good ideas: an
invented condition gets built like a decided one, and nobody notices.

## 1. Collect

- **The conversation:** what shall be different afterwards, for whom, and why. Where the
  owner changed their mind, the last word counts. What was rejected becomes a limit if
  somebody might build it anyway.
- **Who said it:** decided is what the owner said or clearly accepted. What only an agent
  proposed is not decided, even if nobody objected: it goes to "Offen" as a recommendation.
- **Summaries:** if earlier parts are only a summary, check numbers, names and changed
  decisions against notes, the issue or the transcript. What you cannot confirm goes to
  "Offen" as "only from the summary".
- **What belongs to it:** notes or an issue that the conversation refers to, decisions and
  rules of the project it touches. Link them instead of copying them.
- **The rules of the repository for goals,** such as `goals/README.md`, and one or two
  recent goal files. Their form and language win over the template below.
- **Work that is already going on:** open pull requests, goals and issues about the same
  thing. If there is some, say so before you write.

Check in the code what the conversation took for granted: names, screens, endpoints,
commands, numbers. If something is not as assumed, that is an open point, not a detail to
be corrected silently.

## 2. Is it enough?

You need two things: the result, and how somebody would see that it is there. The proof may
be yours, the result may not. If the result is missing, nothing could show it, or more than
three essential decisions are missing, write no file. Say what is missing, and that
`plannotator-setup-goal` or a grilling is the shorter way.

If nobody named a limit, leave "Grenzen" out and say so in the handover.

**One goal, one result.** It should fit into one session. If the conversation holds several
results that are of use on their own, write only the first one: the one the others need,
or the most useful. Name the others in one line each, and `to-tickets` if there are three
or more.

## 3. Write

`goals/<slug>/goal.md`, short name, no date, in the repository where it will be built, even
if this conversation runs elsewhere. Look for the name on the fetched default branch and in
the other worktrees too. If it is taken by the same thing, propose the change there; if by
something else, choose another name. Unless the repository does it differently:

```markdown
# <Result in a few words> (<#issue>)

<One to three sentences: what is different afterwards, for whom, and why. Links to the
decision, the rules, the draft.>

## Abnahme

| Bedingung | Beleg |
|---|---|
| <what is true at the end> | <test, command, picture or reading that shows it> |

Fertig, wenn die Schlussantwort jede Bedingung im Wortlaut mit ihrem gezeigten Beleg nennt
(Befehl und Ausgabe, Bild), auch wenn der Beleg zusätzlich in einer Datei steht. Ändert der
Auftraggeber eine Bedingung oder stellt sie zurück, gilt sein letztes Wort: Die Antwort
zitiert es, die übrigen Bedingungen gelten weiter. Ebenso gültig ist der Abschluss mit
Blocker: Alle Bedingungen, die nicht daran hängen, sind belegt, und derselbe Blocker steht
nach drei verschiedenen Anläufen, oder nur der Auftraggeber kann ihn lösen (Zugang,
Freigabe, Entscheidung). Die Antwort nennt dann Ursache, Versuche und nächsten Schritt und
zitiert diesen Absatz.

## Grenzen

<What is not part of this goal and what it leaves as it is. "Not part of this goal", not
"must not happen": a later order of the owner goes first.>

## Offen

<Only if there is something: the question, the options, the recommendation, and what the
session does without an answer. Without an answer it leaves an unapproved proposal out.>
```

Keep the paragraph under the table also where the form of the repository wins. If the
repository has its own rule for the end, keep that rule and add what it lacks from this
paragraph. The owner types only the path after `/goal`, and what checks the goal sees the
conditions only if they appear in the transcript.

**Good conditions**

- **A state, not an activity and not a ban.** "The export contains cancelled bookings with
  the mark `storniert`", not "extend the export". Bans belong to the limits; as a condition
  they are true from the start or never finished.
- **Exact enough to fail.** With the numbers and examples of the conversation: "1,200 € by
  December need 100 € in January." If two people could judge it differently, it is not done.
- **Each with a proof that would be red if it were not true,** and that a session can show:
  a test, a command with its output, a picture. "Works", "looks good" and "was checked" are
  no proofs. Use the commands this repository really has.
- **Backed by the owner's words,** a linked decision or a rule of the project, such as its
  checks or that an existing client keeps working. The same holds for the limits: "no user
  interface" is an invention too, if nobody said it.
- **As many as needed,** mostly three to eight. Include the cases that were discussed: empty,
  wrong, simultaneous, without permission.

How to build it does not belong here, unless the owner decided it; then it is a condition
or a limit, with its reason.

**Go-live, merge, money, deletion, messages to people, a test by a person:** never a
condition, because the session cannot do it alone and the goal would never end. Write the
condition so that it can be shown before that step and is open for both: "shown locally, or
live after the merge". Name the step in the limits as "not part of this goal, needs the
owner's yes".

**Somebody else may read it.** In a public repository no names of customers, machines or
accounts, and nowhere any secrets.

## 4. Check it

Read the file as the session that knows nothing else:

- Could it be fulfilled and the owner still not get what they wanted? Then a condition is
  missing.
- Is each condition and each limit backed as described above? Move the others to "Offen".
- Do all links, paths and commands exist, or are they marked as created by this goal?

## 5. Hand over

If a point under "Offen" decides the result, the goal is not ready. Say where the draft lies,
ask exactly these questions in the chat, with your recommendation, and end the turn there,
without the block below. Work the answers in first.

Otherwise answer in the owner's language:

```
**Ziel steht:** <path>
**Fertig ist es, wenn:** <the result in one sentence>
**Nicht dabei:** <the limits that might surprise; other results left out>
**Von mir ergänzt:** <only conditions and limits that nobody said out loud, with the rule behind them>
**Offen:** <each open point in one line, with what the session does without an answer>
**Starten in einer frischen Session:** `/goal goals/<slug>/goal.md`
```

The owner types `/goal` themselves; do not start building. Leave the file uncommitted
unless the repository or the owner wants it otherwise. Always say in which checkout it lies,
and that a session in another worktree or on another machine needs it committed or copied
first. If the project has a
roadmap in `.compass/`, name the line that belongs to the milestone:
`Goal: goals/<slug>/goal.md`.
