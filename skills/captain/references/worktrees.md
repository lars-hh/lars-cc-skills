# Worktree clean-up

Only `scripts/wt_sweep.py` removes worktrees. The captain decides nothing here: it
tells the script which threads are settled and which worktrees must stay, shows
the result and passes on the reasons. Never replace the script with
`git worktree remove`, `rm` or `git branch -d`. Git deletes ignored files such as
`.env` without a warning.

Contents: [When](#when) · [Steps on one machine](#steps-on-one-machine) ·
[Reading the output](#reading-the-output) · [What stays, stays](#what-stays-stays) ·
[Undo](#undo) · [On another machine](#on-another-machine) ·
[Limits to know](#limits-to-know)

## When

- Only in `feierabend`, and only after its threads have been settled.
- Not in `status` or `einfangen`.
- In a dry run of `feierabend`, only step 2 below and only on this machine: on
  another one a task would have to be started. The list then also holds the
  threads that would be settled.

## Steps on one machine

1. **Write two lists** for the threads of this machine, one absolute worktree path
   per line (`worktreePath` from `t3_thread_read`). They are temporary files
   outside the captain home and the project, in the temporary folder of the session
   if the host names one; delete them after step 5.
   - **Keep list:** the worktree of every thread that is not settled. That
     includes pinned, snoozed, parked and long-running threads and those on the
     night list, and this captain thread. Add the worktree of every closed thread that still has an open pull
     request (`openPullRequestCount` above 0), and those under `Nie anfassen` in the
     project file. It is needed because the script knows no threads: a worktree on
     neither list goes when its content is merged and it was idle for three days.
   - **Settled list:** the worktrees of **all** settled threads of the project, not
     only of those closed today or read in the inventory, without the paths of the
     keep list. They go without the idle time.

   The source of the settled list is T3 Code, not the ledger and not the inventory:

   ```
   t3_thread_list { environmentId, projectId, settled: true, limit: 100 }
   ```

   for every project id of this machine, page by page until `nextCursor` is null,
   without provider sub-agents. The list holds no paths; those come from
   `t3_thread_read { threadId, limit: 1, maxCharsPerItem: 1 }`. Only folders that
   still exist matter: `git worktree list` in the checkout names them. Read newest
   first and stop as soon as each of them has its thread. With many threads the
   reading agent does this and returns only `<threadId> | <worktreePath>`. A folder
   for which no thread was found goes on neither list. If reading breaks off, say how
   many folders have no thread: "2 Worktrees ohne Zuordnung".

   If the `worktreePath` of an unsettled thread could not be read, the keep list has
   a gap. Then stop after the dry run and report the machine as "nicht
   aufgeräumt". A thread without a worktree is no gap.

   A path whose folder is already gone does no harm. The script names such paths
   in the error output; look there for typing errors in the keep list.
2. **Dry run**, always first. Pass every checkout of the project on this machine:
   the paths under `Pfad zum Repo` in the ledger header. `<script>` is the path of
   the script exactly as `SKILL.md` writes it, with its quotes:

   ```sh
   python3 <script> --repo <checkout> --settled-threads <file> --keep-worktrees <file> --purge-older-than 30 --json
   ```

   It changes nothing except the remote-tracking refs, because it runs `git fetch`.

3. **Show it**: how many would go, how many stay, the reasons, and which old trash
   folders would be deleted for good.
4. **Act**: the same command with `--apply`. The script judges everything again,
   so the result can differ from step 2.
5. **Report** from the second output, not from the first.

Never point `--repo` at another project, and do not use `--root` in a captain
run: writing commands act on one project.

## Reading the output

`--json` prints a list with one object per worktree.

| `action` | Meaning |
|---|---|
| `remove` | Finished. With `--apply`: moved to the trash folder named in `trash` |
| `prune` | The folder was already gone, for example removed by T3 Code itself. Only Git's own entry is cleared; nothing can be set aside any more |
| `keep` | Stays, with the complete reason |
| `purge` | An old trash folder of this script, not a worktree |

`applied: true` marks what was really done. An entry without it did not happen,
with one exception: if it has a `trash` path, the folder was moved and only the
git entry could not be cleared. The reason says so.

| Exit code | Meaning |
|---|---|
| 0 | Done |
| 1 | An action failed, see the reason of the entry; every entry with `applied: true` holds. If no entry says so, only the purge failed: the error output says "trash folder not readable, nothing purged" |
| 2 | Wrong call, a path that is no repository, or a list that cannot be read. Nothing was done, and there is no JSON |
| 3 | Platform or Git version not supported. Report the machine as not cleaned |

The trash is not readable on macOS as long as the app that runs the captain may
not list the Trash (Full Disk Access). Moving into it and restoring from it still
work. Report "alte Papierkorb-Einträge nicht geprüft" and go on; changing that
permission is up to the owner.

## What stays, stays

Report every kept worktree of a settled thread with its reason. Never work around
a reason: do not delete the files that block it, do not unlock, do not stop the
process, do not lower `--min-idle-days`, do not add an unsettled thread to the
settled list, do not take one off the keep list. If something has to happen first,
the owning thread does it, or it becomes a question to the owner.

"deferred" is no problem: the limit of 50 per run is reached, the next run
continues.

## Undo

```sh
python3 <script> --restore <trash entry>
```

This recreates the worktree at its old path on its branch and copies the ignored
files back that were set aside. Caches and build output are not copied; until
the purge they are in `checkout/` inside the trash entry. Branches are never
deleted, so a branch can be checked out again even after the purge. The files
that were set aside are gone then. Exit code 1 means that nothing was restored or
that single files were skipped; the output names them. 2 means that the path is no
trash entry of this script.

On macOS the trash folder is in the normal Trash. Emptying the Trash ends the
undo early.

## On another machine

The script works on the machine it runs on. For a linked machine, start a child
task there with `delegate_task`, using the `environmentId` and that machine's own
`projectId`. Model and `providerInstanceId`: the role `Threads lesen` from the
roster is enough, because the task only runs one command and returns its output;
looked up with `orchestrator_capabilities { environmentId }`. Conditions: the link
is `reachable` with `full-access`, and the instance belongs to an account that is allowed for
this project (`roster.md`, "Accounts"). Without one that machine is not cleaned; say so.

The task contains both lists for that machine in full, because a file from here
does not exist there: the task writes them into temporary files of its own and
deletes them at the end. It also contains the arguments of the command, asks for
the unchanged JSON output and the exit code, and forbids any other clean-up. It
says to load the skill `captain` there only to learn where its
`scripts/wt_sweep.py` lies, because the path is another one on that machine, and
to follow none of its commands. If the skill is missing there, the task reports
that and does nothing. It names who sends it and the owner's exact words
(`steering.md`, "The message"). Do the dry run and the real run as two separate tasks.

```
delegate_task {
  title, task, mode: "async", clientRequestId,
  target: { environmentId, projectId, providerInstanceId, model }
}
```

T3 Code wakes the captain when the task has ended; do not ask before that. Then
`task_status { taskId }` holds the result. After reading it, settle its thread: it
belongs to the project and would otherwise count as open.

**If the task refuses** because the order comes from an agent, that is its right and
the end of it for this run. Settle its thread and report one line: "<label> nicht
aufgeräumt, dort musst du selbst das Go geben." No second task, no other wording, no
other way onto that machine, and no question: nothing is waiting for it. The worktrees
stay, which does no harm, and the end of the day is not held up.

A machine that is not reachable, has no installed skill, or answers with exit
code 3 is reported as not cleaned. Windows is one such case.

## Limits to know

- Ignored files are set aside up to 20 MB and 500 files per worktree. Above that the
  worktree stays ("too much to set aside"). Nothing is ever deleted to get below it.
- T3 Code can remove worktrees after a merge on its own. It may be faster than
  this script, and then ignored files are neither set aside nor in the trash.
- Only processes of the same user are visible, and only by their working
  directory. An editor that merely has files open does not count.
- A squash merge whose lines were changed again in the default branch can only
  be proven through the merged pull request. Without `gh` or `glab` signed in,
  such a worktree stays.
