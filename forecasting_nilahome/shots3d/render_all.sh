#!/bin/bash
# all four shots, silent, 1080p, joined into build/3D_preview.mp4
cd "$(dirname "$0")/.."; set -e
npx esbuild shots3d/shots.js --bundle --minify --loader:.json=json --outfile=build/b.js --log-level=error
for s in 1 2 3 4; do node shots3d/capture.js part $s 0 1 build/s$s.mp4 & done; wait
printf "file 's%s.mp4'\n" 1 2 3 4 > build/l.txt; ffmpeg -v error -y -f concat -i build/l.txt -c copy -movflags +faststart build/3D_preview.mp4; echo FINISHED
