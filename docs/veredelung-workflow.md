# Building or refining a skill

How a skill gets into this toolkit, from the idea to the installed plugin. "Veredelung" is
German for refinement: taking somebody else's skill and making it fit. This is the way the
skills of December 2026 were built. The commands are in
[`adding-a-skill.md`](adding-a-skill.md).

## 1. Decide whether it is needed

- What is it for, and what does the owner do today instead? Count the real use in old
  sessions, in the tool calls and not in the text.
- Does something here do it already? Then extend that. An idea that fits into an existing
  skill does not need one of its own.
- Vanilla if it fits as it is and upstream keeps it alive. Refined if it must fit the
  owner's way of working. If more than half gets rewritten, say so in `origin.yaml`: ideas
  taken, text new.

The owner decides whether it comes in, before anything is built. A vanilla skill skips step 3;
one run and one review round are enough. A skill of your own skips step 2, and its
`origin.yaml` carries `mode: authored` and `original_author`.

## 2. Bring in the source

Read the whole upstream text first, scripts and tool permissions too. Pin the commit, copy
the LICENSE and, if there is one, the NOTICE. For a missing license file, another file name
or a redistributor follow [`license-audit.md`](license-audit.md).

## 3. Write

Load `writing-for-agents` and follow it. `skill-creator` helps when a description has to be
tuned with measurements. The body is Markdown.

## 4. Try it out

Runs in throwaway folders, each with its own. Judge by files, calls and output. At least:

- the case it is made for, with the strongest and the weakest model that will use it,
- the same case without the skill,
- the opposite case, in which it has to stop or stay silent,
- whether it starts by itself, in the owner's words.

Pack traps into the task that a real run would meet. Say how many runs there were. If a
script is part of the skill, test it on macOS and Linux.

## 5. Have it looked at

`second-look`, with `writing-for-agents` among the rules in the brief, for at most three
rounds. Work in what is right, decline with evidence what is not. Test again after changes
to behaviour.

## 6. Write down where it comes from

- `origin.yaml`: upstream, pinned commit, what was kept and what is different and why,
  deviations left on purpose. "Customized for our needs" says nothing.
- `THIRD_PARTY_LICENSES.md`, `README.md`, `.claude-plugin/marketplace.json`.
- `docs/skill-learnings.md`: one dated line for each thing a run or a review has shown.
  They live here and not in a private vault, so that every clone has them.
- No `version` in `marketplace.json`. Updates go by commit, a version there would stop them.

## 7. Check, merge, install

```bash
./scripts/audit-license.sh
./scripts/verify-attribution.sh
./skills/security-auditor/scripts/marketplace_audit.sh skills/<name>/
claude plugin validate .
```

Look through the diff for private names, machines, customers and keys; the repository is
public. The pull request says what was not checked. A new skill has to be installed
once on every machine, updates arrive by themselves ([`deployment.md`](deployment.md)). Run it
once from there.

## If it goes off the rails

- It only fits one owner: then it belongs into their instruction file.
- The changes make the original less clear: keep the original and note the friction.
- The model does it just as well without: leave it out.

## The older way

Until December 2026 this document used `create-plans`, `skill-auditor` and `heal-skill` from
`taches-toolkit`. In a small comparison they were nowhere better than the steps above, and
the auditor asked for a conversion to XML that this toolkit does not want. The bundle stays
in the repository.
