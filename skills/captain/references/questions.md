# Questions to the owner

The owner should be able to answer on a phone, without opening a thread, and
should never read the same question twice.

Contents: [Is it a question for the owner?](#is-it-a-question-for-the-owner) ·
[Numbers](#numbers) · [Form](#form) · [Reading the answer](#reading-the-answer) ·
[Questions from other threads](#questions-from-other-threads)

## Is it a question for the owner?

First, in this order:

1. **Look it up:** ledger (`Feste Entscheidungen`, answered questions), project
   file and the places it names under `Nachschlagen`, the repository's own
   documents, the thread itself. Machines, checks and operations are often
   described there and not in the code. "Cause unknown" is only allowed together
   with where you looked.
2. **Is it on the list already,** from this or another thread? Then add the source
   and ask nothing.
3. **Can the owner know it from where they are?** Never ask them to observe a
   machine they are not sitting at. Read it yourself, or have a thread on that
   machine read it.

Then decide:

| Kind | Who decides |
|---|---|
| Routine: order of work, retry, which test, whether a check may be repeated, wording inside agreed scope | the captain, and it notes the decision in the run log |
| Taste, visible behaviour, money, scope, go-live, anything irreversible, contradicting decisions | the owner |
| Something only a person can do: sign in, press a button on a device | the owner, type `Handgriff` |

## Numbers

- Fixed ids `F-1`, `F-2` … per project, taken from the ledger and never reused.
  Format and push order are in `ledger.md`: the number is pushed before the
  question is shown.
- `status` and dry runs write nothing, so they cannot give out a number. They
  mark a new question with `neu` in place of the number.
- Before adding a question, search the whole list, open and answered. An answered
  one is not asked again. The same question from two threads is one question with
  two source threads.

## Form

One full statement, once:

```
F-<n>  <question in one sentence>?
A) <choice> · B) <choice>
Empfehlung: <letter>, weil <reason>
```

- Two to four choices in their natural order. The recommendation stands after
  them, always with its reason in the same line. "Empfehlung: ja" alone is
  incomplete.
- One sentence of context if the question cannot be understood without it. No
  jargon the owner has to look up.
- A thread that asked is linked.
- An approval question names every step it covers, with links, and each pull
  request by number.

Questions go as text into the chat of the captain thread. Not into an inbox, and
not into a second channel: the owner may be on a phone, and an answer must land
where the question stands.

**At most three are shown at a time.** First what blocks the most work, then
go-live, then the rest. The others are in the ledger: "2 weitere im Merkzettel".
They are shown in full when a place becomes free. Note in the run log which
number was shown ("F-4 gezeigt"), so a later thread knows it.

**After that only the number:** "offen: F-1, F-3". No repetition, no reminder with
the text, not in the wrap-up either. Two exceptions: the owner asks what `F-1`
was, or the captain role has moved to a new thread where the text was never shown.

## Reading the answer

- "F-1 A", "1: ja", "beide wie empfohlen" are fine. If only one question is open,
  an answer without a number belongs to it. Otherwise ask which one is meant.
- An answer with a condition or a new question is no approval (`approvals.md`).
- Record the exact words, then act. A decision that stays valid goes into
  `Feste Entscheidungen` as well.
- "F-3 morgen" or "park den Rest" is an answer too: the question stays open and is
  postponed (`feierabend.md`, step 1).
- Unanswered stays open. Never act on the recommendation because nobody answered.
  `feierabend` writes no wrap-up as long as a question is neither answered nor
  postponed.

## Questions from other threads

1. Take it over in the owner's language, as one question in the form above. Keep
   the meaning; add the thread as its source.
2. Tell the thread once, as the line `Asked` of the message form in `steering.md`:

   ```
   Asked: your question "<short>" is now with the owner as F-<n>. The answer comes
   from me. Please do not ask it again. Go on with everything that does not depend
   on it.
   ```

   `Done when` is left out here, because nothing is to be done.

   No message to a thread whose question card is open: it waits for the card. None
   to one that is already closed: the message would open it with nothing to do.
   None to one that refuses the word of an agent: its question becomes a
   `Handgriff`, and the owner answers there.

3. When the answer is there, send it with the number and the exact words. If the
   thread has a question card open, answer the card with `t3_pending_request`
   instead, so that it does not stay open. Three calls: `list` gives the
   `requestId`, `read` the questions with their `id` and option labels, `respond`
   takes `answers` as `{ "<question id>": "<option label>" }`. The thread goes on
   by itself. A
   permission approval cannot be answered this way; the owner does that in the
   thread. If the thread does not accept the answer from an agent, the question
   stays `beantwortet` (`steering.md`, "Refusals").
4. If the owner has answered in the thread directly (a `user_message` with
   `createdBy` = `user`; an answer from the captain has `agent`), copy the answer
   into the ledger and close the question. Do not ask again.

Questions of protected threads are not taken over. Show them with a link; the
owner answers there.
