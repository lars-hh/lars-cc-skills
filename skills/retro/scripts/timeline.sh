#!/usr/bin/env bash
# Shortens a Claude Code session record to one line per event: line number, UTC time, who, text.
# Usage: timeline.sh <record.jsonl> [characters per event, default 300]
set -euo pipefail
[ -r "${1:-}" ] || { echo "usage: timeline.sh <record.jsonl> [characters]" >&2; exit 2; }
jq -Rr --argjson n "${2:-300}" '
  def flat: if type == "array" then map(.text? // "[\(.type)]") | join(" ") else . end;
  input_line_number as $line
  | fromjson? // empty | objects
  | . as $o
  | def row($who; $text):
      ($text | if type == "string" then . else tojson end | gsub("\\s+"; " ")) as $t
      | select($t != "")
      | "\($line)\t\(($o.timestamp // "")[0:19])\t\($who)\t\($t[0:$n])";
    if .type == "attachment" and .attachment.type == "queued_command" then
      row(if .attachment.commandMode == "prompt" and (.attachment.origin.kind // "human") == "human"
          then "USER" else "system" end; .attachment.prompt | flat)
    elif .type == "user" or .type == "assistant" then
      (if .type == "assistant" then "agent"
       elif .isMeta or .isCompactSummary or (.origin.kind // "human") != "human" then "system"
       else "USER" end) as $who
      | .message.content
      | if type == "string" then row($who; .)
        else .[]?
          | if .type == "text" then row($who; .text)
            elif .type == "tool_use" then row("call"; "\(.name) \(.input | tojson)")
            elif .type == "tool_result" then
              row(if .is_error then "ERROR" else "result" end;
                  .content | flat)
            elif .type == "image" then row($who; "[image]")
            else empty end
        end
    else empty end' "$1"
