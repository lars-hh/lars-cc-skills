#!/usr/bin/env bash
# Checks remind.sh with made-up calls. Needs git and jq.
set -uo pipefail
hook=$(cd "$(dirname "$0")" && pwd)/remind.sh
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export TMPDIR=$T/t
mkdir -p "$T/t" "$T/app/.claude/worktrees/a" "$T/vault/.obsidian"; git -C "$T/app" init -q; git -C "$T/vault" init -q
echo 'import SwiftUI' >"$T/app/A.swift"; echo 'import Foundation' >"$T/app/B.swift"
git -C "$T/app" add -A; git -C "$T/app" -c user.name=t -c user.email=t@example.com commit -qm start
failed=0 s=
jq -nc --arg t "$(date -u +%Y-%m-%dT%H:%M:%S.000Z)" '{type:"user",timestamp:$t}' >"$T/new.jsonl"
echo '{"type":"user","timestamp":"2020-01-01T00:00:00.000Z"}' >"$T/old.jsonl"; transcript=$T/new.jsonl
ev() { jq -nc --arg p "$transcript" --arg s "$s" --arg e "$1" --arg t "${2:-}" --arg f "${3:-}" --arg c "${4:-}" --arg d "$T/app" '{session_id:$s,cwd:$d,transcript_path:$p,hook_event_name:$e,tool_name:$t,tool_input:{file_path:$f,command:$c,skill:$c}}' | bash "$hook" | jq -r '.decision // .hookSpecificOutput.permissionDecision'; }
is() { if [ "$2" = "$3" ]; then echo "ok    $1"; else echo "WRONG $1: '$2' instead of '$3'"; failed=1; fi; }
edit() { s=s$RANDOM$RANDOM; ev PostToolUse Edit "$2"; is "answer after $1" "$(ev Stop)" "$3"; }
edit css "$T/app/x.css" block; edit tsx "$T/app/x.tsx" block; edit "a worktree" "$T/app/.claude/worktrees/a/x.tsx" block
edit SwiftUI "$T/app/A.swift" block; edit html "$T/app/x.html" block
edit "a test" "$T/app/x.test.tsx" ""; edit markdown "$T/app/x.md" ""; edit "other Swift" "$T/app/B.swift" ""
edit "a report in a vault" "$T/vault/r.html" ""; edit "a throwaway page" "$T/x.html" ""
s=commit; ev PostToolUse Write "$T/app/x.css"
is "git log is no commit" "$(ev PreToolUse Bash '' 'git log --grep commit')" ""
is "commit" "$(ev PreToolUse Bash '' 'cd x && git add -A && git commit -m "x"')" deny
is "quiet afterwards" "$(ev PreToolUse Bash '' 'git commit -m x')$(ev Stop)" ""
ev PostToolUse Write "$T/app/y.css"; is "quiet for two hours" "$(ev Stop)" ""
touch -t 202001010000 "$T/t/ui-check-$(id -u)/commit.quiet"; ev PostToolUse Write "$T/app/y.css"; is "again later" "$(ev Stop)" block
s=skill; ev PostToolUse Write "$T/app/x.css"; ev PostToolUse Skill '' ui-check:ui-check; is "skill loaded" "$(ev Stop)" ""
s=shell; is "nothing visible to commit" "$(ev PreToolUse Bash '' 'git commit -am x')" ""
echo 'a{}' >"$T/app/neu ä.css"; is "changed by a shell command" "$(ev PreToolUse Bash '' 'git add -A && git commit -m x')" deny
s=since; transcript=$T/old.jsonl; is "changed by a shell command, no commit" "$(ev Stop)" block; is "quiet after that" "$(ev Stop)" ""
s=before; sleep 1; jq -nc --arg t "$(date -u -d '+1 hour' +%Y-%m-%dT%H:%M:%S.000Z 2>/dev/null || date -u -v+1H +%Y-%m-%dT%H:%M:%S.000Z)" '{type:"user",timestamp:$t}' >"$T/new.jsonl"; transcript=$T/new.jsonl
is "changed before the session" "$(ev Stop)" ""
exit $failed
