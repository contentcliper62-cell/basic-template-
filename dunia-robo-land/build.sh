#!/usr/bin/env bash
# Render satu episode penuh: ./build.sh ep01
set -euo pipefail
cd "$(dirname "$0")"
export EP="${1:-ep01}"
PY="${PY:-python3}"
$PY prepare.py
$PY render.py all ${SCENES:-}
$PY audio.py
W="work/$EP"; O="output/$EP"; mkdir -p "$O"
ffmpeg -v error -y -i "$W/mix_raw.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 44100 -ac 2 "$W/mix.wav"
ls "$W"/scenes/s*.mp4 | sort | sed "s#^#file '#; s#\$#'#; s#file '$W/#file '#" > "$W/concat.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/concat.txt" -c copy "$W/video.mp4"
ffmpeg -v error -y -i "$W/video.mp4" -i "$W/mix.wav" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$O/episode.mp4"
$PY shorts.py
n=$(ls "$W"/short/seg*.mp4 | wc -l); ins=""; fl=""; i=0
for f in $(ls "$W"/short/seg*.mp4 | sort); do ins="$ins -i $f"; fl="$fl[$i:v][$i:a]"; i=$((i+1)); done
ffmpeg -v error -y $ins -filter_complex "${fl}concat=n=$n:v=1:a=1[v][a];[a]loudnorm=I=-14:TP=-1.5[a2]" -map "[v]" -map "[a2]" \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 44100 -movflags +faststart "$O/short.mp4"
echo "Selesai: $O/episode.mp4 dan $O/short.mp4"
