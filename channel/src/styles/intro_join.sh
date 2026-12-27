#!/bin/bash
# intro_join.sh <frames folder> <wav> <seconds> <out.mp4> : three looks become one frame (motion blur), same format as the lesson films
ffmpeg -v error -y -framerate 75 -i "$1/f_%03d.jpg" -i "$2" -vf "tmix=frames=3,select='eq(mod(n,3),2)',setpts=N/25/TB,scale=1920:1080:flags=lanczos,format=yuv420p" -r 25 -frames:v $(python3 -c "print(round($3*25))") -t $3 -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$4"
