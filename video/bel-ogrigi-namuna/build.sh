#!/bin/bash
# Renders both 13.5 s samples to output/. Needs ffmpeg, node, python3 (numpy scipy soundfile) and both skills' engines.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd); W=${WORK:-$(mktemp -d)}; OUT=$ROOT/output
export EXPLAINER_ROOT=$(bash "$ROOT/.claude/skills/explainer-video/scripts/bootstrap.sh") LIB=${LIB:-$HOME/lemo-opuscar}
PY=$LIB/.venv/bin/python; "$PY" "$HERE/audio/voice.py"
master() { # picture args..., sound, out : -14 LUFS, two passes
  local snd=$1 out=$2; shift 2
  local m; m=$(ffmpeg -hide_banner -nostats -i "$snd" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
  v() { echo "$m" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
  ffmpeg -y -v error "$@" -i "$snd" -t 13.5 -af "afade=t=out:st=12.9:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000" \
    -vf scale=out_range=tv:out_color_matrix=bt709,format=yuv420p -c:v libx264 -crf 18 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$out"; }
if [ "${1:-all}" != chiziq ]; then
  node "$HERE/anatomiya/frames.mjs" "$W/af" 1 2 0:13.5:30
  python3 "$HERE/anatomiya/mix.py" "$W/a.wav"
  master "$W/a.wav" "$OUT/bel-ogrigi-1-anatomiya.mp4" -framerate 30 -i "$W/af/f_%04d.jpg"
fi
if [ "${1:-all}" != anatomiya ]; then
  cd "$LIB"; node core/render/events.mjs "$HERE/bir-chiziq"
  [ -s "$W/o.mp4" ] || node core/render/video.mjs "$HERE/bir-chiziq" --fps 30 --size 1080x1920 --workers 2 --out "$W/o.mp4"
  "$PY" "$HERE/bir-chiziq/mix.py" "$W/o.wav"
  master "$W/o.wav" "$OUT/bel-ogrigi-2-bir-chiziq.mp4" -i "$W/o.mp4"
fi
