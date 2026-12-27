#!/usr/bin/env bash
# PreToolUse hook. Holds back the first change to a text for agents (a skill, a command,
# CLAUDE.md, AGENTS.md, a rule) and names the skill to load. Holds back once per session
# and agent, then never again, also if the skill was not loaded. If anything is missing
# or fails, the call goes through. `.claude/foundations/` is a folder some owners use for the
# long version of their rules.

exec 2>/dev/null

input=$(cat)

# Cheap look first: this runs on every shell command.
case $input in
  *SKILL.md* | *CLAUDE.md* | *CLAUDE.local.md* | *AGENTS.md* | *writing-for-agents* | \
  */commands/* | */agents/* | */rules/* | */skills/* | *.claude/foundations/* | \
  *'\\commands\\'* | *'\\agents\\'* | *'\\rules\\'* | *'\\skills\\'* | *'\\foundations\\'*) ;; # Windows, as JSON writes it
  *) exit 0 ;;
esac
command -v jq >/dev/null 2>&1 || exit 0

field() { jq -r "$1 // empty" <<<"$input"; }
tool=$(field .tool_name)
session=$(field .session_id)
[ -n "$session" ] || exit 0

dir="${TMPDIR:-/tmp}/writing-for-agents-$(id -u)"
seen="$dir/$(printf '%s-%s' "$session" "$(field .agent_id)" | tr -cd 'A-Za-z0-9-')"

case $tool in
  Skill)
    case $(field .tool_input.skill) in
      writing-for-agents | *:writing-for-agents) mkdir -p "$dir" && : >>"$seen" ;;
    esac
    exit 0 ;;
  Edit | Write)
    file=$(field .tool_input.file_path)
    [[ $file != [A-Za-z]:\\* ]] || file=${file//\\//} # Windows
    case $file in
      */SKILL.md | */CLAUDE.md | */CLAUDE.local.md | */AGENTS.md) ;;
      */commands/*.md | */agents/*.md | */rules/*.md | */skills/*.md | */.claude/foundations/*.md) ;;
      *) exit 0 ;;
    esac ;;
  Bash)
    # Only commands that visibly write such a file. Reading one stays free.
    file='((SKILL|CLAUDE|CLAUDE\.local|AGENTS)\.md|\.claude/(rules|commands|agents|skills|foundations)/[^"'\'';|&<>]*\.md)($|[^[:alnum:]._-])'
    name="(\"([^\"[:space:]][^\"]*)?|'([^'[:space:]][^']*)?|[^[:space:]\"';|&<>]*)$file"
    grep -qE "(^|[^-=])>[|]?[[:space:]]*$name|tee( -a)?[[:space:]]+$name|(sed|perl)([[:space:]]+-[^[:space:]]+)*[[:space:]]+-([a-zA-Z0-9]*i|-in-place)([^;|&\"']|\"[^\"]*\"|'[^']*')*[[:space:]]$name" \
      <<<"$(field .tool_input.command)" || exit 0 ;;
  *) exit 0 ;;
esac

[ -e "$seen" ] && exit 0
mkdir -p "$dir" && : >>"$seen" || exit 0
find "$dir" -type f -mtime +7 -delete

jq -n '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny",
  permissionDecisionReason: "This looks like a text for agents. If it is one and you have not loaded the skill writing-for-agents:writing-for-agents yet, load it first and apply it to the change. Then make the change. This is no refusal and comes only once per session: the same call goes through next time. Other calls from the same message may already have gone through, so check before you repeat them. If the skill is not available, go on without it."}}'
