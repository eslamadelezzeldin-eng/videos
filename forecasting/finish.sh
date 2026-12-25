#!/bin/bash
# finish.sh: join the rendered parts listed in build/l.txt with the sound
cd "$(dirname "$0")"
ffmpeg -v error -y -f concat -i build/l.txt -i build/mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 160k -shortest -movflags +faststart build/Forecasting_Explained_1080p.mp4
ffmpeg -v error -y -i build/Forecasting_Explained_1080p.mp4 -vf scale=1280:-2 -c:v libx264 -preset fast -crf 24 -c:a copy -movflags +faststart Forecasting_Explained_720p.mp4
