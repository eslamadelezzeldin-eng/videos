#!/bin/bash
# clip.sh <style> <work folder with cues.js, voice.wav, node_modules (fonts)> [frame numbers, else all] : pictures of a twenty second style test
cd "$(dirname "$0")"; N=$1; W=$2; shift 2; O=$W/$N; mkdir -p $O/f; cp flat.js $N.js fonts.css ../anim2d/{people,rig,lib2}.js $W/cues.js $O/; ln -sfn $W/node_modules $O/node_modules; sed "s/STYLE/$N/" play.html > $O/play.html
cp grain.png $O/; (echo "window.FILM=(()=>{"; cat flat.js $N.js; echo "return {T0,T1,CUTS,HITS,frame}})();") > $O/all.js
cat > $O/go.js <<'J'
const {chromium}=require('/opt/node22/lib/node_modules/playwright'),fs=require('fs');(async()=>{const [o,k,m,...n]=process.argv.slice(2),b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('PAGE ERROR',e.message));await p.goto('file://'+o+'/play.html');await p.evaluate(()=>{setTime(FILM.T0+3);return Promise.all(['Anton','Archivo','Marker','Fredoka'].map(f=>document.fonts.load('40px '+f)))});const tot=await p.evaluate(()=>Math.round((FILM.T1-FILM.T0)*25));if(+k===0)fs.writeFileSync(o+'/ev.json',JSON.stringify(await p.evaluate(()=>({T0:FILM.T0,T1:FILM.T1,CUTS:FILM.CUTS,HITS:FILM.HITS}))));const L=n.length?n.map(Number):[...Array(tot).keys()];for(let i=+k;i<L.length;i+=+m){await p.evaluate(f=>setTime(FILM.T0+f/25),L[i]);await p.screenshot({path:`${o}/f/${String(L[i]).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}await b.close()})()
J
for k in 0 1 2 3; do node $O/go.js $O $k 4 "$@" & done; wait
