#!/usr/bin/env bash
# update-plugins.sh — bring every installed plugin of this marketplace up to date.
#
# Claude Code's own plugin auto-update runs in terminal sessions only. SDK
# sessions (T3 Code, `claude -p`) never run it (tested 2026-12-24, v2.1.353).
# This script closes that gap as a SessionStart hook, run from the marketplace
# clone, so it updates itself too. Setup: docs/deployment.md.
#
# It returns at once; the work goes on in its own process group, because a short
# `claude -p` run kills its hooks when it ends.
# A session that is already open keeps its version until /reload-plugins.

set -uo pipefail

MARKET="lars-cc-skills"
EVERY_MINUTES=30

# Services such as T3 Code may start sessions with a bare PATH.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

plugins="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins"
installed="$plugins/installed_plugins.json"
clone="$plugins/marketplaces/$MARKET"
stamp="$plugins/.$MARKET-update.ok"
log="$plugins/.$MARKET-update.log"
lock="$plugins/.$MARKET-update.lock"

update_all() {
  local head todo id scope project
  claude plugin marketplace update "$MARKET" || return 1
  head="$(git -C "$clone" rev-parse HEAD)" || return 1

  # The installed version is the first 12 characters of the marketplace commit.
  todo="$(jq -r --arg market "@$MARKET" --arg head "${head:0:12}" '
    .plugins | to_entries[] | select(.key | endswith($market)) | .key as $id
    | .value[] | select(.version != $head)
    | [$id, .scope, .projectPath // ""] | @tsv' "$installed")" || return 1

  local failed=0
  while IFS=$'\t' read -r id scope project; do
    [[ -n "$id" ]] || continue
    (cd "${project:-$HOME}" && claude plugin update "$id" --scope "$scope" < /dev/null) || failed=1
  done <<< "$todo"
  return "$failed"
}

run() {
  date
  if update_all; then touch "$stamp"; echo OK; else echo FAILED; fi
  rmdir "$lock" # no EXIT trap: macOS bash 3.2 does not run it in a background job
}

[[ -f "$installed" && -d "$clone" ]] || exit 0

# Printed text reaches the session as context, so a broken update gets noticed.
[[ "$(tail -n 1 "$log" 2>/dev/null)" == FAILED ]] &&
  echo "$MARKET: the last plugin update failed, see $log"

[[ -n "$(find "$stamp" -mmin "-$EVERY_MINUTES" 2>/dev/null)" ]] && exit 0

# A lock older than ten minutes belongs to a run that died.
find "$lock" -maxdepth 0 -mmin +10 -exec rmdir {} \; 2>/dev/null
mkdir "$lock" 2>/dev/null || exit 0

set -m # gives the background job its own process group
run > "$log" 2>&1 < /dev/null &
exit 0
