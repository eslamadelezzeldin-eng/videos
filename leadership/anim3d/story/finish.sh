#!/bin/bash
# finish.sh <voice.mp3> <out.mp4>
set -e; cd "$(dirname "$0")"; for i in 0 1 2 3; do echo "file seg_$i.mp4"; done > log_list
ffmpeg -y -loglevel error -f concat -safe 0 -i log_list -ss 303.07 -t 60.83 -i "$1" -i sfx.wav -filter_complex "[0:v]scale=1920:1080,fade=t=in:st=0:d=0.1[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st=60.7:d=0.12,asplit[a][k];[2:a][k]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=250[s];[a][s]amix=2:normalize=0,loudnorm=I=-16:TP=-1.5[m]" -map "[v]" -map "[m]" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k -movflags +faststart seg_final.mp4
ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets,width,height -of csv=p=0 seg_final.mp4; ffmpeg -v error -i seg_final.mp4 -f null - && mv seg_final.mp4 "$2"
