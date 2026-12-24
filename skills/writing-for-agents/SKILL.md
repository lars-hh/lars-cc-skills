---
name: writing-for-agents
version: 1.0.0
license: MIT
description: "How to write a text that an agent will follow. Load it before you create, change, shorten or judge a skill, a slash command, CLAUDE.md, AGENTS.md, a rule file, an agent definition or a longer brief for another agent, even if the change looks small or came up in the middle of other work ('nimm das in die CLAUDE.md auf', 'bau das in den Skill ein', 'mach die Regel schärfer', 'why does it ignore this rule'). NOT for texts that people read, NOT for finding out what went wrong in a session (retro)."
argument-hint: "[<file>]"
allowed-tools: Read, Glob, Grep
---

# Writing for agents

A text for an agent is good if it changes what the agent does. Being correct is not
enough. Every line costs attention, in always-loaded files on every turn, and each weak
line makes the strong ones weaker.

If the repository has its own guide for such texts, that guide decides where the two
differ. For a skill or a command also read `references/skills.md`.

A typing error, a new path or a changed number: make the change, search for the old value
in this file and in the files that use it, and you are done.

## 1. Before the first word

- **What went wrong without it?** Name the moment: the run, the message, the wrong
  result. Without one you are writing for an imagined problem, so say that.
- **Is a text the right thing?** What a machine can check belongs into a test, a hook or
  a permission. A text is for judgement.
- **Is it there already?** Search the files the agent loads for the same matter. Sharpen
  the line that failed instead of adding a second one.

Then choose the place by who needs it:

| Needed | Place |
|---|---|
| In almost every session here | `CLAUDE.md` or `AGENTS.md`, one line, in the one that is really loaded: Claude Code by default skips `AGENTS.md` if there is a `CLAUDE.md` that does not import it |
| Only with certain files | a rule bound to these paths, or the instruction file of that folder |
| Only for one kind of task | a skill |
| Only in one branch of a skill or guide | a file next to it, with a pointer |
| It can be looked up in one step | nowhere. Scripts, `--help` and the folder tree do not go stale, a copy does |

Worth writing down is what looking does not show: the reason for a choice, the unwritten
habit, the trap that no setting admits.

## 2. Write it so that it works

- **Put what must not be missing into the form of the answer.** A rule that is only read
  is skipped more easily than a line that has to be filled in. Use this for the one or two
  things that must not be missing. Ask there for the evidence, not for the assurance:
  "page you opened", not "documentation read: yes".
- **Say what to do.** "Write comments of one line" beats "no long comments". Keep a ban
  for what must never happen, and say in the same place what to do instead.
- **Give each step an end that can be seen.** "Every changed file is on the list" instead
  of "look at the changes". A vague end is reached too early.
- **Name the result, not only the mechanism.** An agent that wants to finish reads a rule
  to the letter. "Stop if the key is missing" was met by building the change so that it
  quietly did without the key. "Stop if the first user does not get what was asked for"
  holds.
- **Put an exception where the rule is applied**, and before it. At the end of the section
  it comes too late.
- **Give the reason in half a sentence.** It decides the cases you did not think of.
- **Use one word for one thing**, a common one, everywhere. A coined word needs a
  definition, and the definition needs attention.
- **Think of the run where nobody answers.** If a step asks a question, say what happens
  without an answer.

## 3. Write pointers that get followed

A pointer is every line that sends the agent somewhere else: the description of a skill,
"read X before Y" in an instruction file. Whether the target is read depends first on
the wording of the pointer. If a well-worded one is still skipped, use a hook or write the
content here.

- Say what is there and when to go there: "Before a migration read `docs/db.md`", not
  "More about the database in `docs/db.md`".
- Put the occasion first, in the words that really appear in the task.
- Name each occasion once. Five words for the same case are one case.
- If the target must be read every time, do not point. Write it here.

## 4. Take away

Read the whole file, not only your lines. Outside the passage you were asked to change,
correct only what contradicts your change; propose every other removal, do not make it.
Go sentence by sentence:

- **Would the agent do it anyway?** Then delete the sentence. "Be careful" and "write clean
  code" change nothing.
- **Does it stand twice?** Keep the place where it is needed and point there.
- **Does it still hold?** Check every path, command, name and number.
- **Does it contradict another line**, here or in a file that uses this one? This is the
  most frequent defect after a change. The new rule is right, and an old sentence three
  sections further says the opposite.
- **Does every run need it?** What only one branch needs goes into its own file.

A text that only ever grows gets worse. Look for something to remove with every addition.

## 5. Try it out

Let a fresh agent work on a real or rebuilt task with the text, without hinting at what you
are looking for. Judge by files, calls and output, not by its report. Four things show up
only this way:

- **It works without the text just as well.** Run the task without it too. If that comes
  out as well in several runs, the text is superfluous for this case.
- **Only the strong model follows.** Try the weakest one that will use the text.
- **It works for the case that made you write it, and spoils another.** Try the opposite
  case too: the run that must not stop, the task that must not trigger.
- **The rule is met and the purpose missed.** Look at what the user would have got.

Give each run a folder of its own, away from real data. One run shows that something can
go wrong, not that it goes right; say how many there were.

If a run is out of proportion, for one line in an instruction file for example, walk
through two concrete cases in your head and say that nothing was tried.

## 6. Say what you did

After a change of a line or two, two sentences are enough: what an agent now does
differently and what went out, with "not tried" if that is so. After a larger one, as part
of your answer and in the language of the owner. If your answer has a fixed form, keep to
it and leave this out.

```
**Anlass:** <the moment that showed the need, or "keiner, vorsorglich">
**Geändert:** <file: what an agent now does differently>
**Gestrichen:** <what went out, or what you looked at and why it stays>
**Ausprobiert:** <runs, model, with and without the text, what came out; or "nicht, nur durchdacht: <the two cases>">
```
