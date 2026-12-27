#!/bin/bash
# check.sh <episode>: length, clean decoding, the join, sound level, black or silent parts, voice position
e=$1; V=../ep0$e/EP0${e}_Final_720p.mp4; O=../ep0$e/build/EP0${e}_Final_1080p.mp4; K=$(grep -o "up to [0-9.]*" build/$e.log | cut -c7-)
mkdir -p ../ep0$e/build/chk
{ echo "== $e"; ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv=p=0 $O
ffmpeg -v error -ss $(echo "$K-8"|bc) -i $O -f null - 2>&1 | head -3
for f in build/ep${e}_h0.mp4 build/ep${e}_tail.mp4; do ffmpeg -v error -y -i $f -c copy -bsf:v h264_mp4toannexb -frames:v 1 -f h264 - | head -c 45 | md5sum; done
ffmpeg -hide_banner -nostats -i $V -vn -af silencedetect=n=-50dB:d=1.2,ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "^ +I:|Peak:|silence_"
ffmpeg -hide_banner -nostats -i $V -an -vf "scale=320:-1,blackdetect=d=0.3:pix_th=0.06" -f null - 2>&1 | grep black_start
(cd ../ep0$e; python3 check.py EP0${e}_Final_720p.mp4 2>&1 | tail -3); } > build/chk$e.txt
ffmpeg -v error -y -ss $(echo "$K-0.2"|bc) -i $O -vf "select=lt(n\,10),scale=480:-1,tile=5x2" -frames:v 1 build/j$e.jpg
ffmpeg -v error -y -ss $(echo "$K+3"|bc) -i $O -vf "fps=1.25,scale=384:-1,tile=8x4" -frames:v 1 build/w$e.jpg
