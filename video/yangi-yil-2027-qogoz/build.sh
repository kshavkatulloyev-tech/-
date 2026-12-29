#!/bin/sh
# build.sh CLIPS_DIR WORK_DIR : party clips -> film. Needs ffmpeg, node + playwright, Lemo-Opuscar library (LIB) with its core deps.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); LIB=${LIB:-$HOME/lemo-opuscar}; export LIB; mkdir -p "$2"
sh "$HERE/extract.sh" "$1" "$2/fr"
node "$HERE/render.mjs" "$2/fr" "$2/video.mp4" 4
"$LIB/.venv/bin/python" "$HERE/score.py" "$1" "$2/mix.wav"
ffmpeg -v error -y -i "$2/video.mp4" -i "$2/mix.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -c:v libx264 -preset fast -crf 21 -maxrate 5M -bufsize 10M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$2/film.mp4"
# 20 s story cut: the same commands with STORY=1 for render.mjs and score.py
# Cover still: COVER=1 node render.mjs FRAMES OUT_DIR stills 48.6
