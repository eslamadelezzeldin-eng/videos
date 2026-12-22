#!/bin/bash
# full.sh <voice.mp3> <out.mp4> : film + summary pages, after every shot has been rendered
set -e; cd "$(dirname "$0")"; D=$(python3 -c "import json;print(json.load(open('log_meta.json'))[-1][1])")
python3 voice_tails.py "$1" seg_voice.wav
AF="[1:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=$D,asplit[a][k];[2:a][k]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=250[s];[a][s]amix=2:normalize=0"
ffmpeg -y -loglevel error -i seg_voice.wav -i seg_voice.wav -i sfx.wav -filter_complex "$AF[m]" -map "[m]" -t $D -c:a pcm_f32le -ar 48000 -rf64 auto seg_mix.wav
G=$(ffmpeg -hide_banner -nostats -i seg_mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/I:/{v=$2} END{print -16-v}'); echo "gain $G dB"
ffmpeg -y -loglevel error -i seg_mix.wav -af "volume=${G}dB,alimiter=limit=0.8:level=disabled" -c:a pcm_s16le -ar 48000 seg_main.wav; rm seg_mix.wav
python3 pages_splice.py seg_main.wav seg_all.wav $G; ffmpeg -y -loglevel error -i seg_all.wav -c:a aac -b:a 160k seg_audio.m4a
ffmpeg -y -loglevel error -f concat -safe 0 -i log_list -i seg_audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart seg_final.mp4
ffprobe -v error -show_entries stream=codec_type,duration,nb_frames,width,height -of csv=p=0 seg_final.mp4; mv seg_final.mp4 "$2"
