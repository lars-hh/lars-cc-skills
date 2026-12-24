#!/usr/bin/env bash
# update-plugins.sh — bring every installed plugin of this marketplace up to date.
#
# Claude Code's own plugin auto-update runs in terminal sessions only. SDK
# sessions (T3 Code, `claude -p`) never run it (tested 2026-12-24, v2.1.353).
# This script closes that gap as an async SessionStart hook, run from the
# marketplace clone, so it updates itself too. Setup: docs/deployment.md.
#
# A session that is already open keeps its version until /reload-plugins.

set -uo pipefail

MARKET="lars-cc-skills"
EVERY_MINUTES=30

# Services such as T3 Code may start sessions with a bare PATH.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

plugins="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins"
installed="$plugins/installed_plugins.json"
clone="$plugins/marketplaces/$MARKET"
stamp="$plugins/.$MARKET-update"

[[ -f "$installed" && -d "$clone" ]] || exit 0

# shortcut: the stamp is throttle and lock in one; two sessions starting in the
# same instant can both pass. Take a real lock if that ever causes trouble.
[[ -n "$(find "$stamp" -mmin "-$EVERY_MINUTES" 2>/dev/null)" ]] && exit 0
date > "$stamp"
exec >> "$stamp" 2>&1

for tool in claude jq git; do
  command -v "$tool" > /dev/null || { echo "ERROR: $tool not found"; exit 1; }
done

claude plugin marketplace update "$MARKET" < /dev/null || exit 1
head="$(git -C "$clone" rev-parse HEAD)" || exit 1

# The installed version is the first 12 characters of the marketplace commit.
failed=0
while IFS=$'\t' read -r id scope project; do
  (cd "${project:-$HOME}" && claude plugin update "$id" --scope "$scope" < /dev/null) || failed=1
done < <(jq -r --arg market "@$MARKET" --arg head "${head:0:12}" '
  .plugins | to_entries[] | select(.key | endswith($market)) | .key as $id
  | .value[] | select(.version != $head)
  | [$id, .scope, .projectPath // ""] | @tsv' "$installed")

exit "$failed"
