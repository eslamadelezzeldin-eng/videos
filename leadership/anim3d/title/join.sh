#!/bin/bash
# join.sh <film folder: si, ct...> <out.mp4> : lesson-name page (title/<folder>.mp4, .wav) + the finished shots and sound of the film
set -e; cd "$(dirname "$0")"; F=$1; L=$(mktemp); trap 'rm -f $L' EXIT
{ echo "file $PWD/$F.mp4"; sed "s#^file #file $PWD/../$F/#" ../$F/log_list; } > $L
ffmpeg -y -loglevel error -f concat -safe 0 -i $L -i $F.wav -i ../$F/seg_audio.m4a -filter_complex "[1:a]apad=whole_dur=3.6[p];[p][2:a]concat=n=2:v=0:a=1[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$2"
