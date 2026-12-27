#!/bin/bash
# make.sh <name> "|LESSON| NAME" : draws the lesson-name page (3.6 s, 1280x720, 25 fps) as title/<name>.mp4 + <name>.wav
set -e; cd "$(dirname "$0")/.."; export NODE_PATH=/opt/node22/lib/node_modules; D=title/w_$1; rm -rf $D; mkdir -p $D
# same engine as the films, with one big framed line in the middle of the page and a short fade
sed 's#./ct_shots.js#./title_shots.js#; s/let K = 0.56, rows/let K = 1.15, rows/; s/let y = -0.47 + tot/let y = tot/; s/END - 1.2/END - 0.55/g; s/END - 0.2)/END - 0.08)/g' src/ct_film.js > src/title_film_$1.js
npx esbuild src/title_film_$1.js --bundle --format=iife --define:LESSON="$(python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$2")" --outfile=$D/bundle.js --log-level=error; rm src/title_film_$1.js
cp ct/render.js $D/; sed "s#'ct/video.html'#'$D/video.html'#" ct/build.py > $D/build.py; sed -i 's#resolve().parents\[1\]#resolve().parents[2]#' $D/build.py; python3 $D/build.py
cd $D; if [ "$3" = look ]; then node render.js stills 0.3334 0.9 1.4 2.4 3.3; else node render.js shots w 0; mv seg_0.mp4 ../$1.mp4; cd ..; rm -rf w_$1; python3 sound.py $1.wav; fi
