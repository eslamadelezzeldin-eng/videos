#!/bin/bash
# render the ending shot (SKIP=1 keeps it) and mix its preview: ./peek.sh <voice.mp3>
set -e; cd "$(dirname "$0")"; export PAGE=${PAGE:-video3.html} NODE_PATH=/opt/node22/lib/node_modules
[ -n "$SKIP" ] || { rm -f seg_89*.mp4; for k in 0 1 2 3; do PART=$k/4 node render.js shots 0 89 & done; wait; for k in 0 1 2 3; do echo "file seg_89_p$k.mp4"; done > log_p89; ffmpeg -y -loglevel error -f concat -safe 0 -i log_p89 -c copy seg_89.mp4; rm seg_89_p?.mp4; }; python3 sfx.py
D=$(python3 -c "import json;print(round(json.load(open('log_meta.json'))[-1][1]-1611.16,2))"); O=../deliverables/Ending_Preview.mp4
ffmpeg -y -loglevel error -f concat -safe 0 -i log_e -ss 1611.16 -i "$1" -ss 1611.16 -i sfx.wav -filter_complex "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.4,apad=whole_dur=$D,asplit[a][k];[2:a][k]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=250[s];[a][s]amix=2:normalize=0,alimiter=limit=0.84:level=disabled[m]" -map 0:v -map "[m]" -t $D -c:v copy -c:a aac -b:a 160k -movflags +faststart $O
ffmpeg -v error -i $O -f null -; ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv=p=0 $O
ffmpeg -y -loglevel error -i $O -vf "select='gte(t,9.8)',fps=2,scale=426:-1,tile=6x6" -frames:v 1 log_chk.jpg; echo PEEKDONE
