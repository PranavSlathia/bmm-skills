#!/bin/bash
# Contact sheet only. No installs, networking, uploads or changes to your film.
set -eu
export LC_ALL=C
umask 077
fail(){ echo "$1" >&2; exit 1; }
[ "$#" -ge 4 ] && [ "$#" -le 5 ] || fail 'Usage: bash phone-check.sh FILM ACTION_SECONDS RESULT_SECONDS FRESH_FOLDER [HOLD_SECONDS]'
film=$1; action=$2; result=$3; out=$4; hold=${5:-1.5}
case "$film" in /*) ;; *) film="$PWD/$film";; esac
case "$out" in /*) ;; *) out="$PWD/$out";; esac
[ -f "$film" ] || fail 'Use a trusted local movie.'
case "$film" in *.mp4|*.m4v|*.mov|*.MOV|*.MP4|*.mkv|*.webm) ;; *) fail 'Expected MP4, MOV, MKV, M4V or WebM.';; esac
[ ! -e "$out" ] && [ ! -L "$out" ] || fail 'Choose a new output folder. Nothing overwritten.'
for cmd in ffprobe ffmpeg awk; do command -v "$cmd" >/dev/null || fail "Missing tool: $cmd"; done
for n in "$action" "$result" "$hold"; do [[ "$n" =~ ^[0-9]+([.][0-9]+)?$ ]] || fail 'Times must be nonnegative decimal seconds (e.g. 2.75).'; done
dur=$(ffprobe -v error -protocol_whitelist file -show_entries format=duration -of default=nk=1:nw=1 "$film")
awk -v a="$action" -v r="$result" -v h="$hold" -v d="$dur" 'BEGIN {exit !(r>=a && h>0 && r+h<d+0)}' || fail 'Check time order, duration and hold. The last sample must be inside the clip.'
before=$(awk -v a="$action" 'BEGIN {printf "%.5f",(a>0.5?a-0.5:0)}')
later=$(awk -v r="$result" -v h="$hold" 'BEGIN {printf "%.5f",r+h}')
mkdir -m 700 "$out"
i=0
for t in "$before" "$action" "$result" "$later"; do
  i=$((i+1)); f="$out/0$i.png"
  ffmpeg -nostdin -n -v error -ss "$t" -protocol_whitelist file -i "$film" -map 0:v:0 -frames:v 1 -vf 'scale=360:-2:flags=lanczos,setsar=1' "$f"
  [ -s "$f" ] || fail "No frame at $t seconds. Check the source and try a fresh folder."
done
ffmpeg -nostdin -n -v error -i "$out/01.png" -i "$out/02.png" -i "$out/03.png" -i "$out/04.png" -filter_complex '[0:v][1:v]hstack=2[t];[2:v][3:v]hstack=2[b];[t][b]vstack=2[s]' -map '[s]' -frames:v 1 "$out/sheet.png"
printf 'Requested positions in seconds, approximate seeks. Read across then down.\n01 Before: %s\n02 Action: %s\n03 Result: %s\n04 Hold: %s\nEach panel is 360 px wide, uncropped. These are stills, not a test of actual playback, privacy or product functionality.\n' "$before" "$action" "$result" "$later" > "$out/times.txt"
echo 'Saved four stills, sheet.png and times.txt. Review by eye.'
