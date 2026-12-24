# Skills and commands

What is special about a text that is loaded as a skill. The figures are from the
documentation of Claude Code, December 2026 (https://code.claude.com/docs/en/skills); look
there if something behaves differently.

## Who may start it

| The skill | Frontmatter | Costs |
|---|---|---|
| should start by itself, or another skill calls it | `description` with the occasions | its description in every session |
| is only started by hand | `disable-model-invocation: true` | nothing, but somebody has to remember it, and no other skill can call it |
| belongs to certain files | `paths` with patterns, as in a rule file (not in command files) | nothing until such a file is touched |

If it always starts by hand, do not pay for a description. `paths` counts from the folder
the session was started in.

## The description

It is the only thing the agent sees before it decides. So all occasions belong there and
none into the body.

- First what it does in one sentence, then when to load it, with sentences the owner really
  says. Take them from old sessions, do not make them up.
- Agents load too rarely rather than too often. Name the inconspicuous occasions as well.
- `NOT for …` only for neighbours that are really mixed up, with the name of the right one.
- The listing cuts each entry at 1,536 characters. If all skills together are too long, the
  descriptions of the least used ones are dropped, so a new skill is hit first.

## The body

- After a long conversation is condensed, only the first 5,000 tokens of a skill come back.
  What must always hold stands at the top. With many skills loaded, older ones may not come
  back at all.
- It is read once, when it is loaded. Write rules for the whole task ("after every edit"),
  not for the moment.
- Long tables, rare branches and material for only one case go into files next to it, each
  with a pointer that says when to read it. What every run needs stays in.
- A script beats a described procedure if the steps are the same every time.
- `allowed-tools` allows without asking, it does not forbid anything else. Keep it narrow,
  and do not take it for a barrier.

## Splitting and joining

Two skills instead of one are worth it if both are started on their own, by different words,
or if one may do something the other must not. Otherwise it is one skill with two sections.
Rules that two skills need stand in one of them, and the other loads it.

## Before it goes out

- Does it start by itself? Give a fresh session a task in the owner's words, without the name
  of the skill, and look in the record for the call. Then a neighbouring task for which it
  must stay silent.
- Do the callers still fit? Search for the name of the skill in the other skills, commands
  and instruction files.
- Is it public? Then no names, machines, customers or keys, not in examples either.
