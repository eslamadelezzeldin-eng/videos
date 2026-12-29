#!/bin/bash
# mux.sh <style folder> <voice.wav> <out.mp4>
cd "$(dirname "$0")"; python3 clip_sound.py $1/ev.json $2 $1/a.wav && ffmpeg -v error -y -framerate 25 -i $1/f/%04d.jpg -i $1/a.wav -vf "scale=1920:1080:out_range=tv,format=yuv420p,setsar=1" -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 192k -shortest -movflags +faststart "$3" && ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv=p=0 "$3"
