---
name: ui-check
version: 1.0.0
license: MIT
description: "Looks at a user interface the way its owner would, in pictures of the running app, next to the pages around it and at phone width, and repairs what does not fit before anybody else sees it. Load it by yourself whenever you have built or changed something visible (a page, dialog, menu, component, style, a text in it), before you call it done, commit it or show it. Also when the owner says 'schau dir die Oberfläche an', 'das sieht komisch aus', 'passt nicht zum Rest', 'zu viel Text', 'wie sieht das am Handy aus', 'prüf die ganze App auf UX', 'hast du dir das angesehen?'. NOT for recordings and screenshots the owner sends (video-qa), NOT for inventing a new look or a mockup, NOT for changes nobody can see."
argument-hint: "[<page, component or whole app>] [nur schauen]"
allowed-tools: Read, Glob, Grep, Bash(node ${CLAUDE_SKILL_DIR}/scripts/look.mjs *), Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git show:*), Bash(git grep:*), Bash(git remote -v), Bash(gh issue list:*), Bash(gh issue view:*), Bash(gh issue create:*), Bash(gh label list:*)
---

# UI check

The owner opens the page and sees in two seconds that it does not fit. You see the code, where
everything looks right. So look at what they look at, before they do.

**A finding needs a picture you have opened or a number the script has measured.** Reading the
styles does not count.

## Which kind of run

| Situation | Then |
|---|---|
| You have changed something visible, whatever the task was | **Own change:** only the views it touches. Repair what your change did, now, as part of the task |
| "schau dir X an", "das sieht komisch aus" | **One view:** look, repair if the words ask for it, otherwise report |
| "prüf die ganze App", "UX-Test" | **Whole app:** every view. Nothing is repaired: clear defects become issues at once, taste a list to choose from |
| "nur schauen", "leg nichts an" | Report only |

A changed text or colour needs one picture at each width, not the whole list below. If a change
to a shared component or style is yours, take two other pages that use it as well.

In an own change leave alone what was wrong before, unless it is in the way. Name it in one line.

## 1. Know the measure

- **The rules of the project,** if there are any: style guide, design guideline, the instruction
  file, the shared components and variables. They decide.
- **The neighbours:** one or two pages of the same app that the owner is content with, best those
  that show the same kind of thing. Without rules they are the measure.

If there is no guide and much does not fit together, propose one in the report, with the values
that are used most today. Do not write it into the project unasked.

## 2. Look

Start the app with test data in a hidden browser, not in the owner's window. Do not press anything
that sends, deletes or changes real data. Behind a login use a test account: `npx playwright open
--save-storage=<file> <url>` keeps the session if somebody can sign in, otherwise create it with
the test data. The file holds a session: outside the repository, deleted at the end.

```bash
node ${CLAUDE_SKILL_DIR}/scripts/look.mjs <folder> <url>... [--widths 390,1280] [--dark] [--click <selector>] [--fill <selector>=<text>] [--at <selector>] [--state <login.json>] [--webkit]
```

Give it the views **and the neighbours** in one call, `--dark` if the app has a dark look. It
takes the pictures, measures what they hide easily (controls that cannot be reached or are
covered, cut text, touch areas, contrast, names, focus, raw values) and counts how many looks the
buttons have. The folder lies outside the repository.

Run it again with the view as the first page

- with `--click` and `--fill` for every menu, dialog and opened part you changed; there it looks
  different most often. Use once what you have built: type into the search, send the form, look at
  what comes back. The steps run again for each width and with `--dark`, so for anything that
  saves or sends give one width and leave `--dark` out,
- with `--at <selector>` for a change further down. A picture ends after two screens, and the
  script says so.

**Open the pictures it names at the end:** `side-by-side-<width>.png`, one for each width, holds all
pages next to each other, light and dark; `controls.png` shows each look of a button once. The
numbers do not see that something is ugly. For a detail open the single picture. After a repair
open them again.

A native app for iPhone: pictures from the simulator, only if the change touches it. The script does not work there, the
list below does.

If nothing can be started here, say so and what you would need. Do not report from the code.

## 3. Check, in this order

1. **Does it belong to the rest?** Hold the picture next to the neighbour's: heading, margins,
   surfaces, buttons, fields, menus, dialogs, the same thing with the same word. A look in the
   list of buttons that only your page has is wrong until proven otherwise.
2. **Is there too much?** Compare the number of words with the neighbour. Delete a sentence and see
   whether anything is missing: explanations of what one can see, the same figure twice, a
   heading above a heading. Also lines that break for one word, and large empty areas.
3. **Does the first screen show what one came for,** with one action that stands out?
4. **On the phone:** can every control be seen and reached, also the last one above a fixed bar?
   Is anything beside the screen? A table that scrolls sideways may do so only if one sees it.
5. **With the worst real data:** the longest name, a one-letter one, a missing value, no entry,
   exactly one, very many, a large amount. Take the longest value the data or the database allow,
   not `aaaaaa`. Change the test data or the answer of the interface, never the markup.
6. **When it is not ready:** loading, empty, failed. Empty says what to do next.
7. **Without a mouse:** every control has a name and shows its focus; dialogs close with Escape.

Sort: **a clear defect** breaks a rule of the project, cannot be reached or read, shows wrong
or raw values, or differs from all neighbours without a reason. **The rest is taste** or an idea, also a page
that is missing or a better word: that goes on the list and never into an issue.

## 4. Repair and look again

Own change: repair the defects at their cause, with the parts the project already has instead of
new styles. Then take the same pictures again and open them; a repair at 390 px often breaks 1280.
After three rounds stop and say what is still open. Taste you decide yourself if it is small and
fits the neighbours; otherwise ask, and without an answer leave it and name it under "offen".

Whole app: look through the open issues first (`--limit 1000`), then create one issue per cause,
by the rules of the repository: view and width, what the user cannot do or what does not fit,
`file:line`, how one sees that it is repaired. No names, amounts or other real data in it. Pictures stay here; say where.

## The answer

Own change: this line stands in the report of the task, always. It names what you opened, so that
the owner knows what they need not look at. What you did not open is under "offen".

```
**Angesehen:** <views> bei <widths>, hell/dunkel, neben <neighbour> · <states: leer, lange Namen, Menü offen> · repariert: <what> · offen: <what, or what was not looked at>
```

One view or the whole app, in the language of the owner, with the most telling pictures (at most
three, `controls.png` if the buttons are the problem):

```
**<N Fehler, M Geschmacksfragen>:** <app>, <n> Ansichten bei <widths>
**Fehler** <angelegt als | repariert>
- <view> · <what the user meets> · <file:line>
**Zur Auswahl**
1. <taste, or a style guide with its first values>
**Gut:** <what should stay as it is>
**Nicht angesehen:** <views, states, a real phone>
**Nächster Schritt:** <one>
```
