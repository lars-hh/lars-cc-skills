#!/usr/bin/env bash
# Turns a screen recording into pictures an agent can read. Everything stays on this machine.
#
#   frames.sh sheets <video> <folder> [<from> <to>]   contact sheets of every change
#   frames.sh detail <video> <folder> <from> <to>     the same, larger and without gaps, for a few seconds
#   frames.sh shots  <video> <folder> <second>...     single moments in full resolution
#   frames.sh part   <video> <folder> <second> <w:h:x:y>   a part of one moment, in full resolution
#   frames.sh speech <video> <folder>                 transcript, if somebody speaks
#
# Times are seconds from the start of the recording. The number above a picture is the
# moment from which the screen looked like that. Needs ffmpeg; speech needs mlx_whisper or whisper.
set -euo pipefail
umask 077

die() { echo "frames.sh: $*" >&2; exit 1; }
usage() { sed -n '4,8p' "$0" | sed 's/^# *//' >&2; exit 2; }
isnum() { case ${1:-} in '' | *[!0-9.]* | *.*.* | .) return 1 ;; esac; }

[ $# -ge 3 ] || usage
mode=$1 video=$2 out=$3
shift 3
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || die "ffmpeg is missing"
[ -f "$video" ] || die "no such file: $video"
case $video in /*) ;; *) video=./$video ;; esac
mkdir -p "$out"
length=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video") || die "cannot read $video"
isnum "$length" || die "no length in $video, is it a recording?"

tmp=$(mktemp -d "$out/.work.XXXXXX")
trap 'rm -rf "$tmp"' EXIT

sheets() { # <from> <to> <portrait width> <portrait grid> <landscape width> <landscape grid> <thin: 0|1>
  local from=$1 to=$2 span n grid name mask i
  isnum "$from" && isnum "$to" || usage
  span=$(awk -v a="$from" -v b="$to" -v l="$length" 'BEGIN { if (b > l) b = l; print b - a }')
  awk -v s="$span" 'BEGIN { exit !(s > 0) }' || die "nothing between $from and $to, the recording has $length seconds"

  mkdir "$tmp/all" "$tmp/seq"
  # The time comes from the counter in ffmpeg's test picture, because drawtext is missing in
  # many builds. It counts tenths: the boxes hide the picture left of the digits, and the last
  # digit is moved to the right to make room for the point.
  mask=""
  for i in 1:224 10:192 100:160 1000:128; do
    mask="${mask}drawbox=x=${i#*:}:y=90:w=32:h=60:color=black:t=fill:enable='lt(t+$from,${i%:*})',"
  done
  ffmpeg -nostdin -v error -ss "$from" -t "$span" -i "$video" \
    -f lavfi -ss "$from" -i "testsrc=size=320x240:rate=10:decimals=1" -filter_complex "
      [0:v:0]fps=10,scale='if(gt(ih,iw),$3,$5)':-2,mpdecimate,setsar=1,format=rgb24,pad=iw:ih+32:0:32:black[v];
      [1:v]${mask}format=gray,split[a][b];
      [a]crop=128:48:128:96,pad=iw+20:ih:0:0:black,drawbox=x=134:y=38:w=8:h=8:color=white:t=fill[whole];
      [b]crop=32:48:256:96[tenth];
      [whole][tenth]hstack,scale=-2:26,setsar=1[t];
      [v][t]overlay=4:3:shortest=1[o]" \
    -map '[o]' -fps_mode vfr -frame_pts 1 "$tmp/all/%07d.png"

  # Keep every picture that stands still and every short change. In long movement
  # (scrolling, animation) one per second is enough.
  ls "$tmp/all" | sed 's/\.png$//' | awk -v thin="$7" '
    { t[NR] = $1 + 0; f[NR] = $1 }
    END {
      for (i = 1; i <= NR; i = j + 1) {
        for (j = i; j < NR && t[j + 1] - t[j] <= 2; j++);
        for (q = i; q < j; q++)
          if (!thin || j - i <= 3 || q == i || t[q] - last >= 10) { print f[q]; last = t[q] }
        print f[j]
      }
    }' >"$tmp/keep"
  n=$(wc -l <"$tmp/keep" | tr -d ' ')
  [ "$n" -gt 0 ] || die "no picture came out"

  i=0
  while read -r name; do i=$((i + 1)); mv "$tmp/all/$name.png" "$tmp/seq/$(printf %05d $i).png"; done <"$tmp/keep"
  grid=$(ffprobe -v error -show_entries stream=width,height -of csv=p=0 "$tmp/seq/00001.png" |
    awk -F, -v p="$4" -v l="$6" '{ print ($2 > $1) ? p : l }')
  name=$mode-$(awk -v a="$from" 'BEGIN { printf "%05d", a }')
  rm -f "$out/$name"-*.png
  ffmpeg -nostdin -v error -framerate 1 -i "$tmp/seq/%05d.png" \
    -vf "tile=$grid:padding=6:color=gray" -fps_mode passthrough "$out/$name-%03d.png"
  echo "$n pictures from second $from to $(awk -v a="$from" -v s="$span" 'BEGIN { printf "%.1f", a + s }'), read left to right, row by row:"
  ls "$out/$name"-*.png
}

shot() { # <second> <file> [<w:h:x:y>]
  isnum "$1" || usage
  ffmpeg -nostdin -v error -y -ss "$1" -i "$video" -map 0:v:0 -frames:v 1 ${3:+-vf "crop=$3"} "$2"
  [ -s "$2" ] || die "no picture at $1, the recording has $length seconds"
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
    if [ -z "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$video")" ]; then
      echo "no sound track"; exit 0
    fi
    peak=$(ffmpeg -nostdin -hide_banner -i "$video" -map 0:a:0 -af volumedetect -f null - 2>&1 |
      sed -n 's/.*max_volume: \(.*\) dB/\1/p')
    if awk -v p="${peak:--91}" 'BEGIN { exit !(p < -45) }'; then echo "sound track is silent"; exit 0; fi
    ffmpeg -nostdin -v error -y -i "$video" -map 0:a:0 -ac 1 -ar 16000 "$tmp/speech.wav"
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
