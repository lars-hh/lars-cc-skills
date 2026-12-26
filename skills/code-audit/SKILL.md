---
name: code-audit
version: 1.0.0
license: MIT
description: "Examines a whole project like a strict auditor and changes nothing in it: measures first (which state is in use, what lies only on this machine, whether a fresh copy builds and passes its tests), reads the code, has a second reader refute the findings and look for what is missing, and leaves at most ten findings with proof, the important ones as issues. Use it when the owner wants to know what is wrong with a project as a whole: 'mach einen Code-Audit', 'mach einen weiteren Audit', 'prüf das Projekt als strenger Revisor', 'was kann uns da auf die Füße fallen?', 'wie gesund ist das Repo?', 'such nach Lücken im Repo', 'was ist an X technisch faul?', 'Tech-Debt', 'Bestandsaufnahme vom Code' before a large rebuild. With 'schau nur auf den Aufbau' or 'was macht das Weiterbauen so zäh?' it looks only at the structure. NOT for one change or pull request (second-look), NOT for one known bug (diagnosing-bugs), NOT for the look of the app (ui-check), NOT for an audit of a skill or a text (second-look), NOT for whether a project is worth going on with."
argument-hint: "[<folder or topic>] [nur Bericht | nur Aufbau]"
allowed-tools: Read, Glob, Grep, Agent, Bash(${CLAUDE_SKILL_DIR}/scripts/measure.sh *), Bash(git status:*), Bash(git fetch:*), Bash(git log:*), Bash(git show:*), Bash(git diff:*), Bash(git grep:*), Bash(git ls-files:*), Bash(git rev-list:*), Bash(gh repo view:*), Bash(gh issue list:*), Bash(gh issue view:*), Bash(gh pr list:*), Bash(gh pr view:*), Bash(gh label list:*), Bash(glab issue list:*), Bash(glab issue view:*), Bash(glab mr list:*)
---

# Code audit

The owner has built on this for weeks and no longer sees it. They want to know what will hurt
them, with proof, and in an order they can work through. A list of general advice is worth
nothing, and neither is "well structured overall".

**A finding has a place, a case and a proof.** The case says what happens to whom. The proof is
a command you ran in this audit or lines you have open. Without a case it is taste; without
proof it is a question. Write "nur gelesen" where you have not seen it happen.

**The project stays as it is.** No repair, no commit, no branch, nothing installed outside your
copy, no request to a live system that changes something. Work of others may be lying there.

**No secret is ever printed,** not even to check it. A settings file, `git show` and `git log -p`
print them, also behind a filter of your own. `measure.sh secrets <repo>` names the files and
commits without their contents; with thousands of commits it takes minutes, so start it in the
background. Compare values with a command that says yes or no.

## What the words allow

| The owner says | Then |
|---|---|
| "Audit", "Revisor", "such alle Probleme" | Everything below. Issues at once if the repository is private and belongs to the owner. If others read it, show the list and wait for a yes |
| Only a question ("wie gesund ist das?"), "nur Bericht", or nobody there to answer in a shared repository | The same audit, second reader included. No issues, no comments: report, and offer them |
| "nur auf den Aufbau", "was macht das Weiterbauen zäh?" | Read `references/structure.md` and follow only that |

A folder or topic narrows the findings, not the measuring.

## 1. Measure, before you read what the project says about itself

README, roadmap, instructions and earlier audits stay closed until step 2 is written. Whoever
reads them first checks only what they mention. What is already in your context is a claim.

`scripts/measure.sh` in the folder of this skill (`${CLAUDE_SKILL_DIR}`) prints facts and changes
nothing.

1. **Which state counts?** `git fetch`, then `measure.sh state <repo>`. Find the one that is
   used and built on: the newest work, what runs on this machine or a server, open pull
   requests. It is often another checkout or branch than the folder you were started in. Name
   the commit; the whole audit is about this one, whatever is changed next door meanwhile.
2. **What would be gone with this machine?** Commits and files that are on no server, looked at
   and not only counted: a branch merged by squash shows up too, although nothing is missing. And
   a branch deleted on the server still counts as saved: compare with `git ls-remote --heads`.
3. **Take a copy:** `measure.sh copy <repo> <commit>` makes a new folder with a clean copy in it.
   All commands run there. If you start a server, take a port nobody uses and make sure that it
   is yours that answers before you send anything: a delete meant for the copy has hit somebody
   else's server before.
4. **Does it work for somebody new?** In the copy set it up the way the project prescribes
   (of the README only the part about setting up), then
   build, test, lint, check types. Look up first what a command touches; leave out what reaches
   real data, other machines or a paid service. Note the numbers, skipped tests as well. If it
   cannot be set up, that is a finding and not a reason to stop: at least build it.
5. **Where is the weight?** `measure.sh code <copy>`: what is large, changes often and was
   repaired often.

Keep a file with notes in that folder, beside the copy: every number with its command, every
suspicion with its place. After a long run your memory is wrong, the file is not. **The report is
written from it.**

## 2. Read the code

Entry points first, then everything with consequences (writes or deletes data, money, login,
sending something out), then the heavy files from step 1. In a large project search all of it
for the angles below and read where something turns up.

Write down in five sentences what this is, where its data lies, what listens where and who uses
it. How bad something is depends on that: a tool for one person at home is not a bank. Only now
read the documentation, the decisions and an earlier audit. What was decided on purpose is no
finding, unless its reason is gone.

| Angle | Ask |
|---|---|
| Only here | What is on no server, or in no backup? |
| Somebody new | Does it run on another machine? What is tied to a version, a path, an account, a build of the system, and what breaks with the next update? |
| Way in | What listens on which address, and does every route check who asks? Secrets in the files or the history? Input that ends up in a shell, a query or a path? |
| Data | What can be overwritten, half written or deleted? Two writers at once? A migration without a way back? |
| Silent failure | Swallowed errors, "done" with nothing done, no time limit, a job whose failure nobody notices |
| Tests | Do the paths with consequences have one, and would it fail? Do they run by themselves? |
| Growth | What is fine today and not with ten times the data or after a year? |
| Leftovers | A second version beside the first, code without callers, packages nobody uses |
| Misleading text | Commands and paths in README and agent instructions that do not work. An agent will follow them |

Replace an angle that does not fit the project by one that does. "Nichts" is a good answer.

## 3. The second reader

You have looked at this for a long time and see what you expect. So every audit gets one, also a
small one and one without issues.

First write your findings into a file in the folder of the copy: number, place, case, proof, no opinion.
Then a fresh agent on the strongest model of your provider gets this, and starts no agents of
its own:

```
Read only. Change nothing in <repo>; run commands only in <copy>, commit <sha>. Print no secrets,
also none out of old commits. A server you start gets a free port, and you check that it is yours
before you send anything.
Do not run what reaches real data, other machines or a paid service: <commands left out>.
What it is: <the five sentences>
1. Before you open the file named below: look for yourself for what will hurt the owner of this
   project first. Angles: <the first column and question of each>. Write down what you find.
2. Then open <path of the file with my findings>. Try to refute each one
   at its place: is the line right, does the case happen, is there a caller, a test or a
   decision that settles it?
Answer: per finding `holds`, `wrong: <proof>` or `weaker: <what remains>`. Then what is missing
in the file, each with place, case and proof. Then what you did not look at.
```

Its new findings are checked by you like your own. They are often the best ones, so do not
leave the first part out. If you cannot start an agent, make this pass yourself, from the code
and not from your notes, and say in the report that nobody else looked.

## 4. Choose

Order by what happens and how likely it is, not by how easy the repair is. **At most ten
findings, the small ones included.** What has the same repair is one finding. The rest is a
number and not a list, neither in the report nor in an issue: the first five get repaired, and a
long tail hides them.

Then open every place once more, at the commit. A finding whose severity hangs on something the
code does not say ("is there a backup?") gets the milder rating and a question.

## 5. Issues

Ask the tool of the forge (`gh`, `glab`) whether there is a tracker, from the checkout and not from
the copy, which knows no server. Read the open issues and pull requests with their texts, the closed ones by title, the
labels and two recent issues as a pattern for form and language.

- **Covered by an open issue:** no second one. A comment only if you bring a fact it lacks.
- **Closed as not planned:** decided. No issue.
- **Open, but done long ago:** name it in the report with the proof. Closing it is for the owner.
- **An overview of an earlier audit:** take over what still holds and name the old one as one that
  can be closed, so that there is one list and not two.

**At most five new issues**, one for each important finding, each a change one session can
finish. Plus **one overview**, "Code-Audit <date>": the judgement in one sentence, the order,
the smaller findings as a checklist, the questions, what was not looked at, and "Sieht schlimm
aus, ist aber in Ordnung" with the reason, so that nobody repairs it later.

An issue is worked on by somebody who has not seen any of this: what shall be true afterwards,
what happens today (place, case, proof), how to tell that it is done as a command with its
result, what it does not touch. Link lines with the full commit, if that commit is on the
server; otherwise write path and line and "nur lokal".

An issue leaves the machine. No secrets, no addresses or names of private machines, no mail
addresses, nothing out of private data. In a public repository no finding about a way in
either; that one goes only into the report.

Create them one after the other, the overview last with the real numbers, and read them back.
Without a tracker, and only where you could have created issues without asking, the overview
becomes `docs/audits/<date>.md` in the checkout in use, not committed. That is the only file you
may write there, and the rules above for what leaves the machine hold for it too.

If a statement turns out wrong later, correct it everywhere it was written, in the issues too.

## 6. Report

Stop what you started and compare `git status` of the checkouts with the beginning. Write the
report from your notes, and only then delete the folder with `measure.sh clean <folder>`. If
issues wait for a yes, the folder stays until they exist; name its path. The report is in the
owner's language, in everyday words, **at most 300 words**; the details are in the issues:

```
**<Judgement in one sentence.>** Geprüft: <project>, <branch> <commit>, <x> von <y> Quelldateien ganz gelesen

**Zuerst**
1. **<what can happen>**: <case in one or two sentences>. Beleg: <command and result, or file:line>. <issue link>
2. …
3. …

**Danach:** <all others from the fourth on, one line each, name and link>
**Frische Kopie:** <set up, built, n tests passed, m failed, k skipped; or where it stopped>
**Nur auf diesem Rechner:** <what, or nichts>
**Zweiter Leser:** <model; n of m findings held; what they refuted, what they added>
**Sieht schlimm aus, ist aber in Ordnung:** <one or two>
**Nicht geprüft:** <…>
**Issues:** <overview link; n new, m already known, k that could be closed; or why none>

<The one question that changes the order, or: Nächster Schritt: „to goal #n“>
```

Without issues the findings under "Danach" get a second line with place and proof, and the limit is
500 words. Offer no repair in passing and start none. No estimates of effort: say how many files a change
touches.
