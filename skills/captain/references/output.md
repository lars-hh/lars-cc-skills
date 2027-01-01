# Output

The owner reads this between two other things, often on a phone. What they must
do comes first. What runs by itself is a number.

Write in the owner's language. The examples are German because the ledger is;
for another language translate the fixed words. Thread links stay as they are.

Contents: [Form](#form) · [Overview](#overview) · [Plan](#plan) ·
[Dry run](#dry-run) · [Follow-up messages](#follow-up-messages) · [Wrap-up](#wrap-up) ·
[Handover](#handover) · [Learnings](#learnings)

## Form

This is the neutral standard for every message. What the owner has written under
`Darstellung` in `roster.md` goes before it (`roster.md` next to this file).

- **The first line is the result,** in one sentence. No header, no list of what
  was done, no announcement.
- **Short lists and sentences.** No output in a code block, no table, nothing
  aligned with spaces: on a phone such lines run out of the picture, and a link in
  them cannot be tapped. The samples below stand in quote marks only to set them
  apart; print them as plain Markdown.
- **Thread links as T3 Code returns them,** so that they can be tapped. A pull
  request as a link too.
- **At most three points** that want something from the owner, over all sections
  together. The rest is a number: "3 weitere". Order: a night run that failed or
  fell silent, then what waits for the owner, then what is stuck.
- **The end is exactly one open thing:** the one next step, or the questions, as
  dialog or as text. If nothing is open, stop without a closing line.
- **"Live" only with the place where it shows,** or with the sentence that nobody has
  looked (`classification.md`, "Live is what the owner can see").
- **No time estimates,** neither for the owner's part nor for work that is still
  running. Times that were observed are fine.
- **Question numbers stay in the ledger.** In the chat a question goes by its
  subject. A number may stand behind it in brackets, and does so in a question asked
  as text, but nobody must need it to understand the message.
- Short never means less honest: machines that were not checked, threads without
  evidence and steps that were left out are always named, in one line.

If a dialog follows in the same turn, the text before it may reach the owner only
in part. Where the host has a call that shows a message at once (in T3 Code
`send_to_user`), send the overview with it and then open the dialog.

## Overview

`status` prints it as the result, `einfangen` after it has acted. In `feierabend`
it is the state of things until the wrap-up, and its last line says what the
wrap-up is waiting for: "Noch kein Fazit: offen sind 2 Fragen und 2 Threads."

> **Zwei Entscheidungen fehlen, ein Thread hängt.** <project>, 18:40
>
> **Braucht dich**
> - <question in one sentence>? <thread link>
> - <question in one sentence>? <thread link>
>
> **Hängt**
> - <thread link>: seit 40 Minuten ohne Turn, <what is missing>. Einmal angestoßen.
>
> Sonst: 4 laufen, 6 fertig (alle geschlossen), 2 nicht belegt, 1 geparkt, 1 geschützt.
> Geprüft: <label-a>, <label-b>. Nicht geprüft: <label-c> (kein Link).
> Geplant: „<title of the scheduled task>“ morgen 09:30.
>
> Als Nächstes: <the one open thing>

**First line.** The result, then the project or "alle Projekte" and the time from
`date`. A dry run starts with "Probelauf:".

**Night list.** If the ledger has entries with an open result, `status` compares
them before everything else. A section **Nacht** then stands first: each night run
that failed, fell silent or was closed without a result, then those that could not
be checked, then those still running. What was reached is a number: "Erreicht: 2".
These points count towards the three. A thread that has one in `Nacht` gets no
second one under `Hängt`; it still counts there: "1 hängt (siehe Nacht)".

**Braucht dich.** One sentence per question and the thread it comes from. In a
writing run options and recommendation stand in the dialog or in the text question
(`questions.md`), so they are not repeated here. `status` asks nothing, because it could not keep the
answer. It names the questions, new ones without a number, and offers `einfangen`.

**Hängt.** One line per thread: link, what is missing, since when, what was done
about it. A scheduled CI run that was not green and is not evaluated stands here too, with its
link, its result and who looks at it: "Nacht-CI [<run id>](<url>): abgebrochen, liegt bei <thread
link>". As long as nobody has it: "liegt beim Captain, noch nicht zugeteilt". It counts as no
thread in the numbers.

**Sonst.** Everything else as numbers, in threads. If a question belongs to no
thread or several to one, add "<n> warten auf dich". The numbers and the points then
add up to the threads found. `nicht belegt` is always in it, also with 0, because
those threads need attention later. A protected thread that is stuck or waits for
the owner gets its link behind the number. Single lines for these threads are in
the ledger, or on request.

**Geprüft.** One line with every machine of the roster, checked or not checked with
its reason, and what else limits the picture: captain home not reachable, no
roster, project file missing, older failed threads not looked at.

**Plan.** If the ledger has a plan of today with waiting packages, one line: "Plan von
heute: 3 gestartet, 2 warten (#11 auf Platz, #9 auf den Merge von #8)." `einfangen` puts
the links of what it has just started in front, and says it if a model was replaced. In
`feierabend`: "2 Pakete warten noch und starten heute nicht mehr (#11, #9)." If an earlier
plan was closed in this run, one line for that. A package that has no attempt left stands
under **Hängt**.

**Geplant.** If scheduled tasks belong to the project, one line: the next one with
title and time, the rest as a number (`inventory.md`, "Scheduled tasks").

An empty section is left out. If nothing needs the owner, protected and parked
threads included: "Nichts braucht dich." only if all machines were checked,
otherwise "Auf den geprüften Rechnern braucht dich nichts." If only such a thread
waits for them, leave the sentence out; its link stands behind the number.

With `status all`: the same form once across all projects, with the project name in
front of each point, then one line of numbers per project.

## Plan

`verteilen` shows it before anything starts.

> **5 Pakete aus 10 Issues, 2 starten sofort.** <project>, 09:10
>
> - **<title>** (#3, #5): `normal`, weil <half a sentence>. <label-a>, startet sofort.
>   Ziel: <`Ziel` from the ledger>
> - **<title>** (#8): `klein`, weil <half a sentence>. <label-a>, startet sofort.
>   Ziel: <`Ziel` from the ledger>
> - **<title>** (#9): `schwer`, weil <half a sentence>. Nur <label-b>, weil <reason>. Wartet auf #8.
>   Ziel: <`Ziel` from the ledger>
>
> 2 weitere, beide warten auf Platz:
> - #11, `normal`: <its `Ziel` in one sentence>
> - #12, `klein`: <its `Ziel` in one sentence>
>
> Kontingent <account A>: Sitzung <rest>% bis <reset>, Woche <rest>% bis <reset> (Stand <checked>).
> Kontingent <account B>: unbekannt (<reason>).
>
> In Arbeit: #6 (<thread link>), #7 (<pull request link>).
> Möglicherweise erledigt: #4 (<pull request link>).
> Unklar: #10, es fehlt, woran man das Ergebnis erkennt.
> Vermutlich derselbe Bereich: #8 und #11 (<area>).
> Von anderen verfasst: #11 (<login>), noch nicht im Ziel: <point>.
> Aus Kommentar von <login> zu #8, noch nicht im Ziel: <point>.
> Stärken noch nicht bestätigt. Nicht geprüft: <label-c> (kein Link).

- **First line:** packages, issues that were read, and how many start at once. If no
  place is free: "keines startet sofort, <n> Threads arbeiten schon"
  or "… <n> PRs offen, Grenze <m>".
- Under the packages, one `Kontingent` line per allowed account on the planned machines.
  Show remaining percentages, reset times and check time. If a reading or a reset is unknown,
  say so. If an active ledger entry blocks the account, say when it ends or `bis unbekannt`.
  Use roster labels and leave out profile details from T3.
- **At most three packages in full,** the first ones by `Position`. The rest is one short
  line each, with issue numbers and strength. All in full on request.
- **The goal of every package is always shown,** because the yes covers it and nobody can
  agree to something they have not seen. In full it is the line "Ziel:", word for word from
  the ledger. For the others it is one sentence, shorter in words but complete: every result
  that `Ziel` holds is in it. If that does not work in one sentence, show the `Ziel` itself.
  No wish about length leaves a goal out.
- In a project that is team work, every package names its account, the short lines too:
  "<label-a> über <account label>, startet sofort."
- A package goes by its issues, never by `P-<n>`; that number stays in the ledger.
- Each of the lines below the packages only if it has content, one line per kind (points by
  somebody else: one line per point), at most three links in it. An issue that waits for another one or only collects others
  stands under "Unklar" with that reason. Issues that stand in today's plan already: "Schon
  verteilt: #2".
- **These labels are fixed,** word for word as in the sample and in a dry run too: "In
  Arbeit", "Möglicherweise erledigt", "Unklar", "Vermutlich derselbe Bereich", "Von anderen
  verfasst", "Aus Kommentar von", "Schon verteilt".
- "Von anderen verfasst" and "Aus Kommentar von" name every point that comes from somebody
  else and is not part of a goal yet (`verteilen.md`, step 3, "Goal"). A package whose goal
  hangs on such an answer says "Ziel: hängt an deiner Antwort zu #11". A point the owner has
  accepted before keeps its author: "#11 (<login>), im Ziel". If authors could not be
  compared: "Verfasser nicht geprüft."
- What was split or could not be checked is named in one line.
- A plan of an earlier day that was closed at the start: "Plan vom <date> geschlossen,
  nicht gestartet: #14, #15."
- The open thing at the end is the start question (`questions.md`, "Form"). In a dry
  run the first line starts with "Probelauf:", and the last one is "Nichts davon ist geschehen. Sag „mach das“, dann plane
  ich echt und frage vor dem Start noch einmal."

After a change only what changed: "#9 ist jetzt mit `normal` eingeplant. Sonst bleibt
alles." If a `Ziel` is new or has changed, it is shown again, word for word. Before the
start a package is planned; "läuft" is only what has a thread.

After the start:

> **2 Threads gestartet, 3 Pakete warten.** <project>, 09:20
>
> - <thread link>: #3, #5
> - <thread link>: #8, mit dem Ausweichmodell, weil <reason>
>
> Es warten: #9 (auf den Merge von #8), #11 und #12 (auf Platz).
>
> Als Nächstes: Das nächste Paket startet, sobald ein Thread sich meldet. Mergst du selbst, sag danach „fang mal ein“.

A package that has no attempt left is a point of its own with its reason, before the
started ones. If nothing waits, the last line is left out.

## Dry run

The first line starts with "Probelauf:". Instead of points for the owner comes one
point per **kind** of step, in the order in which it would happen:

> **Probelauf: 4 Threads würden geschlossen, 1 angestoßen, 2 Fragen gestellt.** <project>, 18:40
>
> - **Schließen (4):** <thread link>, <thread link>, <thread link>, 1 weiterer. Alle PRs nach der letzten Anfrage gemergt.
> - **Anstoßen (1):** <thread link>, weil <observed reason>. Text: „<one line>“
> - **Fragen (2):** <subject>, <subject>
> - **Danach:** <thread link> mergen lassen, sobald <condition>
>
> Unberührt: 3 laufen, 1 geschützt.
> Geprüft: <label-a>. Nicht geprüft: <label-b> (<reason>).
>
> Nichts davon ist geschehen. Sag „mach das“, dann läuft es echt.

This is the form for `einfangen` and `feierabend`; that of `verteilen` is under "Plan".
At most three links per point, the rest as a number. A step whose reason differs
from the others in its point is named on its own. Keep the full plan at hand,
every thread with its step and reason, and show it when the owner asks. "Nichts
davon ist geschehen." is never left out.

## Follow-up messages

Only what changed since the last message. No second overview, no repeated question,
no report that nothing happened. What is still open is a number with its subject:
"Noch offen: 2 Fragen (<subject>, <subject>)."

## Wrap-up

`feierabend` ends with it, and it is **always the last step**: after the last
settled thread, the night list, the clean-up and the end-state check
(`feierabend.md`, step 5). At the start of a run there is only the overview. If
something happens after the wrap-up, correct the affected part instead of leaving
it wrong.

It has six parts and two forms.

**In the captain home,** complete, as `wrapups/<YYYY-MM-DD>-<project>.md`: the
heading `# Fazit · <project> · <date>`, a line `Geprüft: … · Nicht geprüft: …`, then
each part under its own `##` heading with at most three lines. Other tools read it
there, so these headings stay German in every language.

| Heading | Content |
|---|---|
| `Geschafft` | results with links, not activities |
| `Offen und geparkt` | what, its owner, its trigger. Questions only as numbers. Packages of the plan that were not started, with their issues |
| `Nachtläufe` | what, and what proves its success; also scheduled tasks that fire before the next run |
| `Gut / schlecht` | one each |
| `Learnings` | what goes into the project, with the place |
| `Morgen` | three points at most |

- More than three lines of material: the most important ones, then "n weitere im
  Merkzettel". A part without content says "nichts". A missing part would look
  forgotten.
- What was achieved today may be called merged; it is a result. What is still open
  carries no state of its pull request, because that is old by the next morning.
- Say what was not reached: worktrees that stayed with a reason, machines that
  were not checked or not cleaned.

**In the chat,** shorter: the result as the first line, then one line per part that
has content, and the one thing for tomorrow at the end.

> **Feierabend: 3 PRs gemergt, kein Thread hängt.** <project>, <day on which the run started>
>
> - **Geschafft:** <the most important result with link>, 2 weitere
> - **Offen:** <what, trigger>, 1 weiterer
> - **Nachts:** <what>
> - **Nicht gestartet:** 2 Pakete (#11, #9), morgen neu verteilen
> - **Nicht erreicht:** <label-c> nicht geprüft (kein Link), 1 Worktree bleibt
>
> Morgen zuerst: <the one thing>

The day is finished when every thread that is not protected is settled, parked
or on the night list. As long as one is not, there is no wrap-up; the overview
names it.

## Handover

The handover belongs in the project repository, so every machine sees it.

**Merges come first.** `compass wrap` runs only when no merge that was ordered is
still under way and the main checkout holds the state after the last one. Merges of
night entries with `Merge erlaubt: ja` do not count here: the handover is written before
them and names them under `Nachtläufe` as still to come. If a pull
request stays open that changes `.compass/` itself
(`gh pr view <url> --json files`), a second handover beside it would collide: the
handover then goes into that pull request through its thread, or it is named as
missing in the wrap-up.

Run `compass wrap`, which writes `.compass/HANDOFF.md`. It takes no text as an
argument, but it runs in this thread and so knows the wrap-up you have written.
That is its input, with pull requests only as links without their state: the state
is old by the next morning, and `status` reads it fresh. compass keeps its own
form and may shorten the text; the complete one is in `wrapups/`.

**The captain home is private, the project may not be.** Unless you know that only
the owner can read the repository, nothing of this may get into the handover: labels
of machines, accounts and models, names of customers, quotes of the owner and
thread links. Read `HANDOFF.md` after the call and correct it before any commit. The
same holds for learnings and for `CAPTAIN.md`, because the commit takes along all of
`.compass/` (`project-file.md`, "Versioned or not"). What is missing there stands in
`wrapups/`.

compass does not commit. Whether the captain does is a switch per project,
`Übergabe-Commit` in the project file. The first matching row counts:

| Case | Then |
|---|---|
| `.compass` is excluded, or a team repository | no commit, whatever the switch says |
| `Begleitpflicht` names something | the captain does not run `compass wrap` in the main checkout at all. A thread writes the handover, see "Companion files". If the field is `unbekannt` or missing, look the rule up first in the instructions of the repository (`project-file.md`) |
| `nein`, or no entry | no commit. This is the default |
| The main checkout is not on the default branch, or is behind its remote after `git fetch` | no commit, name the reason in the wrap-up |
| `ja, direkt` | run exactly the commit line that compass prints, then push. If `Merge rollt automatisch aus` is not `nein`, no commit, name the reason |
| `ja, als PR` | the commands below. The captain does not merge this pull request |

Without a commit the handover stays an uncommitted file in the project. Other
machines read the copy in `wrapups/`.

The commit is a documentation change of its own: all of `.compass/`, no code. It
is the only one the captain makes in a project. If compass is not installed on
this machine, say that the handover is missing. Do not write a replacement format.

### Companion files

Some projects demand that a change under `.compass/` comes
together with other files in the same commit, for example rebuilt views. An
uncommitted `HANDOFF.md` in the main checkout would then break a rule of the project
and stand in the way of the threads working there. So the handover, the project file
and learnings go in as **one pull request by a thread**, whatever `Übergabe-Commit`
says; the switch is about commits of the captain. Only the first row of the table goes
before it: in a team repository, or where `.compass` is excluded, nothing is committed
and the handover stays in `wrapups/`.

If the pull request of an earlier evening is still open, its thread adds to it; no
second one is started. Otherwise:

1. Start one with `t3_thread_launch` on the role `Ausgelagerte Arbeit`, in a worktree
   of its own from the remote default branch (`steering.md`, "Replacement", for the
   call), on an account that is allowed for this project (`roster.md`, "Accounts"). Its
   message uses the form of `steering.md` and holds the text for the handover, the project file if it is not in the repository yet, the learnings, and
   the duty from the project file. What must not leave the captain home, see above,
   is taken out before.
2. Asked: run `compass wrap` with this text in that worktree, make the companion
   files, one commit, one pull request, no merge.
3. Wait until the pull request is open (`steering.md`, "Sending") and add its link to
   the wrap-up. Then the thread is `geparkt`: owner is the next captain run, trigger is the merge.
   Merging follows the merge rules like any other pull request.

If no thread can do it tonight, the handover is missing in the project; the wrap-up
says so, and `wrapups/` holds the text. Never leave it uncommitted instead.

### As a pull request

In one call from the main checkout. It uses an index of its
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
