#!/bin/bash
# mix.sh <voice.mp3> <out.mp4> : joins the rendered shots and mixes voice (starts at 3 s), scene sounds and music
set -e; cd "$(dirname "$0")"; D=$(python3 -c "import json;print(json.load(open('log_meta.json'))[-1][1])")
python3 -c "import json;[print(f'file seg_{i}.mp4') for i in range(len(json.load(open('log_meta.json'))))]" > log_list
AF="[0:a]aresample=48000,adelay=3000:all=1,aformat=channel_layouts=stereo,apad=whole_dur=$D,asplit[a][k];[1:a][k]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=250[s];[a][s]amix=2:normalize=0"
ffmpeg -y -loglevel error -i "$1" -i sfx.wav -filter_complex "$AF[m]" -map "[m]" -t $D -c:a pcm_f32le -ar 48000 seg_mix.wav
G=$(ffmpeg -hide_banner -nostats -i seg_mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/I:/{v=$2} END{print -16-v}'); echo "gain $G dB"
ffmpeg -y -loglevel error -i seg_mix.wav -af "volume=${G}dB,alimiter=limit=0.8:level=disabled" -c:a aac -b:a 160k seg_audio.m4a; rm seg_mix.wav
ffmpeg -y -loglevel error -f concat -safe 0 -i log_list -i seg_audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart seg_final.mp4
ffprobe -v error -show_entries stream=codec_type,duration,nb_frames,width,height -of csv=p=0 seg_final.mp4; ffmpeg -hide_banner -nostats -i seg_final.mp4 -vn -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:|Peak:"; mv seg_final.mp4 "$2"
