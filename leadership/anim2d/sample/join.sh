#!/bin/bash
# join.sh <work folder> <logo frames folder> <logo sound.wav> <out.mp4> : frames + the 3D logo ending + voices + sounds
set -e; cd "$(dirname "$0")"; O="$1"; D=69.2; python3 sound.py "$O/sfx.wav" "$3"
ffmpeg -v error -y -framerate 25 -i "$O/f/%04d.jpg" -framerate 75 -i "$2/f_%03d.jpg" -filter_complex "[0:v]scale=1920:1080:out_range=tv,format=yuv420p,setsar=1[a];[1:v]tmix=frames=3,select='eq(mod(n,3),2)',setpts=N/25/TB,scale=1920:1080:flags=lanczos:out_range=tv,format=yuv420p,setsar=1,fps=25[b];[a][b]concat=n=2:v=1[v]" -map "[v]" -frames:v 1730 -r 25 -c:v libx264 -crf 17 -preset medium "$O/v.mp4"
ffmpeg -v error -y -i "$O/voice.wav" -i "$O/sfx.wav" -filter_complex "[0:a]highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=$D,asplit[a][k];[1:a][k]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=250[s];[a][s]amix=2:normalize=0[m]" -map "[m]" -t $D -c:a pcm_f32le "$O/m.wav"
G=$(ffmpeg -hide_banner -nostats -i "$O/m.wav" -af ebur128=framelog=quiet -f null - 2>&1 | awk '/I:/{v=$2} END{print -16-v}')
ffmpeg -v error -y -i "$O/v.mp4" -i "$O/m.wav" -af "volume=${G}dB,alimiter=limit=0.8:level=disabled" -c:v copy -c:a aac -b:a 224k -movflags +faststart -t $D "$4"
ffprobe -v error -show_entries stream=codec_type,duration,nb_frames,width,height -of csv=p=0 "$4"; ffmpeg -hide_banner -nostats -i "$4" -vn -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:|Peak:"
