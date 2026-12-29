---
name: sign-off
version: 1.0.0
license: MIT
description: "Checks whether an issue is really done, one acceptance criterion at a time, each against the commit, build or running system that counts, writes the result as a comment and only then closes the issue, or leaves it open with what is missing. Load it before you close an issue as done or call it done, and when the owner says 'nimm #12 ab', 'Abnahme für #12', 'kann #12 zu?', 'ist #12 wirklich fertig?', 'mach das Issue zu', 'schließ #12', 'prüf die Akzeptanzkriterien', 'sign off #12'. An order may comment and close, a question only gets the answer. NOT for judging the code of a change (second-look), NOT for finishing a task up to the pull request (full-stop), NOT for rolling out (go-live), NOT for clearing away an old thread and the issues it opened (catch-up), NOT for writing or splitting issues (to-tickets)."
argument-hint: "<issue> [nur prüfen]"
allowed-tools: Read, Glob, Grep, Bash(git status:*), Bash(git fetch:*), Bash(git log:*), Bash(git show:*), Bash(git diff:*), Bash(git merge-base:*), Bash(git rev-parse:*), Bash(git ls-remote:*), Bash(git worktree add:*), Bash(git worktree remove:*), Bash(git remote -v), Bash(gh issue view:*), Bash(gh issue list:*), Bash(gh issue comment:*), Bash(gh issue close:*), Bash(gh issue edit:*), Bash(gh pr view:*), Bash(gh pr list:*), Bash(gh pr checks:*), Bash(gh pr comment:*), Bash(gh run list:*), Bash(gh run view:*), Bash(glab issue view:*), Bash(glab issue note:*), Bash(glab issue close:*), Bash(glab mr view:*), Bash(glab mr list:*), Bash(glab mr note:*), Skill(ui-check:ui-check), Skill(second-look:second-look)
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
| You are about to close an issue yourself, as part of other work | Check and comment. Close only if the task or the repository's rules say that you close |

An issue that somebody other than the owner or an agent of theirs reported is never closed by
you: comment and name it, the reporter or the owner closes.

## 1. Find out who closes, and when

Read the instruction file and what it points to for issues: issue rules, definition of done,
the pull request template. Then name the case in one line, with the place you found it:

| Case | Then |
|---|---|
| **By hand:** the issue is closed with a comment | The whole run below |
| **By the pull request:** only a merge with `Closes #N` closes it | The sign-off happens before the merge, the comment goes to the pull request, you never close by hand. After the merge only what could not be seen before gets one more line in the issue |
| **Only live:** closed when it runs for the users and was looked at | A criterion counts only on the running system. Not rolled out yet means "nicht geprüft" and the next step is the rollout |
| No rule | By hand, on the default branch of the remote |

## 2. Read the promise

Read the body, **every comment**, the pictures and the linked pull requests. A later comment of
the owner changes a criterion; the newest one counts, and a picture is often the specification.

Before you look at the diff or the pull request text, write the list down:

```
1. <criterion in one sentence that can be decided> — expected to see: <what, where>
```

One line for each thing that can fail on its own; a criterion with "and" becomes two lines. Writing
the expectation first keeps the list from following what was built.

**No criteria in the issue:** for a bug the criterion is that the reported steps no longer show the
fault; mark it "abgeleitet". For anything else propose the list and ask once. Without an answer
the result is "Nicht abgenommen: keine Kriterien", and nothing is closed.

## 3. Fix the state that counts

For each criterion: which state does it speak about? The code on the default branch, a build, or
the system the users reach. Then pin it:

- Fetch. Note the **full commit** you check and where it is: default branch of the remote, head of
  the pull request, version the running system reports about itself.
- Never check in a working folder that has uncommitted changes or stands on another commit. Use
  `git worktree add` for exactly this commit, outside the working folder, and remove it afterwards.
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
- **A test as evidence:** read it. It has to assert this criterion, and it must not have been
  weakened or skipped in the change that claims to fulfil it.
- **Who produces the value for real?** If only a test or a mock ever calls the new code, the
  criterion is not kept for a user.
- **If your tool for a check fails,** the verdict is "nicht geprüft" with the reason. Do not put a
  weaker check in its place without saying so.
- The criteria are the least, not everything. Something beside them that is plainly broken goes
  under "Offen"; it does not change a verdict.

**Something visible:** list every view in which the changed thing appears; a shared component
counts once for each view. Load `ui-check` (`ui-check:ui-check`) with "nur schauen" for this list.
Without it, open pictures of the running app at desktop and at phone width yourself.

**A person or a real device** is needed only for what simulator, browser and command line cannot
show: camera, push messages, haptics, real speed on the device, a remote control, a purchase.
Collect these points and ask once, at the end, after all the rest is checked: what was built, how
to try it, what to answer. A criterion the owner confirms gets the method "bestätigt von <wer>".
Without an answer it is "nicht geprüft" and the issue stays open.

**Money, deleted data, access rights:** if the issue is about one of these and `second-look`
(`second-look:second-look`) is there, have it check the criteria you could not refute.

## 5. The verdict

| Verdict | Means |
|---|---|
| erfüllt | You saw the expected thing on the pinned state |
| teilweise | One part seen, one part not; say which |
| nicht erfüllt | You saw that it is not kept; the steps are in the evidence |
| nicht geprüft | You could not look; say why and what would decide it |
| abweichend entschieden | Not kept to the letter, and the owner decided so in writing; link the place. Never your own judgement |

The result follows from the lines and from nothing else:

- **vollständig:** every line is "erfüllt" or "abweichend entschieden".
- **nicht abgenommen:** at least one line is "nicht erfüllt".
- **teilweise:** everything else.

## 6. Comment first, then close

Write the comment in the language of the issue. The evidence is a command with the line of its
output that decides, an address with what you saw, or a file with its line; one line each. Put the
evidence into the comment and not into a new commit, which would be a state nobody checked.

```
**Abnahme: <vollständig | teilweise | nicht abgenommen>**
Geprüfter Stand: <full commit> auf <branch or system>, <build or environment>

| # | Kriterium | Ergebnis | Methode | Beleg |
|---|---|---|---|---|
| 1 | <criterion> | <verdict> | <ausgeführt, angesehen, gelesen, bestätigt von …> | <evidence> |

Nicht geprüft: <what, why, what would decide it>
Offen: <what is missing, and exactly one next step>
```

Leave out a line that would be empty, except "Nicht geprüft": write "nichts" there. If this session
also built the change, say so in one line below the table.

If others can read the repository, or the project holds data of customers or money: no keys, names,
amounts or real records in the comment, and no picture that shows them. Describe what you saw and
say where the picture lies.

Then, in this order:

1. **Post the comment and read it back** from the tracker. Use the command for a comment, not
   `gh issue close --comment`: on an issue that is already closed it drops the text and reports
   success.
2. **Tick the boxes** in the issue for the lines that are "erfüllt", if it has boxes: fetch the
   body fresh, change only these marks, read it back. All others stay empty.
3. **Close** only if the result is "vollständig", the words above allow it and the case is "by
   hand" or "only live". Read the state back. Take off a label that says the issue waits for
   work. A parent issue is closed only when all its children are.
4. **Otherwise leave it open.** The comment is the state. If the issue was closed by a merge
   although a line is "nicht erfüllt", say so first in the report; reopen it only on an order,
   or do what the repository's rules say for a rest.

A criterion that fails for a reason you do not know: the next step is `diagnosing-bugs`.

## The report

In the owner's language, readable in 20 seconds:

```
**<Abgenommen und geschlossen | Abgenommen, nicht geschlossen | Teilweise abgenommen | Nicht abgenommen>:** #<n> <title>
**Stand:** <short commit> auf <branch or system> · Regel: <case from step 1, where it stands>
**Kriterien:** <k> erfüllt · <k> teilweise · <k> nicht erfüllt · <k> nicht geprüft
**Fehlt:** <each line that is not "erfüllt", with what you saw>
**Kommentar:** <link, or "nicht geschrieben: nur geprüft">
**Von dir:** <the points only a person or a device can check, with how to try them>
**Nächster Schritt:** <one action>
```

Leave out lines that would be empty.
