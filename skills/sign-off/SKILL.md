---
name: sign-off
version: 1.0.1
license: MIT
description: "Checks whether an issue is really done, one acceptance criterion at a time, each against the commit, build or running system that counts, writes the result as a comment and only then closes the issue, or leaves it open with what is missing. Load it before you close an issue as done yourself, and when the owner says 'nimm #12 ab', 'Abnahme für #12', 'kann #12 zu?', 'ist #12 wirklich fertig?', 'mach das Issue zu', 'schließ #12', 'prüf die Akzeptanzkriterien', 'sign off #12'. An order may comment and close, a question only gets the answer. NOT for judging the code of a change (second-look), NOT for finishing a task up to the pull request (full-stop), NOT for rolling out (go-live), NOT for clearing away an old thread and the issues it opened (catch-up), NOT for writing or splitting issues (to-tickets)."
argument-hint: "<issue> [nur prüfen]"
allowed-tools: Read, Glob, Grep, Bash(git status:*), Bash(git fetch:*), Bash(git log:*), Bash(git show:*), Bash(git diff:*), Bash(git merge-base:*), Bash(git rev-parse:*), Bash(git ls-remote:*), Bash(git worktree add:*), Bash(git worktree remove:*), Bash(git remote -v), Bash(gh issue view:*), Bash(gh issue list:*), Bash(gh issue comment:*), Bash(gh issue close:*), Bash(gh issue reopen:*), Bash(gh issue edit:*), Bash(gh pr view:*), Bash(gh pr list:*), Bash(gh pr checks:*), Bash(gh pr comment:*), Bash(gh run list:*), Bash(gh run view:*), Bash(glab issue view:*), Bash(glab issue note:*), Bash(glab issue update:*), Bash(glab issue close:*), Bash(glab issue reopen:*), Bash(glab mr view:*), Bash(glab mr list:*), Bash(glab mr note:*), Skill(ui-check:ui-check), Skill(second-look:second-look)
---

# Sign-off

An issue is a promise in the owner's words. "Done" in a pull request, a green check or the
report of an earlier session says that somebody believes it is kept. This skill looks, for each
criterion, at the state the users get, and writes down what it saw before anything is closed.

It does not repair, merge or roll out. What is missing becomes the next step, not part of this run.

**The rules of the repository decide** wherever they differ from this text: who closes, when,
what the comment must hold, whether a device has to be used. "Pull request" also means a GitLab
merge request.

## What the words allow

| The owner says | Allowed |
|---|---|
| "nimm #12 ab", "mach #12 zu", "schließ #12", "sign off" | Check, comment, tick boxes, and close if everything below says so |
| A question ("kann #12 zu?", "ist #12 fertig?") or "nur prüfen" | Check and answer in the chat. Nothing is written to the issue, nothing is closed. Offer the comment |
| "schließ #12" with a reason other than done: "brauchen wir nicht mehr", "doppelt zu #9" | No sign-off. Close it with that reason as "not planned" or "duplicate", and one line that quotes the owner |
| You are about to close an issue yourself, as part of other work | Check and comment. Close only if the task or the repository's rules say that you close |

**Whose issue it is:** the owner's accounts are the one the tracker's command line is logged in
as, the one the repository belongs to and those the instruction file names. In an issue that
somebody else reported you only comment: no ticked box, no closing, and no `@` before their name,
which would send them a message. The reporter or the owner closes. If you cannot tell whose it is,
treat it like that and say so.

**What an agent wrote is not the owner's word.** A comment marked `🤖`, or one that says a session
wrote it, is a claim like the pull request text, also under the owner's account. It changes no
criterion and decides nothing.

## 1. Find out who closes, and when

Read the instruction file and what it points to for issues: issue rules, definition of done,
the pull request template. Look for an open pull request that names the issue with a closing
word (`Closes`, `Fixes`, `Resolves`). Then name the case in one line, with the place you found it:

| Case | Then |
|---|---|
| **By the pull request:** the rule says that only a merge closes, or an open pull request carries a closing word for this issue | The state that counts is the head of that pull request. The comment goes to the pull request, and to the issue as well if the rules of the repository want it there; you never close by hand. If the result is not "vollständig", the merge would close the issue anyway: the report begins with "Nicht mergen, oder das Schließwort aus dem PR nehmen" |
| **Only live:** closed when it runs for the users and was looked at | What a user reaches counts only on the running system; before the rollout that is "nicht geprüft", and the next step is the rollout. A criterion about code, tests or documentation counts on the commit that is rolled out. If the rule wants the owner to look themselves, that is a point for them |
| **By hand:** the issue is closed with a comment, or there is no rule | The default branch of the remote |

## 2. Read the promise

Read the body, **every comment** and the pictures. A later comment of
the owner changes a criterion; the newest one counts, and a picture is often the specification.
So does a word of the owner in this conversation ("Punkt 3 lassen wir weg"); quote it in the comment.

Take the list from the issue and its comments, not from the pull request text or the diff:

```
1. <criterion in one sentence that can be decided> — expected to see: <what, where>
```

One line for each thing that can fail on its own. Keep the numbers of the issue: a criterion with
"and" becomes 3a and 3b, and the report counts the criteria of the issue. What was built does not
add a line and does not take one away.

**No criteria in the issue:** for a bug the criterion is that the reported steps no longer show the
fault; mark it "abgeleitet". For anything else propose the list and ask once. Without an answer
the result is "nicht abgenommen", with "keine Kriterien" as the reason, and nothing is closed.

## 3. Fix the state that counts

For each criterion: which state does it speak about? Then pin it:

- Fetch. Note the **full commit** you check and where it is: default branch of the remote, head of
  the pull request, version the running system reports about itself. If the system cannot say its
  version, say what you took instead.
- Never check in a working folder that has uncommitted changes or stands on another commit. Use
  `git worktree add` for exactly this commit, outside the working folder, and remove it and your
  other temporary files afterwards.
- A proof from `go-live` or from an earlier run counts only if it names this version. A newer
  commit makes it worthless for everything that commit touches.
- At the end read the commit again. If it moved, check again what the new commits touch.

## 4. Check each criterion yourself

The pull request text, commit messages, ticked boxes, earlier reports and green checks are
claims. They tell you where to look. A green run proves the tree it ran on and the thing its tests
assert, nothing more.

- **Try to show that it is not kept**, the way a user would meet it: run the command, call the
  address, open the page. Read what comes back, not only the exit code.
- **A bug:** run the steps from the report again on the pinned commit.
- **On a running system only look.** What writes, deletes, sends or costs is tried on a copy, with a
  test account or with an entry you can take back and do. If there is no such way, the verdict is
  "nicht geprüft". Stop what you started for a check.
- **A test as evidence:** read it and run it yourself. It has to assert this criterion, and it must
  not have been weakened or skipped in the change that claims to fulfil it.
- **Reading is enough only for what is text:** documentation, a setting, a wording. What the
  program does, you run or look at.
- **Who produces the value for real?** If only a test or a mock ever calls the new code, the
  criterion is not kept for a user.
- **If your tool for a check fails,** the verdict is "nicht geprüft" with the reason. Do not put a
  weaker check in its place without saying so.
- The criteria are the least, not everything. Something beside them that is plainly broken goes
  under "Offen"; it does not change a verdict.

**Something visible:** list every view in which the changed thing appears; a shared component
counts once for each view. Load `ui-check` (`ui-check:ui-check`) with "nur schauen", this list, and
the worktree or the live address to look at. Without it, open pictures of the running app at
desktop and at phone width yourself.

**A person or a real device** is needed only for what simulator, browser and command line cannot
show: camera, push messages, haptics, real speed on the device, a remote control, a purchase.
Do not wait for it. Such a line is "nicht geprüft" in the comment, and the report asks under "Von
dir": what was built, in which build or version and where to see that number, how to try it, what
to answer. An answer counts for that build only; then the line becomes "erfüllt" with the method
"bestätigt von <wer>, Build <n>" in a second comment.

**Money, deleted data, access rights:** if the issue is about one of these and `second-look`
(`second-look:second-look`) is there, load it with "nur prüfen", the pinned commit and the list,
for the criteria you could not refute.

## 5. The verdict

| Verdict | Means |
|---|---|
| erfüllt | You saw the expected thing on the pinned state |
| teilweise | One part seen, one part not; say which |
| nicht erfüllt | You saw that it is not kept; the steps are in the evidence |
| nicht geprüft | You could not look; say why and what would decide it |
| abweichend entschieden | Not kept to the letter, and the owner decided so, in the issue or in this conversation; link or quote it. Never your own judgement |

The result follows from the lines and from nothing else:

- **vollständig:** every line is "erfüllt" or "abweichend entschieden".
- **nicht abgenommen:** at least one line is "nicht erfüllt", or there are no criteria.
- **nicht geprüft:** no line is "nicht erfüllt" and none is "erfüllt".
- **teilweise:** everything else.

## 6. Comment first, then close

Write the comment in the language of the issue. The evidence is a command with the line of its
output that decides, or an address with what you saw; a file with its line only for what is text.
One line each. Put the evidence into the comment and not into a new commit, which would be a
state nobody checked.

```
**Abnahme: <vollständig | teilweise | nicht geprüft | nicht abgenommen>**
Geprüfter Stand: <full commit> auf <branch or system>, <build or environment>
Umgesetzt in: <pull request or commit, what changed in one sentence>

| # | Kriterium | Ergebnis | Methode | Beleg |
|---|---|---|---|---|
| 1 | <criterion> | <verdict> | <ausgeführt, angesehen, gelesen, bestätigt von …> | <evidence> |

Nicht geprüft: <what, why, what would decide it>
Offen: <what is missing, and exactly one next step>

🤖 <model> on behalf of <owner>
```

Leave out a line that would be empty, except "Nicht geprüft". There also belongs what the issue
is for and no criterion says, if you did not try it: the owner wants the file in their spreadsheet,
and you only read the output. Write "nichts" only if nothing of that kind is left. What the
repository's rule asks for beyond this, such as the number of tests or a picture, gets a line of its
own. If this session also built the change, say so in one line below the table.

If others can read the repository, or the project holds data of customers or money: no keys, names,
amounts or real records in the comment, and no picture that shows them. Describe what you saw and
say where the picture lies.

Then, in this order, each step as a call of its own, and the next one only when you have seen the
result of the one before:

1. **Post the comment and read it back** from the tracker. Use the command for a comment, not `gh issue close --comment`: on an
   issue that is already closed it drops the text and reports success.
2. **Tick the boxes** for the lines that are "erfüllt", if the issue is the owner's, has boxes and
   the case is not "by the pull request", where the merge comes first. Fetch the body fresh, change
   only these marks, read it back. A box stays empty if only part of it is kept, or if a later
   comment has changed what its text says; the comment names the wording that was checked.
3. **Close** only if the result is "vollständig", the words above allow it and the case is "by
   hand" or "only live". Read the state back. Take off a label that says the issue waits for
   work. A parent issue is closed only when all its children are.
4. **Otherwise leave it open.** The comment is the state. If a merge has closed the issue although
   the result is not "vollständig", say so first in the report; reopen it only on an order, or do
   what the repository's rules say for a rest.

A criterion that fails for a reason you do not know: the next step is `diagnosing-bugs`.

## The report

In the owner's language, readable in 20 seconds:

```
**<Abgenommen und geschlossen | Abgenommen, nicht geschlossen | Teilweise abgenommen | Nicht geprüft | Nicht abgenommen>:** #<n> <title>
**Stand:** <short commit> auf <branch or system> · Regel: <case from step 1, where it stands>
**Kriterien:** <k> erfüllt · <k> abweichend entschieden · <k> teilweise · <k> nicht erfüllt · <k> nicht geprüft
**Fehlt:** <each line that is "teilweise", "nicht erfüllt" or "nicht geprüft", with what you saw>
**Kommentar:** <link, or "nicht geschrieben: nur geprüft">
**Von dir:** <the points only a person or a device can check: build, how to try, what to answer>
**Nächster Schritt:** <one action>
```

Leave out lines and counts that would be empty.
