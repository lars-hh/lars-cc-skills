---
name: full-send
version: 1.2.0
license: MIT
description: "Finishes a coding task without supervision and merges it: everything full-stop does, up to the same gate, then the merge. It stops and asks if the merge would go live by itself. Use it when the owner says 'full send' (dictation also writes 'fullsend' or 'full-send'), also as the closing words of a task or for a pull request that full-stop has already made ready, or says it in other words: 'mach das fertig und merge es'. NOT when the owner wants to merge themselves (full-stop), NOT for several pull requests or threads at once (captain). Needs the skills full-stop and second-look."
argument-hint: "[<task>]"
allowed-tools: Read, Glob, Grep, Skill(full-stop:full-stop), Skill(go-live:go-live), Skill(sign-off:sign-off), Bash(gh pr view:*), Bash(gh pr checks:*), Bash(gh run list:*), Bash(gh run view:*), Bash(gh workflow list:*), Bash(glab mr view:*), Bash(glab ci status:*), mcp__t3-code__pull_request_read, mcp__t3-code__pull_request_merge, mcp__t3-code__watch_pull_request, mcp__t3-code__unwatch_pull_request, mcp__t3-code__t3_thread_organize
---

# Full send

Load the skill `full-stop` (in Claude Code `full-stop:full-stop`) and follow it. All of
its rules hold here too, except its ban on merging. Without it, stop and say that it is
missing; do not rebuild its steps from memory, it also brings in the review by `second-look`.

"Full send" also allows the merge of the one pull request of this task, once the gate
in step 7 of `full-stop` is passed. It allows nothing else on top: no way around a
required check or approval, no other pull request, nothing that goes live.

The owner's latest word counts. "Full stop", "stop" or an objection takes the permission
to merge back at once: turn off auto-merge, leave the merge queue. A bare "stop" halts
all work. After an objection merge only when the owner has agreed to the result or says
"full send" again; until then the run ends at the gate.

## 1. Find out early what a merge sets off

Do this in step 1 of `full-stop`, while the owner is still there. Look at what runs
after a push to the default branch: workflow files, deploy settings, the instructions
of the repository, a live check or rollout in `.compass/CAPTAIN.md`.

| After the merge | Then |
|---|---|
| Shown: nothing reaches users until a person starts the rollout | Merge at the end |
| It goes live by itself: deploy, release, published package, a page on the web | Tell the owner now and ask whether it may go live. Without a clear yes the run ends at the gate |
| It cannot be shown | Treat it like going live |

Finding no deploy workflow shows nothing. The deploy may live elsewhere: a hosting
service, a server that pulls the branch, an updater for images. Look for positive
evidence, such as the described rollout, or the deployments and checks on earlier merge
commits. If users install or pull straight from the default branch, a merge goes live.
A repository whose content nobody runs or installs has no rollout; say why that is so.

If the owner's own words already named it ("full send, das darf live gehen"), that is
the yes. A yes covers this one pull request and this run.

The same applies if others decide about merges here, for example because the
repository requires an approval by a person or its instructions name who merges. Then
the run ends at the gate, and the report says who has to act.

## 2. Merge

If `full-stop` made the pull request ready earlier, do not start over. Do section 1 now,
including its question, check that the goal still fits, go through step 7 again and
continue here.

In step 6 of `full-stop` call `watch_pull_request` with `until: "merged"`, because this
run acts on it itself. When the gate is passed and the merge is allowed, do not end the
watch or report yet; both come after section 3.

If the merge sets a rollout off and the owner has said yes to that, load the skill `go-live`
(`go-live:go-live`) and do its steps 1 to 3 first: the copy, the way back, the test. This merge is
then its step 4. If they end with "Nicht ausgerollt", do not merge; the run ends at the gate with
that report. If the skill is missing, it ends at the gate too.

If this pull request, or one that it bundles, closes an issue by a closing word (`Closes #12`), load
the skill `sign-off` (`sign-off:sign-off`) for that issue now, because the merge closes it by itself.
If a criterion is not met, the run ends at the gate; if one could only not be checked, the issue
names none or the skill is missing, turn the closing word into `Refs` in each of these pull
requests and go on.

Right before the merge read the gate again and note the head commit. If `sign-off` looked at an
earlier one, do it again for this one. If the change itself
touches workflows, deploy settings or anything else that decides what a merge sets off,
do section 1 again for the finished change; without a yes the run ends at the gate.

Merge exactly that commit with the method the repository uses:

- T3 Code: `pull_request_merge` with `expectedHeadSha`, without `auto`
- `gh pr merge <number> --match-head-commit <sha>` plus `--squash`, `--merge` or
  `--rebase`; never `--admin` or `--auto`. While required checks are still open, `gh`
  turns on auto-merge instead of merging.
- `glab mr merge <number> --sha <sha> --auto-merge=false --yes`. Auto-merge is on by
  default there.

If the head has moved, somebody pushed. Do not merge; go back to step 7. If the
repository has a merge queue, join it only for this commit and stay until the forge
reports the merge.

## 3. Check that it has arrived

Merged is what the forge says, not what the command printed: state and merge commit.

If the merge set a rollout off with the owner's yes, go on with step 5 of `go-live` as soon as that
rollout has ended, also if checks are red. If it fails, its step 6 decides; if the project's way
back is a merged revert, this one revert is allowed. Its report takes the place of this one.

Then wait for the checks of the default branch on that commit, with a command that ends
by itself such as `gh run watch <id>` or `glab ci status --wait --branch <default branch>`; the watch on the pull
request does not cover them. If nothing is configured to run there, say so and go on. If
they turn red because of this change, say so at once and prepare the fix or the revert as a
new pull request, but do not merge it: "full send" is used up.

If the owner's words also cover a rollout that starts by hand ("mergen und ausrollen"), go on with
`go-live` (`go-live:go-live`) and let its report take the place of this one. Without that skill,
name the rollout as the next step.

If the issue of this pull request is still open and no rollout has to follow, load `sign-off` for
it now. If one has to follow, the sign-off comes after it, in `go-live`.

Report as in `full-stop`, with **Gemergt** in front, the merge commit, and what
happens next, for example that a rollout is still open. If nothing is left to do or to
ask, end the watch and settle the thread in T3 Code as the last call.
