#!/bin/bash
# finish.sh <voice.mp3> <out.mp4> [out_web.mp4] : joins the shots, mixes voice + scene sounds; web copy stays under 100 MB
set -e; cd "$(dirname "$0")"; D=$(python3 -c "import json;print(json.load(open('log_meta.json'))[-1][1])"); N=$(python3 -c "import json;print(len(json.load(open('log_meta.json'))))")
for ((i=0;i<N;i++)); do [ -s seg_$i.mp4 ] || { echo "missing shot $i"; exit 1; }; echo "file seg_$i.mp4"; done > log_list
AF="[1:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=$D,asplit[a][k];[2:a][k]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=250[s];[a][s]amix=2:normalize=0"
# one fixed gain to -16 LUFS plus a peak limiter, so quiet passages and the closing music keep their level
ffmpeg -y -loglevel error -i "$1" -i "$1" -i sfx.wav -filter_complex "$AF[m]" -map "[m]" -t $D -c:a pcm_f32le -ar 48000 -rf64 auto seg_mix.wav
G=$(ffmpeg -hide_banner -nostats -i seg_mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/I:/{v=$2} END{print -16-v}'); echo "gain $G dB"
ffmpeg -y -loglevel error -i seg_mix.wav -af "volume=${G}dB,alimiter=limit=0.8:level=disabled" -c:a aac -ar 48000 -b:a 160k seg_audio.m4a; rm seg_mix.wav
ffmpeg -y -loglevel error -f concat -safe 0 -i log_list -i seg_audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart seg_final.mp4
ffprobe -v error -show_entries stream=codec_type,duration,nb_frames,width,height -of csv=p=0 seg_final.mp4; mv seg_final.mp4 "$2"
[ -z "$3" ] || { ffmpeg -y -loglevel error -i "$2" -c:v libx264 -preset medium -crf 23 -maxrate 1200k -bufsize 2400k -c:a aac -b:a 96k -movflags +faststart seg_web.mp4; mv seg_web.mp4 "$3"; ls -l "$2" "$3"; }
