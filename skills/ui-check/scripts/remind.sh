#!/usr/bin/env bash
# Hook. Notes when a file that users see was changed, and holds back once if the work is about to
# be committed or called finished without the skill ui-check: the commit or the answer, whichever
# comes first. Then it stays quiet for two hours in this session, also if the skill was not
# loaded. If anything is missing or fails, everything goes through.

exec 2>/dev/null

input=$(cat)
case $input in
  *'"Stop"'* | *git*commit* | *ui-check* | *.css* | *.scss* | *.less* | *.sass* | *.htm* | *.tsx* | *.jsx* | *.vue* | *.svelte* | *.astro* | *.swift* | *.erb* | *.hbs* | *.twig* | *.blade.php* | *.jinja* | *.j2*) ;;
  *) exit 0 ;;
esac
command -v jq >/dev/null 2>&1 || exit 0

field() { jq -r "$1 // empty" <<<"$input"; }
session=$(field .session_id | tr -cd 'A-Za-z0-9-')
[ -n "$session" ] || exit 0
dir="${TMPDIR:-/tmp}/ui-check-$(id -u)"
changed="$dir/$session.changed" quiet="$dir/$session.quiet"
is_quiet() { [ -n "$(find "$quiet" -mmin -120)" ]; }
calm() { mkdir -p "$dir" && : >"$quiet" && rm -f "$changed"; find "$dir" -type f -mtime +7 -delete; }

visible() { # <file>: do users see it?
  case $1 in
    *.test.* | *.spec.* | *.stories.* | *.d.ts | */node_modules/* | */dist/* | */build/* | */.claude/skills/* | */.claude/commands/*) return 1 ;;
    *.css | *.scss | *.less | *.sass | *.tsx | *.jsx | *.vue | *.svelte | *.astro | *.erb | *.hbs | *.twig | *.blade.php | *.jinja | *.jinja2 | *.j2) ;;
    *.html | *.htm) ;;
    *.swift) grep -q 'import SwiftUI\|import UIKit' "$1" || return 1 ;;
    *) return 1 ;;
  esac
  local root
  root=$(git -C "$(dirname "$1")" rev-parse --show-toplevel) || return 1 # a throwaway page is no app
  [ ! -d "$root/.obsidian" ] # nor is a report in a vault of notes
}

# Files changed by a shell command are not noticed when it happens. So look at what lies uncommitted
# in the repository here and was changed after a point in time.
lies_here() { # <find test: -mmin -120 | -newer file>
  local root file
  root=$(git rev-parse --show-toplevel) || return 1
  while IFS= read -r file; do
    if [ -n "$(find "$root/$file" "$@")" ] && visible "$root/$file"; then return 0; fi
  done < <(cd "$root" && { git -c core.quotePath=false diff --name-only HEAD; git -c core.quotePath=false ls-files --others --exclude-standard; } | head -200)
  return 1
}

reason="Visible files were changed, and the skill ui-check:ui-check has not been loaded: nobody has looked at the result yet. Load it and look at the changed views in pictures of the running app, next to a page that was there before. If the change cannot be seen by users, or you have already opened pictures of the finished state at phone and desktop width, go on and say so in one line. This comes once and is no refusal: the same call goes through next time."

case $(field .hook_event_name) in
  PostToolUse)
    case $(field .tool_name) in
      Skill) case $(field .tool_input.skill) in ui-check | *:ui-check) calm ;; esac ;;
      *) is_quiet || { file=$(field .tool_input.file_path); visible "$file" && mkdir -p "$dir" && : >"$changed"; } ;;
    esac ;;
  PreToolUse)
    is_quiet && exit 0
    grep -qE '(^|[;&|(]|[[:space:]])git([[:space:]]+-[^[:space:]]+([[:space:]]+[^-][^[:space:]]*)?)*[[:space:]]+commit([[:space:]]|$)' <<<"$(field .tool_input.command)" || exit 0
    if [ ! -e "$changed" ]; then
      where=$(sed -nE 's/^[[:space:]]*cd[[:space:]]+"?([^"&;|]*[^"&;|[:space:]])"?[[:space:]]*(&&|;).*/\1/p' <<<"$(field .tool_input.command)" | head -1)
      cd "$(field .cwd)" && { [ -z "$where" ] || cd "${where/#\~/$HOME}"; } || exit 0
      lies_here -mmin -120 || exit 0
    fi
    calm
    jq -n --arg r "$reason" '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $r}}' ;;
  Stop)
    [ "$(field .stop_hook_active)" != true ] && ! is_quiet || exit 0
    if [ ! -e "$changed" ]; then
      since=$(head -30 "$(field .transcript_path)" | jq -r 'select(.timestamp) | .timestamp' | head -1)
      mkdir -p "$dir" && [ -n "$since" ] && touch -d "${since%.*}Z" "$dir/$session.since" || exit 0
      cd "$(field .cwd)" && lies_here -newer "$dir/$session.since" || exit 0
    fi
    calm
    jq -n --arg r "$reason" '{decision: "block", reason: $r}' ;;
esac
exit 0
