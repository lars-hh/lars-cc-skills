#!/usr/bin/env bash
# Hook. Holds back once if visible files were changed in this turn and the work is about to be
# committed or called finished without the skill ui-check: the commit or the answer, whichever
# comes first. Then it stays quiet for two hours in this session, also if the skill was not
# loaded. If anything is missing or fails, everything goes through.

exec 2>/dev/null

input=$(cat)
case $input in
  *'"Stop"'* | *'"UserPromptSubmit"'* | *git*commit* | *ui-check* | *.css* | *.scss* | *.less* | *.sass* | *.htm* | *.tsx* | *.jsx* | *.vue* | *.svelte* | *.astro* | *.swift* | *.erb* | *.hbs* | *.twig* | *.blade.php* | *.jinja* | *.j2*) ;;
  *) exit 0 ;;
esac
command -v jq >/dev/null 2>&1 || exit 0

field() { jq -r "$1 // empty" <<<"$input"; }
session=$(field .session_id | tr -cd 'A-Za-z0-9-')
[ -n "$session" ] || exit 0
dir="${TMPDIR:-/tmp}/ui-check-$(id -u)"
changed="$dir/$session.changed" # the repositories in which a visible file was edited
quiet="$dir/$session.quiet"     # when it last spoke, or the skill was loaded
turn="$dir/$session.turn"       # when the owner last said something
mkdir -p "$dir" || exit 0
is_quiet() { [ -n "$(find "$quiet" -mmin -120)" ]; }
calm() { : >"$quiet"; : >"$turn"; rm -f "$changed"; find "$dir" -type f -mtime +7 -delete; [ -n "$(find "$quiet" -mmin -1)" ]; }

kinds='\.(css|scss|less|sass|tsx|jsx|vue|svelte|astro|erb|hbs|twig|jinja2?|j2|html?|swift)$|\.blade\.php$'
others='\.(test|spec|stories)\.|\.d\.ts$|(^|/)(node_modules|dist|build)/|\.claude/(skills|commands)/'
visible() { # <file>: do users see it?
  grep -qE "$kinds" <<<"$1" && ! grep -qE "$others" <<<"$1" || return 1
  case $1 in *.swift) grep -q 'import SwiftUI\|import UIKit' "$1" || return 1 ;; esac
}
app_of() { # <folder>: the repository it lies in. A throwaway page is no app, nor a report in a vault of notes
  local root
  root=$(git -C "$1" rev-parse --show-toplevel) && [ ! -d "$root/.obsidian" ] && echo "$root"
}
lies_in() { # <repository>: a visible file, not committed and changed in this turn, by whatever command
  local file
  [ -e "$turn" ] || return 1
  while IFS= read -r file; do
    if [ -n "$(find "$1/$file" -newer "$turn")" ] && visible "$1/$file"; then return 0; fi
  done < <(cd "$1" && {
    if git rev-parse -q --verify HEAD >/dev/null; then git -c core.quotePath=false diff --name-only HEAD; else git -c core.quotePath=false diff --cached --name-only; fi
    git -c core.quotePath=false ls-files --others --exclude-standard
  } | grep -E "$kinds" | grep -vE "$others" | head -200)
  return 1
}

# Walks through a shell command: goes into the folders it goes into, and stops at "git commit".
# Here-documents and quoted text are data and may talk about a commit without making one.
commits() { # <command>
  local line word to words i
  while IFS= read -r line; do
    IFS=$'\002' read -ra words <<<"$line"
    i=0
    while [[ ${words[i]:-} =~ ^[A-Za-z_][A-Za-z_0-9]*= ]]; do i=$((i + 1)); done
    case ${words[i]:-} in
      cd) to=${words[i + 1]:-$HOME}; cd "${to/#\~/$HOME}" || : ;; # a folder that cannot be read from the text: stay
      git)
        to=.
        while word=${words[i += 1]:-}; [[ $word == -* ]]; do
          case $word in -C) to=${words[i += 1]:-.} ;; -c) i=$((i + 1)) ;; esac
        done
        [ "$word" = commit ] && { cd "${to/#\~/$HOME}" || :; return 0; } ;;
    esac
  done < <(awk '
    end != "" { t = $0; sub(/^\t+/, "", t); if (t == end) end = ""; next }
    { print }
    match($0, /<<-?[ ]*["\047]?[A-Za-z_][A-Za-z_0-9]*/) && $0 !~ /<<</ { end = substr($0, RSTART, RLENGTH); gsub(/[^A-Za-z_0-9]/, "", end) }
  ' <<<"$1" | awk '
    function word() { if (has) { line = line (n++ ? "\002" : "") w }; w = ""; has = 0 }
    function done() { word(); if (n) print line; line = ""; n = 0 }
    { text = text $0 "\n" }
    END {
      for (i = 1; i <= length(text); i++) {
        c = substr(text, i, 1)
        if (q != "") { if (c == q) q = ""; else if (c == "\\" && q == "\"") { i++; w = w substr(text, i, 1) } else w = w (c == "\n" ? " " : c) }
        else if (c == "\"" || c == "\047") { q = c; has = 1 }
        else if (c == "\\") { i++; if (substr(text, i, 1) != "\n") { w = w substr(text, i, 1); has = 1 } }
        else if (c ~ /[ \t]/) word()
        else if (c ~ /[;&|()\n]/) done()
        else { w = w c; has = 1 }
      }
      done()
    }')
  return 1
}

reason="Visible files were changed, and nobody seems to have looked at the result yet. Load the skill ui-check:ui-check and look at the changed views in pictures of the running app, next to a page that was there before. The skill brings its own hidden browser, so a browser tool you may not use is no obstacle. If users cannot see the change, if it is not yours, or if you have already opened pictures of the finished state at phone and desktop width, go on and say so in one line. This comes once and is no refusal"

case $(field .hook_event_name) in
  UserPromptSubmit) : >"$turn" ;;
  PostToolUse)
    case $(field .tool_name) in
      Skill) case $(field .tool_input.skill) in ui-check | *:ui-check) calm ;; esac ;;
      *)
        file=$(field .tool_input.file_path)
        [[ $file != [A-Za-z]:\\* ]] || file=${file//\\//} # Windows
        is_quiet || { visible "$file" && root=$(app_of "$(dirname "$file")") && echo "$root" >>"$changed"; } ;;
    esac ;;
  PreToolUse)
    is_quiet && exit 0
    cd "$(field .cwd)" && commits "$(field .tool_input.command)" || exit 0
    root=$(app_of .) || exit 0
    git_dir=$(git rev-parse --absolute-git-dir)
    [ ! -e "$git_dir/MERGE_HEAD" ] && [ ! -d "$git_dir/rebase-merge" ] && [ ! -d "$git_dir/rebase-apply" ] || exit 0
    grep -qxF "$root" "$changed" || lies_in "$root" || exit 0
    calm || exit 0
    jq -n --arg r "$reason: the same call goes through next time." '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $r}}' ;;
  Stop)
    [ "$(field .stop_hook_active)" != true ] && ! is_quiet || exit 0
    [ -s "$changed" ] || { cd "$(field .cwd)" && root=$(app_of .) && lies_in "$root"; } || exit 0
    calm || exit 0
    jq -n --arg r "$reason. Afterwards give your answer once more in full, the owner reads the last one." '{decision: "block", reason: $r}' ;;
esac
exit 0
