#!/bin/bash
# run.sh <work folder> <logo's first frame.jpg> <frame numbers | first-last> : the pictures of the film (25 a second). cues.js must be in the work folder (../cues.py)
cd "$(dirname "$0")"; O="${1:?work folder}"; mkdir -p "$O/f"; cp ../people.js ../rig.js ../lib2.js ../acting.js ../rooms.js gestures.js times.js film.js page.html "$O/"; [ -f "$O/bg.jpg" ] || ffmpeg -v error -y -i "$2" -vf scale=1920:1080 -q:v 2 "$O/bg.jpg"
A=../../anim3d; NODE_PATH=$A/node_modules $A/node_modules/.bin/esbuild three.js --bundle --format=iife --outfile="$O/b3.js" --log-level=error || exit 1
cat > "$O/go.js" <<'J'
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const [o,...n]=process.argv.slice(2),b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]}),p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('PAGE ERROR',e.message));await p.goto('file://'+o+'/page.html');for(const i of n){const f=`${o}/f/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(f))continue;await p.evaluate(t=>setTime(t),i/25);await p.screenshot({path:f,type:'jpeg',quality:95})}await b.close()})()
J
export NODE_PATH=/opt/node22/lib/node_modules; shift 2; case "$1" in *-*) set -- $(seq ${1%-*} ${1#*-});; esac; for k in 0 1 2 3; do L=(); i=0; for f in "$@"; do [ $((i%4)) = $k ] && L+=($f); i=$((i+1)); done; [ ${#L[@]} -gt 0 ] && node "$O/go.js" "$O" "${L[@]}" & done; wait
