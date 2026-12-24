# Where the record of a session is

**Claude Code:** `<config folder>/projects/<folder>/<session id>.jsonl`

- The config folder is `$CLAUDE_CONFIG_DIR` or `~/.claude`. `<folder>` is the folder in which
  the session was started, with every character that is not a letter or digit as `-`. Sessions
  often change their folder later, for example into a worktree; that does not move the record.
- The id of this session is in `$CLAUDE_CODE_SESSION_ID`.
- Subagents have records of their own under `<folder>/<session id>/subagents/`, some deeper.
- A summary does not start a new file: what was said before it stands above it.
- `scripts/timeline.sh <record>` in the folder of this skill turns megabytes into one line per
  event. The first column is the line in the record; read a single one in full with
  `sed -n '<line>p' <record> | jq .`.
  If the result is still long, read what came from the owner and the errors first
  (`| grep -E $'\t(USER|ERROR)\t|\tresult\t(Your questions have been answered|The user answered)'`),
  then the stretches around them.
- `USER` is what came in as a message of the owner, also what they wrote while the agent was
  working. Reports of the host about threads and pull requests can look the same
  ("The thread you launched…", "Delegated task…", "Update on pull request…"); they are not the
  owner. In the record of a subagent `USER` is the agent that started it.
- What the owner answered in a question dialog is a `result` ("Your questions have been
  answered…"), a call they refused is an `ERROR` ("The user doesn't want to proceed…"). Read
  these in full; the answer often stands behind the cut.

**T3 Code:** `t3_thread_read` with `view: "activity"`; the default shows only messages. Find
the id with `t3_thread_list`.

**Codex:** `~/.codex/sessions/<year>/<month>/<day>/`, older ones in
`~/.codex/archived_sessions/`. `timeline.sh` cannot read these and prints nothing; use `jq`.
The first line (`session_meta`) names the id and the folder.

**Threads and tasks that the session delegated** have records of their own, often in another
folder or with another agent. Read those where the trouble was, not only what they reported
back.

Times are UTC. Give them to the owner in local time.
