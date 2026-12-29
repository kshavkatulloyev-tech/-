#!/bin/sh
# extract.sh CLIPS_DIR OUT_DIR : party clips -> 30 fps JPEG frames
python3 -c "import json;[print(k,*v) for k,v in json.load(open('$(dirname "$0")/clips.json')).items()]" | CL="$1" OD="$2" xargs -P4 -L1 sh -c '
f=$(ls "$CL"/$1*.mp4); mkdir -p "$OD/$0"; rm -f "$OD/$0"/*.jpg
ffmpeg -v error -y -threads 1 -ss $2 -t $3 -i "$f" -vf "fps=30,hqdn3d=2:1.5:3:3,scale=720:1280:force_original_aspect_ratio=increase:flags=lanczos,crop=720:1280,unsharp=5:5:0.6,eq=contrast=1.07:brightness=0.035:saturation=1.18,colorbalance=rm=0.02:bm=-0.03" -q:v 3 "$OD/$0/%03d.jpg" </dev/null'
