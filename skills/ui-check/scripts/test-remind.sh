#!/usr/bin/env bash
# Checks remind.sh with made-up calls. Needs git and jq.
set -uo pipefail
hook=$(cd "$(dirname "$0")" && pwd)/remind.sh
T=$(mktemp -d) || exit 1; T=$(cd "$T" && pwd -P) || exit 1; trap 'chmod -R u+w "$T"; rm -rf "$T"' EXIT; export TMPDIR=$T/t
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.com
new() { mkdir -p "$1"; git -C "$1" init -q -b main; echo a >"$1/a.txt"; git -C "$1" add -A; git -C "$1" commit -qm start; }
mkdir "$T/t"; new "$T/app"; new "$T/app two"; new "$T/vault"; mkdir "$T/vault/.obsidian" "$T/app/sub"
echo 'import SwiftUI' >"$T/app/A.swift"; echo 'import Foundation' >"$T/app/B.swift"; git -C "$T/app" add -A; git -C "$T/app" commit -qm swift
failed=0 s='' cwd=$T/app
ev() { jq -nc --arg s "$s" --arg e "$1" --arg t "${2:-}" --arg f "${3:-}" --arg c "${4:-}" --arg d "$cwd" '{session_id:$s,cwd:$d,hook_event_name:$e,tool_name:$t,tool_input:{file_path:$f,command:$c,skill:$c}}' | bash "$hook" | jq -r '.decision // .hookSpecificOutput.permissionDecision'; }
is() { if [ "$2" = "$3" ]; then echo "ok    $1"; else echo "WRONG $1: '$2' instead of '$3'"; failed=1; fi; }
start() { s=s$RANDOM$RANDOM; ev UserPromptSubmit; sleep 1; } # a new session, the owner has just said something
clean() { for r in "$T/app" "$T/app two"; do git -C "$r" reset -q --hard; git -C "$r" clean -fdq; done; }
bash_() { ev PreToolUse Bash '' "$1"; }

edit() { start; ev PostToolUse Edit "$2"; is "answer after $1" "$(ev Stop)" "$3"; }
edit css "$T/app/x.css" block; edit tsx "$T/app/x.tsx" block; edit SwiftUI "$T/app/A.swift" block; edit html "$T/app/x.html" block
edit "a test" "$T/app/x.test.tsx" ""; edit markdown "$T/app/x.md" ""; edit "other Swift" "$T/app/B.swift" ""
edit "a report in a vault" "$T/vault/r.html" ""; edit "a throwaway page" "$T/x.html" ""

start; ev PostToolUse Write "$T/app/x.css"
is "git log is no commit" "$(bash_ 'git log --grep commit')" ""
is "text about a commit" "$(bash_ 'gh issue create --title x --body "run git commit later"')$(bash_ "grep -rn 'please; git commit' .")" ""
is "text of several lines" "$(bash_ $'gh pr create --body "How to use:\ngit commit -m foo\ndone"')$(bash_ $'cat > n.md <<EOF\ngit commit -m foo\nEOF')" ""
is "a commit elsewhere" "$(bash_ "git -C \"$T/app two\" commit -qm x")" ""
is "commit" "$(bash_ 'git add -A && git commit -m "x"')" deny
is "quiet afterwards" "$(bash_ 'git commit -m x')$(ev Stop)" ""
ev PostToolUse Write "$T/app/y.css"; is "quiet for two hours" "$(ev Stop)" ""
touch -t 202001010000 "$T/t/ui-check-$(id -u)/$s.quiet"; is "later, nothing new" "$(ev Stop)" ""
ev PostToolUse Write "$T/app/y.css"; is "later, a new change" "$(ev Stop)" block
start; ev PostToolUse Write "$T/app/x.css"; ev PostToolUse Skill '' ui-check:ui-check; is "skill loaded" "$(ev Stop)" ""

start; echo 'a{}' >"$T/app/neu ä.css"; is "by a shell command, answer" "$(ev Stop)" block; is "and then quiet" "$(ev Stop)" ""; clean
for c in 'git add -A && git commit -m x' "cd $T/app"$'\n''git add -A'$'\n''git commit -m x' "git -C $T/app commit -am x" "cd '$T/app' && git commit -m x" \
  'cd sub && npm run build; cd .. && git commit -am x' 'git commit -am x && cd / && ls' 'git commit -am "fix: git -C /nope handled"' 'R=$(pwd); cd "$R" && git commit -am x' $'cat > n.md <<EOF\ntext\nEOF\ngit commit -am x' 'A=1 git commit --amend --no-edit'; do
  start; [[ $c == *"$T"* ]] && cwd=$T || cwd=$T/app; mkdir -p "$T/app/sub"
  for i in $(seq 250); do : >"$T/app/f$i.txt"; done; echo 'a{}' >"$T/app/z.css"; is "by a shell command: ${c//$'\n'/ / }" "$(bash_ "$c")" deny; clean
done
cwd=$T/app
echo 'a{}' >"$T/app/owner.css"; sleep 1; start; is "the owner's change from before" "$(ev Stop)$(bash_ 'git commit -m x a.txt')" ""; clean
git -C "$T/app" switch -qc side; echo 'a{}' >"$T/app/m.css"; git -C "$T/app" add -A; git -C "$T/app" commit -qm side; git -C "$T/app" switch -q main; start; git -C "$T/app" merge -q --no-ff --no-commit side >/dev/null 2>&1
is "a merge" "$(bash_ 'git commit --no-edit')" ""; git -C "$T/app" merge --abort
mkdir "$T/none"; git -C "$T/none" init -q; start; cwd=$T/none; echo 'a{}' >"$T/none/x.css"; git -C "$T/none" add -A; is "a repository without a commit" "$(bash_ 'git commit -m x')" deny; cwd=$T/app
start; ev PostToolUse Write "$T/app/x.css"; ev PostToolUse Skill '' ui-check:ui-check; echo 'a{}' >"$T/app/x.css"; touch -t 202001010000 "$T/app/x.css" "$T/t/ui-check-$(id -u)/$s.quiet"
is "hours later in the same turn, nothing new" "$(ev Stop)$(bash_ 'git commit -am x')" ""; clean
start; is "answer without a change" "$(ev Stop)" ""
start; ev PostToolUse Write "$T/app/x.css"; chmod a-w "$T/t/ui-check-$(id -u)"; rm -f "$T/t/ui-check-$(id -u)/$s.quiet"
[ "$(id -u)" = 0 ] || is "nothing can be noted down" "$(bash_ 'git commit -m x')$(TMPDIR=/nonexistent bash_ 'git commit -m x')" ""
exit $failed
