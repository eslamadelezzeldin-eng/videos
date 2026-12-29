#!/bin/bash
# clip3d.sh <work folder> [frames] : like clip.sh, for the 3D film
cd "$(dirname "$0")"; W=$1; shift; O=$W/film3d; mkdir -p $O/f; cp fonts.css ../anim2d/{people,rig,lib2}.js $W/cues.js $O/; ln -sfn $W/node_modules $O/node_modules
NODE_PATH=../anim3d/node_modules ../anim3d/node_modules/.bin/esbuild film3d.js --bundle --format=iife --outfile=$O/all.js --log-level=error || exit 1
sed 's#<svg id="v"#<canvas id="c" style="position:absolute;left:0;top:0;width:1920px;height:1080px"></canvas><svg id="v" style="position:absolute;left:0;top:0"#' play.html > $O/play.html
sed 's#chromium.launch()#chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]})#' $W/cinema/go.js > $O/go.js
for k in 0 1 2 3; do node $O/go.js $O $k 4 "$@" & done; wait
