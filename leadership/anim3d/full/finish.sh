#!/bin/bash
# concat the 4 segments, mix voice + ducked sfx, encode 720p
set -e
cd "$(dirname "$0")"
VOICE="$1"; OUT=../deliverables/Academic_3D_Full_720p.mp4; TMP=final_tmp.mp4
for i in 0 1 2 3; do grep -q "seg $i done" log_$i.txt; done
printf "file 'seg_%d.mp4'\n" 0 1 2 3 > segs.txt
ffmpeg -y -loglevel error -i "$VOICE" -i sfx.wav -filter_complex \
"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][k];[1:a]aresample=48000,aformat=channel_layouts=stereo[s];[s][k]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[d];[v][d]amix=inputs=2:normalize=0,atrim=0:1614.5,loudnorm=I=-16:TP=-1.5:LRA=11[a]" \
-map "[a]" -ar 48000 -c:a aac -b:a 160k mix.m4a
# re-rendered clips laid over the full render: patches.txt lines are "file first_frame last_frame"
IN=(); F="[0:v]null[v0]"; L=v0; n=2
if [ -f patches.txt ]; then while read -r f a b; do IN+=(-i "$f"); F+=";[$n:v]setpts=PTS-STARTPTS+$a/25/TB[p$n];[$L][p$n]overlay=eof_action=pass:enable='between(t,$a/25-0.01,$b/25+0.01)'[v$n]"; L=v$n; n=$((n+1)); done < patches.txt; fi
ffmpeg -y -xerror -loglevel error -f concat -safe 0 -i segs.txt -i mix.m4a "${IN[@]}" -filter_complex "$F;[$L]scale=1280:720:flags=lanczos,format=yuv420p[out]" -map "[out]" -map 1:a -c:v libx264 -preset medium -crf 21 -c:a copy -movflags +faststart "$TMP"
# publish only a complete file: the picture must run as long as the voice
D=$(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$TMP")
python3 -c "import sys; sys.exit(abs($D - 1614.5) > 0.5)" || { echo "VIDEO TOO SHORT: $D"; exit 1; }
mv "$TMP" "$OUT"
ffprobe -v error -show_entries format=duration,size:stream=codec_type,duration -of default=nw=1 "$OUT"
