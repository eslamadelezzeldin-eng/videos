#!/bin/bash
# copies.sh <full.mp4> <web.mp4> <small.mp4> : lighter copies, encoded in four parts at once, then checked
set -e; Q=$(realpath "$1"); W=$(realpath -m "$2"); S=$(realpath -m "$3"); T=$(mktemp -d); trap 'rm -rf $T' EXIT; cd $T
N=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$Q"); P=$(( (N+3)/4 ))
part2() { local k=$1 ss=$(python3 -c "print($1*$P/25)"); for p in 1 2; do ffmpeg -y -loglevel error -ss $ss -i "$Q" -frames:v $P -an -c:v libx264 -threads 1 -preset medium -b:v 320k -maxrate 1000k -bufsize 3000k -pass $p -passlogfile s$k $([ $p = 1 ] && echo "-f null -" || echo g$k.mp4); done; }
web() { local ss=$(python3 -c "print($1*$P/25)"); ffmpeg -y -loglevel error -ss $ss -i "$Q" -frames:v $P -an -c:v libx264 -threads 1 -preset medium -crf 23 -maxrate 1200k -bufsize 2400k w$1.mp4; }
join() { for k in 0 1 2 3; do echo "file $1$k.mp4"; done > $1.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i $1.txt -i "$Q" -map 0:v -map 1:a -c:v copy -c:a aac -b:a $3 -movflags +faststart out_$1.mp4; mv out_$1.mp4 "$2"; }
for k in 0 1 2 3; do web $k & done; wait; join w "$W" 96k; echo WEB; for k in 0 1 2 3; do part2 $k & done; wait; join g "$S" 80k; echo SMALL
ls -l "$Q" "$W" "$S"; for f in "$W" "$S"; do ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv=p=0 "$f"; done
