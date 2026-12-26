#!/bin/bash
# render every frame in 4 parts and join them with the sound. Needs build/f3 (node shots3d/capture.js film k 4)
cd "$(dirname "$0")"; set -e; python3 sound.py
for k in 0 1 2 3; do node render.js part $k 4 build/p$k.mp4 & done; wait
printf "file 'p%s.mp4'\n" 0 1 2 3 > build/l.txt
ffmpeg -v error -y -f concat -i build/l.txt -i build/mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 160k -shortest -movflags +faststart build/NilaHome_Forecasting_1080p.mp4
ffmpeg -v error -y -i build/NilaHome_Forecasting_1080p.mp4 -vf scale=1280:-2 -c:v libx264 -preset fast -crf 24 -c:a copy -movflags +faststart NilaHome_Forecasting_720p.mp4
echo FINISHED
