#!/bin/bash
# sample/run.sh <work folder> <voice.wav> <logo's first frame.jpg> <frame numbers | all> : frames of the first 60.8 seconds (25 a second)
cd "$(dirname "$0")"; O="$1"; V="$2"; mkdir -p "$O/f"; cp ../people.js film.js page.html "$O/"; ffmpeg -v error -y -i "$3" -vf scale=1920:1080 -q:v 2 "$O/bg.jpg"
A=../../anim3d; NODE_PATH=$A/node_modules $A/node_modules/.bin/esbuild three.js --bundle --format=iife --outfile="$O/b3.js" --log-level=error || exit 1
python3 - "$V" > "$O/voice.js" <<'P'
import sys,subprocess,json,numpy as np
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,'f4'); e=[float(np.sqrt((a[i*320:i*320+320]**2).mean())) for i in range(len(a)//320)]; m=np.percentile([x for x in e if x>.005],92); e=np.convolve(np.minimum(1,np.array(e)/m),[.25,.5,.25],'same'); print('var VOICE='+json.dumps([round(float(x),2) for x in e]))
P
cat > "$O/go.js" <<'J'
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const [o,...n]=process.argv.slice(2),b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]}),p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log(e.message));await p.goto('file://'+o+'/page.html');for(const i of n){const f=`${o}/f/${String(i).padStart(4,'0')}.jpg`;if(fs.existsSync(f))continue;await p.evaluate(t=>setTime(t),i/25);await p.screenshot({path:f,type:'jpeg',quality:95})}await b.close()})()
J
export NODE_PATH=/opt/node22/lib/node_modules; shift 3; [ "$1" = all ] && set -- $(seq 0 1519); for k in 0 1 2 3; do L=(); i=0; for f in "$@"; do [ $((i%4)) = $k ] && L+=($f); i=$((i+1)); done; [ ${#L[@]} -gt 0 ] && node "$O/go.js" "$O" "${L[@]}" & done; wait
