# Output

The owner reads this between two other things. What they must do comes first.
What runs by itself is a number.

Write in the owner's language. The examples are German because the ledger is;
for another language translate the fixed words. Question ids and thread links
stay as they are.

Contents: [Overview](#overview) · [Dry run](#dry-run) ·
[Follow-up messages](#follow-up-messages) · [Wrap-up](#wrap-up) ·
[Handover](#handover) · [Learnings](#learnings)

## Overview

`status` prints it as the result, `einfangen` after it has acted. In `feierabend`
it is the state of things until the wrap-up, and its last line says what the
wrap-up is waiting for: "Noch kein Fazit: offen sind F-1, F-3 und 2 Threads."

```
Captain · <project> · 18:40 · geprüft: <label-a>, <label-b> · nicht geprüft: <label-c> (kein Link)

Braucht dich (2)
F-1  <question>? A) <…> · B) <…>
     Empfehlung: A, weil <reason>
F-3  <question>? A) <…> · B) <…>
     Empfehlung: B, weil <reason>

Hängt (1)
<thread link>: seit 40 Minuten ohne Turn, <what is missing>. Einmal angestoßen.

Läuft 4 · Fertig 6, davon geschlossen 6 · Nicht belegt 2 · Geparkt 1 · Geschützt 1
```

**Header.** Project or "alle Projekte", time, every machine of the roster either
under `geprüft` or under `nicht geprüft` with its reason. Add here what limits
the whole picture: captain home not reachable, no roster, project file missing,
older failed threads not looked at. A dry run starts with "Probelauf".

**Night list first.** If the ledger has entries with an open result, `status`
compares them before everything else and puts a block `Nacht` under the header:
first each night run that failed, fell silent or was closed without a result, then
those that could not be checked, then those still running, each as its own line.
What was reached is a number.

```
Nacht (4)
<thread link>: nicht erreicht, beendet, aber der PR fehlt. Schon geschlossen.
<thread link>: nicht geprüft: keine Antwort von <label-b>
Erreicht 2
```

A thread that has a line in `Nacht` gets no second one under `Hängt`. It still
counts there: "Hängt 1 (siehe Nacht)".

**Braucht dich.** At most three questions, in the form of `questions.md`, the
rest as "2 weitere im Merkzettel". Questions that were already shown appear only
as "offen: F-1, F-3". `status` may have found questions that are in no ledger yet;
then it says "2 weitere neue" and not "im Merkzettel".

**Hängt.** One line per thread: link, what is missing, since when, what was done
about it. More than five: the five that block most, then a number.

**Counts.** Everything else, in threads. `Braucht dich` counts questions; if that
is not the number of threads that wait for the owner, add `Wartet auf dich <n>`.
The numbers then add up to the threads found. `Nicht belegt` is always in it, also
with 0, because those threads need attention later. A protected thread that is
stuck or waits for the owner gets its link behind the number. Single lines for
these threads are in the ledger, or on request.

An empty section is left out. If nothing needs the owner, protected and parked
threads included: "Nichts braucht dich." only if all machines were checked,
otherwise "Auf den geprüften Rechnern braucht dich nichts." If only such a thread
waits for them, leave the sentence out; its link stands behind the number.

With `status all`: one header, then `Braucht dich` and `Hängt` across all projects
with the project name in front, then one line of counts per project.

## Dry run

The header starts with "Probelauf". After the overview comes one block:

```
Würde tun (5)
1. <thread link>: schließen, weil <PR link> nach der letzten Anfrage gemergt wurde
2. <thread link>: einmal anstoßen, weil <observed reason>. Text: „<one line>“
3. <thread link>: Frage übernehmen (neu), weil <reason>
4. <thread link>: Beleg anfragen, weil weder PR noch Commit genannt ist
5. danach: <thread link> mergen lassen, sobald 2 fertig ist

Nichts zu tun: <thread link> (läuft), <thread link> (geschützt)
Nichts davon ist geschehen.
```

Here every thread is named, in the order of the steps, because the owner is to
check the plan. The last line is always: "Nichts davon ist geschehen."

## Follow-up messages

Only what changed since the last message, then "offen: F-1, F-3". No second
overview, no repeated question, no report that nothing happened.

## Wrap-up

`feierabend` ends with it, and it is **always the last step**: after the last
settled thread, the night list, the clean-up and the end-state check
(`feierabend.md`, step 5). At the start of a run there is only the overview. If
something happens after the wrap-up, correct the affected part instead of leaving
it wrong.

Six parts, each at most three lines:

```
Fazit · <project> · <day on which the run started>

Geschafft: <results with links, not activities>
Offen und geparkt: <what> – <owner>, <trigger>
Nachtläufe: <what>, Erfolg heißt <sign>
Gut / schlecht: <one each>
Learnings: <what goes into the project, with the place>
Morgen: 1. <…> 2. <…> 3. <…>
```

- More than three lines of material: the most important ones, then "n weitere im
  Merkzettel".
- A part without content says "nichts". A missing part would look forgotten.
- Say what was not reached: worktrees that stayed with a reason, machines that
  were not checked or not cleaned.
- "Offen" questions only as numbers.

The day is finished when every thread that is not protected is settled, parked
or on the night list. As long as one is not, there is no wrap-up; the overview
names it.

The same text is stored in the captain home as `wrapups/<YYYY-MM-DD>-<project>.md`,
with the first line as the heading (`# Fazit · <project> · <date>`), then a line
`Geprüft: … · Nicht geprüft: …` and each part under its own `##` heading with the
same word. Other tools read it there.

## Handover

The handover belongs in the project repository, so every machine sees it. Run
`compass wrap`, which writes `.compass/HANDOFF.md`. It takes no text as an
argument, but it runs in this thread and so knows the wrap-up you have written.
That is its input, with pull requests only as links without their state: the state
is old by the next morning, and `status` reads it fresh. compass keeps its own
form and may shorten the text; the complete one is in `wrapups/`.

**The captain home is private, the project may not be.** Unless you know that only
the owner can read the repository, nothing of this may get into the handover: labels
of machines, accounts and models, names of customers, quotes of the owner and
thread links. Read `HANDOFF.md` after the call and correct it before any commit. The
same holds for learnings that go into `.compass/`. What is missing there stands in
`wrapups/`.

compass does not commit. Whether the captain does is a switch per project,
`Übergabe-Commit` in the project file. The first matching row counts:

| Case | Then |
|---|---|
| `.compass` is excluded, or a team repository | no commit, whatever the switch says |
| `nein`, or no entry | no commit. This is the default |
| The main checkout is not on the default branch, or is behind its remote after `git fetch` | no commit, name the reason in the wrap-up |
| `ja, direkt` | run exactly the commit line that compass prints, then push. If `Merge rollt automatisch aus` is not `nein`, no commit, name the reason |
| `ja, als PR` | the commands below. The captain does not merge this pull request |

Without a commit the handover stays an uncommitted file in the project. Other
machines read the copy in `wrapups/`.

The commit is a documentation change of its own: all of `.compass/`, no code. It
is the only one the captain makes in a project. If compass is not installed on
this machine, say that the handover is missing. Do not write a replacement format.

**As a pull request,** in one call from the main checkout. It uses an index of its
own, so the checkout keeps its branch and its staged files; other threads may be
working there.

```sh
export GIT_INDEX_FILE="$(mktemp -u)"
git read-tree origin/<default> && git add .compass &&
  sha=$(git commit-tree "$(git write-tree)" -p <parent> -m "compass: wrap <YYYY-MM-DD>") &&
  git push origin "${sha}:refs/heads/captain/handover"
rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
gh pr create --head captain/handover --base <default> --title "compass: wrap <YYYY-MM-DD>" --body "Handover, documentation only."
```

`<parent>` is `origin/<default>`. If the pull request of an earlier evening is
still open, it is `origin/captain/handover`, and `gh pr create` is left out. If
that branch exists without an open pull request, use a new branch name with the
date. Never force the push. On GitLab: `glab mr create`.

After the merge the next pull in the main checkout stops at these files. Then
`git add .compass`, and if `git diff --cached --quiet origin/<default> -- .compass`
returns 0, the pull goes through.

## Learnings

| About | Goes to |
|---|---|
| The project: how it is built, tested, rolled out, what broke | the project repository, in `.compass/` through `compass capture`; a rule for the captain in `.compass/CAPTAIN.md` only as a proposal to the owner |
| This skill: a rule that did not fit, a call that failed, a step that was missing | an issue in the captain home with the label `skill-report` |

Never into the memory of one machine or account: other machines do not read it.

For a skill report, search the open issues first and add to an existing one:

```sh
gh issue list --repo <captain home> --label skill-report --search "<words>"
gh issue comment <number> --repo <captain home> --body "<…>"     # it exists already
gh issue create --label skill-report --repo <captain home> --title "<…>" --body "<…>"
```

`<captain home>` is `<owner>/<repo>` as part of the address that
`git -C ~/captain-home remote get-url origin` prints. Always name it: without
`--repo` the issue would land in the project, which may be public. State the
command, the step, what happened and what was expected, without contents of
threads and without secrets.

**The captain never edits itself.** The reports are worked in later, outside a
captain run: audit the skill, heal it, audit it again, publish a new version.
