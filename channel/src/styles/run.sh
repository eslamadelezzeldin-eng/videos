#!/bin/bash
# run.sh <out folder> <pixel ratio> [groups of numbers or final picture names] : bundle and draw
cd "$(dirname "$0")"; A=../../../leadership/anim3d; NODE_PATH=$A/node_modules $A/node_modules/.bin/esbuild styles.js --bundle --format=iife --outfile="$1/b.js" --log-level=error || exit 1
echo '<body style="margin:0"><script src="b.js"></script>' > "$1/p.html"
cat > "$1/go.js" <<'J'
const {chromium}=require('playwright');(async()=>{const [o,pr,...n]=process.argv.slice(2),b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]}),p=await b.newPage({viewport:{width:1000,height:1000},deviceScaleFactor:+pr});p.on('pageerror',e=>console.log(e.message));await p.goto('file://'+o+'/p.html?pr='+pr);await p.waitForFunction(()=>window.ready);for(const i of n){const u=await p.evaluate(i=>{isNaN(i)?final(i):draw(+i);return document.querySelector('canvas').toDataURL('image/png')},i);require('fs').writeFileSync(o+'/n'+i+'.png',Buffer.from(u.split(',')[1],'base64'))}await b.close()})()
J
export NODE_PATH=/opt/node22/lib/node_modules; O="$1"; P="$2"; shift 2; [ $# = 0 ] && set -- "1 2 3 4" "5 6 7 8" "9 10 11 12" "13 14 15 16"; for s in "$@"; do timeout 110 node "$O/go.js" "$O" "$P" $s & done; wait
