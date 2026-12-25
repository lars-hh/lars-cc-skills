#!/usr/bin/env bash
# Turns a screen recording into pictures an agent can read. Everything stays on this machine.
#
#   frames.sh sheets <video> <folder> [<from> <to>]   contact sheets of every change
#   frames.sh detail <video> <folder> <from> <to>     the same, larger and without thinning out
#   frames.sh shots  <video> <folder> <second>...     single moments in full resolution
#   frames.sh part   <video> <folder> <second> <w:h:x:y>   a part of one moment, in full resolution
#   frames.sh speech <video> <folder>                 transcript, if somebody speaks
#   frames.sh clean  <folder>                         delete a folder this script has filled
#
# Times are seconds from the start of the recording. The number above a picture is the
# moment from which the screen looked like that. Needs ffmpeg; speech needs mlx_whisper or whisper.
set -euo pipefail
umask 077
export LC_ALL=C # a decimal comma would break the seconds

die() { echo "frames.sh: $*" >&2; exit 1; }
usage() { sed -n '4,9p' "$0" | sed 's/^# *//' >&2; exit 2; }
isnum() { case ${1:-} in '' | *[!0-9.]* | *.*.* | .) return 1 ;; esac; }
calc() { awk "BEGIN { printf \"%.3f\", $1 }"; }
absolute() { case $1 in /*) echo "$1" ;; *) echo "$PWD/$1" ;; esac; }

[ $# -ge 2 ] || usage
mode=$1
shift

if [ "$mode" = clean ]; then
  out=$(absolute "$1")
  [ -f "$out/.video-qa" ] || die "$1 was not filled by this script, nothing deleted"
  rm -rf "$out"
  exit 0
fi

[ $# -ge 2 ] || usage
video=$(absolute "$1") out=$(absolute "$2")
shift 2
case $out in *%*) die "no % in the name of the folder, please" ;; esac
command -v ffmpeg >/dev/null || die "ffmpeg is missing"
command -v ffprobe >/dev/null || die "ffprobe is missing"
[ -f "$video" ] || die "no such file: $video"

# A recording holds a picture only when something changes, with gaps of many seconds. So
# every request first looks for the last picture at or before its second.
[ -d "$out" ] && [ -n "$(ls -A "$out")" ] || { mkdir -p "$out" && : >"$out/.video-qa"; }
tmp=$(mktemp -d "$out/.work.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
probe() { ffprobe -v error "$@" "$video" | tr -d ','; }
start=$(probe -show_entries format=start_time -of csv=p=0) || die "cannot read $video"
isnum "$start" || start=0
probe -select_streams v:0 -show_entries packet=pts_time -of csv=p=0 |
  awk -v s="$start" '/^[0-9.]+$/ { printf "%.3f\n", ($1 > s) ? $1 - s : 0 }' | sort -n >"$tmp/times"
[ "$(wc -l <"$tmp/times")" -gt 1 ] || die "$video has no moving picture, is it a recording?"
length=$(probe -show_entries format=duration -of csv=p=0)
isnum "$length" || length=$(tail -1 "$tmp/times")

seek() { # <second>: a moment just before the picture that is visible then
  awk -v s="$1" 'NR == 1 || $1 <= s { p = $1 } END { p -= 0.002; printf "%.3f", (p > 0) ? p : 0 }' "$tmp/times"
}

sheets() { # <from> <to> <portrait width> <portrait grid> <landscape width> <landscape grid> <thin: 0|1>
  local from=$1 to=$2 thin=$7 span first skip n grid name mask i
  isnum "$from" || usage
  isnum "$to" || usage
  span=$(awk -v a="$from" -v b="$to" -v l="$length" 'BEGIN { if (b > l) b = l; printf "%.3f", b - a }')
  awk -v s="$span" 'BEGIN { exit !(s > 0) }' || die "nothing between $from and $to, the recording has $length seconds"
  first=$(seek "$from")
  skip=$(calc "$from - $first")

  mkdir "$tmp/all" "$tmp/seq"
  # The time comes from the counter in ffmpeg's test picture, because drawtext is missing in
  # many builds. It counts tenths: the boxes hide the picture left of the digits, and the last
  # digit is moved to the right to make room for the point.
  mask=""
  for i in 1:224 10:192 100:160 1000:128; do
    mask="${mask}drawbox=x=${i#*:}:y=90:w=32:h=60:color=black:t=fill:enable='lt(t+$from,${i%:*})',"
  done
  ffmpeg -nostdin -v error -ss "$first" -i "$video" \
    -f lavfi -ss "$from" -t "$span" -i "testsrc=size=320x240:rate=10:decimals=1" -filter_complex "
      [0:v:0]fps=10:start_time=0,tpad=stop_mode=clone:stop_duration=$(calc "$skip + $span"),
        trim=start=$skip:duration=$span,setpts=PTS-STARTPTS,
        scale='if(gt(ih,iw),$3,$5)':-2,mpdecimate,setsar=1,split[v0][v1];
      [v0]format=rgb24,pad=iw:ih+32:0:32:black[v];
      [v1]scale=24:48:flags=area,format=gray[small];
      [1:v]${mask}format=gray,split[a][b];
      [a]crop=128:48:128:96,pad=iw+20:ih:0:0:black,drawbox=x=134:y=38:w=8:h=8:color=white:t=fill[whole];
      [b]crop=32:48:256:96[tenth];
      [whole][tenth]hstack,scale=-2:26,setsar=1[t];
      [v][t]overlay=4:3:shortest=1[o]" \
    -map '[o]' -fps_mode vfr -frame_pts 1 "$tmp/all/%07d.png" \
    -map '[small]' -fps_mode vfr -f rawvideo "$tmp/small"

  # Keep every picture that stands still and every short change. In long movement keep one per
  # second, and each one that shows something new while only a small spot goes on moving: a
  # message over a spinner, as opposed to scrolling. For that a picture is 24 x 48 greys.
  : >"$tmp/thinned"
  { find "$tmp/all" -name '*.png' | sed 's/.*\///; s/\.png$//' | sort; echo greys; od -An -v -tu1 "$tmp/small"; } |
    awk -v thin="$thin" -v from="$from" -v log_="$tmp/thinned" '
    function differ(p, q,   c, d, cells) {
      for (c = 0; c < 1152; c++) if ((d = g[p, c] - g[q, c]) > 40 || d < -40) cells++
      return cells + 0
    }
    function keep(q) { print f[q]; last = t[q]; kept = q }
    /greys/ { greys = 1; next }
    !greys { t[++n] = $1 + 0; f[n] = $1; next }
    { for (k = 1; k <= NF; k++) { g[1 + int(b / 1152), b % 1152] = $k; b++ } }
    END {
      for (i = 1; i <= n; i = j + 1) {
        for (j = i; j < n && t[j + 1] - t[j] <= 2; j++);
        for (q = i; q < j; q++)
          if (!thin || j - i <= 3 || q == i || t[q] - last >= 10 || (differ(q, q + 1) < 6 && differ(kept, q) >= 35)) keep(q); else left[i] = 1
        if (left[i] && t[j] - t[i] >= 20) printf "%s%.1f-%.1f", (any++ ? ", " : ""), from + t[i] / 10, from + t[j] / 10 >log_
        keep(j)
      }
    }' >"$tmp/keep"
  n=$(wc -l <"$tmp/keep" | tr -d ' ')
  [ "$n" -gt 0 ] || die "no picture came out"

  i=0
  while read -r name; do i=$((i + 1)); mv "$tmp/all/$name.png" "$tmp/seq/$(printf %05d $i).png"; done <"$tmp/keep"
  grid=$(ffprobe -v error -show_entries stream=width,height -of csv=p=0 "$tmp/seq/00001.png" |
    awk -F, -v p="$4" -v l="$6" '{ print ($2 - 32 > $1) ? p : l }')
  to=$(calc "$from + $span")
  name=$mode-$from-$(awk -v t="$to" 'BEGIN { printf "%.1f", t }')
  rm -f "$out/$name"-*.png
  ffmpeg -nostdin -v error -framerate 1 -i "$tmp/seq/%05d.png" \
    -vf "tile=$grid:padding=6:color=gray" -fps_mode passthrough "$out/$name-%03d.png"
  echo "$n pictures from second $from to $to, read left to right, row by row:"
  ls "$out/$name"-*.png
  [ ! -s "$tmp/thinned" ] || echo "moving for 2 seconds or more, there one picture per second: $(cat "$tmp/thinned")"
}

shot() { # <second> <file> [<w:h:x:y>]
  isnum "$1" || usage
  awk -v s="$1" -v l="$length" 'BEGIN { exit !(s <= l) }' || die "no picture at $1, the recording has $length seconds"
  ffmpeg -nostdin -v error -y -ss "$(seek "$1")" -i "$video" -map 0:v:0 -frames:v 1 ${3:+-vf "crop=$3"} "$2"
  [ -s "$2" ] || die "no picture at $1"
  echo "$2"
}

case $mode in
  sheets) sheets "${1:-0}" "${2:-$length}" 240 6x2 640 3x3 1 ;;
  detail) [ $# -eq 2 ] || usage; sheets "$1" "$2" 360 4x2 900 2x2 0 ;;
  shots)
    [ $# -ge 1 ] || usage
    for second in "$@"; do shot "$second" "$out/shot-$second.png"; done
    ;;
  part)
    [ $# -eq 2 ] || usage
    shot "$1" "$out/part-$1-$(tr : _ <<<"$2").png" "$2"
    ;;
  speech)
    if [ -z "$(probe -select_streams a -show_entries stream=index -of csv=p=0)" ]; then
      echo "no sound track"; exit 0
    fi
    peak=$(ffmpeg -nostdin -hide_banner -i "$video" -map 0:a:0 -af volumedetect -f null - 2>&1 |
      sed -n 's/.*max_volume: \(.*\) dB/\1/p')
    if awk -v p="${peak:--91}" 'BEGIN { exit !(p < -45) }'; then echo "sound track is silent"; exit 0; fi
    ffmpeg -nostdin -v error -y -i "$video" -map 0:a:0 -ac 1 -ar 16000 "$tmp/speech.wav"
    export PYTHONUTF8=1
    if command -v mlx_whisper >/dev/null; then
      mlx_whisper "$tmp/speech.wav" --model "${VIDEO_QA_WHISPER:-mlx-community/whisper-large-v3-turbo}" \
        --condition-on-previous-text False --output-format tsv --output-dir "$tmp" >/dev/null 2>"$tmp/log" || die "mlx_whisper: $(tail -1 "$tmp/log")"
    elif command -v whisper >/dev/null; then
      whisper "$tmp/speech.wav" --model "${VIDEO_QA_WHISPER:-turbo}" \
        --condition_on_previous_text False --output_format tsv --output_dir "$tmp" >/dev/null 2>"$tmp/log" || die "whisper: $(tail -1 "$tmp/log")"
    else
      die "there is sound, but neither mlx_whisper nor whisper is installed"
    fi
    awk -F'\t' 'NR > 1 { printf "%.1f\t%s\n", $1 / 1000, $3 }' "$tmp/speech.tsv" >"$out/speech.txt"
    echo "$out/speech.txt (second, text)"
    cat "$out/speech.txt"
    ;;
  *) usage ;;
esac
