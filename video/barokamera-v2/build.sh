#!/usr/bin/env bash
# One command: renders barokamera-v2.mp4 and poster.jpg from source.
set -euo pipefail
cd "$(dirname "$0")/film"
CHROME="${CHROME:-/opt/pw-browsers/chromium-1243/chrome-linux64/chrome}"
[ -d node_modules ] || npm install
npx remotion render src/index.ts BarokameraV2 ../raw.mp4 --codec=h264 --crf=18 --concurrency=1 --browser-executable="$CHROME"
cd ..
ffmpeg -y -v error -i raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 barokamera-v2.mp4
ffmpeg -y -v error -ss 31.6 -i barokamera-v2.mp4 -frames:v 1 -q:v 2 poster.jpg
rm -f raw.mp4
echo "done: barokamera-v2.mp4, poster.jpg"
