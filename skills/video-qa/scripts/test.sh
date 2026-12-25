#!/usr/bin/env bash
# Checks frames.sh with made-up recordings. Needs ffmpeg, about ten seconds.
set -euo pipefail
frames=$(cd "$(dirname "$0")" && pwd)/frames.sh
dir=$(mktemp -d); trap 'rm -rf "$dir"' EXIT; cd "$dir"
make() { ffmpeg -nostdin -v error -y "$@"; }
points() { ffmpeg -nostdin -v error -i "$1" -vf "scale=$2:flags=area" -f rawvideo -pix_fmt rgb24 - | od -An -v -tu1 | tr -s ' ' '\n' | grep . | paste -d' ' - - -; }
colour() { points "$1" 1:1 | awk '{ print ($1 > 90) ? "red" : ($2 > 90) ? "green" : ($3 > 90) ? "blue" : "none" }'; }
is() { if [ "$2" = "$3" ]; then echo "ok    $1"; else echo "WRONG $1: $2 instead of $3"; failed=1; fi; }
failed=0

# Pictures only at 0, 5 and 15 seconds, sound until 25, like a phone records.
make -f lavfi -i color=red:s=390x844:r=10:d=5 -f lavfi -i color=green:s=390x844:r=10:d=10 -f lavfi -i color=blue:s=390x844:r=10:d=1 -f lavfi -i sine=d=25 \
  -filter_complex '[0][1][2]concat=n=3,mpdecimate[v]' -map '[v]' -map 3:a -fps_mode vfr -pix_fmt yuv420p gaps.mp4
for pair in 3:red 8:green 14:green 20:blue; do
  is "picture visible at second ${pair%:*}" "$(colour "$("$frames" shots gaps.mp4 out "${pair%:*}")")" "${pair#*:}"
done
is "range at a still end" "$("$frames" sheets gaps.mp4 out 20 25 | head -1 | cut -d' ' -f1)" 1
is "decimal comma locale" "$(LC_ALL=de_DE.UTF-8 "$frames" sheets gaps.mp4 out 0.5 5.2 | head -1 | cut -d' ' -f1)" 2

# A message of 0.3 seconds over a spinner, and one while nothing else moves.
make -f lavfi -i color=white:s=780x1688:r=60:d=8 -f lavfi -i color=gray:s=40x40:r=60:d=8 \
  -filter_complex "[0][1]overlay=x='360+30*sin(t*9)':y='800+30*cos(t*9)':enable='lt(t,5)',drawbox=x=60:y=300:w=660:h=100:color=red:t=fill:enable='between(t,3.25,3.55)+between(t,6.25,6.55)'" -pix_fmt yuv420p message.mp4
"$frames" sheets message.mp4 out2 >/dev/null
red=$(points out2/sheets-0-8.0-001.png 735:-2 | awk '$1 > 200 && $2 < 60 && $3 < 60' | wc -l | tr -d ' ')
is "both messages are on the sheet" "$([ "$red" -gt 2000 ] && echo both || echo "$red red points")" both

mkdir mine; "$frames" shots gaps.mp4 mine 1 >/dev/null
is "clean leaves a folder it did not make" "$("$frames" clean mine 2>/dev/null; ls mine)" shot-1.png
"$frames" clean out; is "clean deletes its own" "$(ls -d out 2>/dev/null)" ""
exit $failed
