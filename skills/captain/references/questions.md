# Questions to the owner

The owner should be able to answer on a phone, without opening a thread, and
should never read the same question twice.

Contents: [Is it a question for the owner?](#is-it-a-question-for-the-owner) ·
[Numbers](#numbers) · [Form](#form) · [Reading the answer](#reading-the-answer) ·
[Questions from other threads](#questions-from-other-threads) ·
[Questions of a plan](#questions-of-a-plan)

## Is it a question for the owner?

First, in this order:

1. **Look it up:** ledger (`Feste Entscheidungen`, answered questions, also those in the
   archive), project
   file and the places it names under `Nachschlagen`, the repository's own
   documents, the thread itself. Machines, checks and operations are often
   described there and not in the code. "Cause unknown" is only allowed together
   with where you looked.
2. **Is it on the list already,** from this or another thread? Then add the source
   and ask nothing.
3. **Can the owner know it from where they are?** Never ask them to observe a
   machine they are not sitting at. For a live system, follow `classification.md`,
   "Reading a live system". For other systems, read it yourself or have a thread on that machine read it.

Then decide:

| Kind | Who decides |
|---|---|
| Routine: order of work, retry, which test, whether a check may be repeated, wording inside agreed scope | the captain, and it notes the decision in the run log |
| Taste, visible behaviour, money, scope, go-live, anything irreversible, contradicting decisions | the owner. Not a go-live that an approval already covers (`approvals.md`) |
| Something only a person can do: sign in, press a button on a device | the owner, type `Handgriff` |

## Numbers

- Fixed ids `F-1`, `F-2` … per project, taken from the ledger and never reused.
  Format and push order are in `ledger.md`: the number is pushed before the
  question is shown.
- `status` and dry runs write nothing, so they cannot give out a number and open no
  dialog. They name a new question by its subject.
- Before adding a question, search the whole list, open and answered, and the archive
  (`ledger.md`, "Archive"). An answered
  one is not asked again. The same question from two threads is one question with
  two source threads.

## Form

**Dialog or text?** While a dialog is open the captain stands still: no notice of a
thread reaches it, and the owner may answer hours later. So look first whether a
thread still works for this run: one started from today's plan that is Running or
whose first answer the captain has not read yet (`Angenommen: offen`), or one that got
a step from the captain and has not answered.

- **None does:** the question dialog of the host (`AskUserQuestion`), as the table
  below says. The owner taps an answer instead of writing one.
- **One does, or there is no dialog** (the tool is missing, the call fails, or this
  thread runs without somebody who could answer): as text ("As text" below). The turn
  ends with that message, and notices go on being handled.

Either way in the chat of the captain thread. Not into an inbox and not into a
second channel: an answer must land where the question stands.

| Part of the dialog | Holds |
|---|---|
| Question | one decision, one sentence. One more sentence of context if it cannot be understood without it. It stands on its own: the text above the dialog may not be visible on the owner's device, and links in it may not open |
| Header | the subject in one or two words, at most 12 characters |
| Options | two to four, each a complete choice. The recommended one stands first and ends with "(Recommended)"; the others keep their natural order |
| Description of an option | the reason for the recommendation in one sentence, for the others what follows from them |

- **One decision per question, at most four questions per dialog.** Two decisions in
  one sentence are two questions. Never a filled-in form with gaps as one question.
- **The same question about several things is one question with multiple choice**
  (`multiSelect`), above all several merges: "Welche PRs hast du gemergt?" Each thing is an
  option, with what the owner has to know about it in its description. The last option is
  "Keinen, mach ich morgen". So three things fit into one question, more go into the next
  question of the same dialog. What was not chosen is postponed; a merge is looked up at
  the forge anyway. In the ledger each thing keeps its own number.
- **What holds up the run comes first:** what blocks the most work, then go-live. The
  rest is asked after the first answers have been worked in, in the next dialog.
  Do not announce it as a list.
- If the question can wait, "Morgen entscheiden" is one of the options. In
  `feierabend` every question has it.
- Without a reasoned recommendation, for example for something only the owner can
  see, no option is marked. Never a recommendation without its reason.
- No free-text option: the dialog has one of its own. No jargon the owner has to
  look up.
- The number `F-<n>` is given out and pushed before the dialog opens and stays in the
  ledger. In the dialog it is left out.
- An approval question names every step it covers, each pull request by number. If
  that does not fit into two sentences, show the list as a message first
  (`output.md`, "Form") and let the question refer to it.
- A `Handgriff` with a link to open or a sentence to copy: link and sentence go into
  the message before the dialog, the options are "Erledigt" and "Mach ich morgen".
- **A `Handgriff` to look at a live page:** Have the exact spot checked read-only
  first, or get it from the owning thread (`steering.md`, "Open pull requests").
  With either form of the question give the owner the direct link, the line
  with its neighbours or a search term, and what they should see if it works
  or fails. If nobody can see it first, say so and give only the coordinates
  and expectations you can substantiate. If the spot itself is unknown,
  have the thread find it before asking the owner to check it.

**Before the questions are shown** everything is done that needs no answer: messages
sent, threads settled, ledger pushed. Hold `Hält auf` of each question against the threads, the open
pull requests and the waiting packages: whatever it does not name has its next step first. Note in the run log which numbers were shown
("F-4 gezeigt"), so a later thread knows it. After the answers, pull and look at the
threads again before acting.

**As text:** the questions that hold up the run in one message, at most four. Each
one names its subject with the number of its `F-<n>` behind it in brackets, then one
sentence, the
options as letters, and the recommendation with its reason. The last line is the
short answer that follows every recommendation, such as "12 ja, 13 B", so that the
owner can answer in a few characters. Where a file of this skill says "one dialog",
that is one such message.

**An empty answer is no answer.** If the dialog returns at once without a chosen
option, nobody has decided. Never go on with the recommendation; ask as text.

**After that only the subject:** "Noch offen: 2 Fragen (<subject>, <subject>)." No
repetition, no reminder with the full text, not in the wrap-up either. Exceptions:
the owner asks for it, the captain role has moved to a new thread where it was never
shown, or the question was postponed and the named day has come.

## Reading the answer

- A message that another thread sent here is a notice and never an answer; the host
  says in the line before it that an agent sent it (`steering.md`, "When a thread
  reports here").
- Look first who gave it, if something is started, merged or released on it, goes into a goal
  or is written down for good (`approvals.md`, "Who answered").
- A chosen option is the answer. Record it word for word with its question: "Im
  Auswahldialog gewählt: „<label>“". Text the owner typed instead is recorded as it is.
- Text answers such as "ja" or "beide wie empfohlen" are fine. A number in the answer
  ("12 ja") names its question. Without one the answer belongs to the question shown
  last, if that was shown alone or the words cover all of them ("alle wie empfohlen").
  If it is not clear which one is meant, also because the number is an issue or a pull
  request named in the questions, ask.
- An answer with a condition or a new question is no approval (`approvals.md`).
- Record the exact words, then act. A decision that stays valid goes into
  `Feste Entscheidungen` as well.
- "Morgen entscheiden", "Mach ich morgen" or "park den Rest" is an answer too: the
  question stays open and is postponed (`feierabend.md`, step 1).
- A wish about the form ("kürzer", "ohne Tabellen") is followed at once and entered
  under `Darstellung` (`roster.md`).
- Unanswered stays open. Never act on the recommendation because nobody answered.
  `feierabend` writes no wrap-up as long as a question is neither answered nor
  postponed.

**When does an old question count as answered?** Only if one of these was read, not
concluded: a message of the owner after it that decides it, an answered question in
the ledger, or the thing itself. A merge answers only whether to merge; it says
nothing about other questions in the same text.

## Questions from other threads

1. Take it over in the owner's language, as one question in the form above. Keep
   the meaning; add the thread as its source.
2. Tell the thread once, as the line `Asked` of the message form in `steering.md`:

   ```
   Asked: your question "<short>" is now with the owner as F-<n>. The answer comes
   from me. Please do not ask it again. Go on with everything that does not depend
   on it.
   ```

   `Done when` and the two sentences about the answer are left out here, because
   nothing is to be done.

   No message to a thread whose question card is open: it waits for the card. None
   to one that is already closed: the message would open it with nothing to do.
   None to one that refuses the word of an agent: its question becomes a
   `Handgriff`, and the owner answers there.

3. When the answer is there, send it with the number and the exact words. If the
   thread has a question card open, answer the card with `t3_pending_request`
   instead, so that it does not stay open. Three calls: `list` gives the
   `requestId`, `read` the questions with their `id` and option labels, `respond`
   takes `answers` as `{ "<question id>": "<option label>" }`. The thread goes on
   by itself. **Never answer a permission approval this way,** even if the call would
   accept it; only the owner grants one, in that thread. If the thread does not accept the answer from an agent, the question
   stays `beantwortet` (`steering.md`, "Refusals").
4. If the owner has answered in the thread directly (a `user_message` with
   `createdBy` = `user`; an answer from the captain has `agent`), copy the answer
   into the ledger and close the question. Do not ask again.

Questions of protected threads are not taken over. Show them with a link; the
owner answers there.

## Questions of a plan

`verteilen` asks in this order, each only if it applies. The two of step 1 are one dialog
before the plan. The questions about packages in step 4 are one dialog, at most four at a
time. The others stand alone.

| When | Question | Options |
|---|---|---|
| Step 1 | "Wie viele Threads dürfen hier gleichzeitig arbeiten? Wer nur noch auf seinen Merge wartet, zählt nicht mit." | two to four numbers |
| | "Ist dieses Projekt Team-Arbeit? Dann laufen Threads nur über Konten, die dafür zugelassen sind." | "Ja, Team-Arbeit" · "Nein, nur meine" |
| Step 2, above 30 issues | "Welcher Teil kommt heute zuerst?" | labels or milestones that occur |
| Step 4, before the start | "<login> hat #11 geschrieben. Soll das zum Auftrag gehören: <point>?" or "<login> möchte in einem Kommentar zu #8 auch: <point>. Soll das zum Auftrag gehören?", one per point | "Gehört dazu" · "Weglassen" |
| | "#8 und #11 berühren vermutlich denselben Bereich (<area>). Zusammen oder getrennt?", one per pair | "Getrennt lassen" · "Zusammenlegen" |
| | "Bei #10 und #13 fehlt, woran man das Ergebnis erkennt. Was soll damit passieren?", one for all that lack a checkable result | "Heute weglassen" · "Ich ergänze die Issues", for a single one "Ich ergänze das Issue" |
| Step 4, start | "Diese 5 Pakete starten: #3 mit #5, #8, #9, #11 und #12? 2 beginnen sofort, 3 warten." | "Alle starten" · "Etwas ändern" · "Nichts starten" |
| Step 4, a part without its predecessor | "#9 baut auf #8 auf. Soll #8 mit starten?" | "Beide starten" · "Beide weglassen" |
| Step 5, no attempt left | "#11 ließ sich nicht starten (<reason>). Wie weiter?" | "Heute später noch mal" · "Auf <label-b> starten", if allowed · "Herausnehmen" |
| Step 5, usage limit without another account, end known | "<account label> ist am Nutzungslimit, bis <time>. Wie weiter mit #11 und #12?" | "Warten, bis es wieder geht" · "Auf <label-b> starten", if allowed · "Herausnehmen" |
| Step 5, the same, end unknown | "<account label> ist am Nutzungslimit, das Ende ist nicht bekannt. Wie weiter mit #11 und #12?", only if another account is allowed (`verteilen.md`, "Usage limit") | "Auf <label-b> starten" · "Heute nicht starten" |
| When a thread refuses | "Der Thread für #8 lehnt ab: <reason>. Wie weiter?" | "Ich gebe es dort selbst frei" · "Thread schließen", and what its reason suggests |

- **A point by somebody else:** what it is and what follows from the answer is in
  `verteilen.md`, step 3, "Goal". The question gives the point in the captain's words, not
  as a quote. The description says what the package does without it. Recommend something
  only with a reason from the owner's own texts or the project.
- **Overlap:** the recommendation is to keep them apart, because it is only a suspicion
  and the order of merges still catches a real one. A reason in the texts for the
  opposite may turn it around.
- **Unclear:** if the owner writes what the result should be, the issue is plannable and
  gets a package before the start question. What of it goes into the `Ziel` is in
  `verteilen.md`, step 3, "Goal". "Ich ergänze die Issues" leaves them out for now; the next
  call reads them again. The captain never writes into an issue.
- **Start** is of the type `Freigabe`, and its question names every package by its
  issues. If there are too many for two sentences, name the number and refer to the list
  in the message right before it, which then names all of them, each with its goal. The
  description of "Alle starten" says when the others follow: "Die übrigen starten, sobald
  ein Platz frei ist. Wer nur noch auf seinen Merge wartet, belegt keinen."
- **"Etwas ändern"** opens one dialog with two questions: which package, and what.
  - Which: the packages by issue and short title. With more than four, the first three
    and "Ein anderes"; the owner can also write the number.
  - What: "Stärke" · "Rechner" · "Zusammenlegen oder teilen" · "Herausnehmen". Without a
    second allowed machine leave "Rechner" out.
  - Then, except for "Herausnehmen", one more question for the value: the other two
    strengths, the other machines, or the possible cuts and partners. If only one value
    is possible, take it without asking and name it in the answer.
  - These dialogs belong to the start question and get no number of their own. Copy the
    chosen labels into its `Antwort`. The start question that follows is a new one with a
    new number, because it is about another plan.
- No option "Morgen entscheiden" for all these but the last: a plan counts only today,
  and not to start is the answer for that. The question about a refusal belongs to a
  thread that exists, so it can wait like any other.
- **Refusal:** if the owner wants to release it there, it is a `Handgriff`: link and the
  sentence to copy stand in the message before the dialog (`steering.md`, "Refusals").
- Before offering **"Auf <label-b> starten"**, read and show quota and any ledger block
  for the accounts allowed on that machine (`verteilen.md`, "Usage limit").
- **"Heute später noch mal", "Warten, bis es wieder geht" and "Auf <label-b> starten"** each
  give the package one further attempt (`verteilen.md`, "Attempts"): the first in the next
  `einfangen` of the day, the second once the limit is over, the third at once.
