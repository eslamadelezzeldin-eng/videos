#!/bin/bash
# assemble.sh FRAMES OVERLAYS MIX.wav PHOTO OUT.mp4 [startframe nframes]  - upscale, bloom, overlays, photo reveal, audio
set -e; FR=$1 OV=$2 MIX=$3 PH=$4 OUT=$5 S=${6:-0} n=${7:-5760}; export SRC=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d -p "$(dirname "$FR")")
python3 - "$FR" "$OV" "$T" $S $n <<'P'
import os,sys,subprocess
fr,ov,t,s,n=sys.argv[1:4]+[int(x) for x in sys.argv[4:]]
os.makedirs(t+'/a');os.makedirs(t+'/b')
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','color=0x071229:s=1280x720','-frames:v','1',t+'/k.jpg'],check=True)
sys.path.insert(0,os.environ['SRC']); from timeline import inv
from PIL import Image
miss=[]; pl={}
for i in range(s,s+n):
    st,nm,u=inv(i/24+1e-6); j=int(st*24+1e-3); p=f'{fr}/{j:05d}.jpg'
    if nm and len(nm)==2: # wide plan shot: slow push-in on one clean still
        if nm not in pl: pl[nm]=Image.open(f'{fr}/plan_{nm}.jpg').convert('RGB')
        z=1+.012*u; w,h=pl[nm].size; p=f'{t}/pl{i}.jpg'; pl[nm].resize((1920,1080),Image.LANCZOS,box=(w/2-w/2/z,h/2-h/2/z,w/2+w/2/z,h/2+h/2/z)).save(p,quality=95)
    elif nm: p=t+'/k.jpg'
    if not os.path.exists(p):
        sec=j/24
        if 164.8<sec<167: p=f'{fr}/{int(164.9*24)-1:05d}.jpg'
        else:
            p=t+'/k.jpg'
            if not any(a<=sec<=b for a,b in((10.1,35.9),(48.1,56.9),(100.1,105.9))): miss.append(i)
    q=f'{ov}/{i:05d}.png'
    if not os.path.exists(q): miss.append(-i); q=f'{ov}/{min(i,5500):05d}.png'
    os.symlink(os.path.abspath(p),f'{t}/a/{i-s:05d}.jpg'); os.symlink(os.path.abspath(q),f'{t}/b/{i-s:05d}.png')
print('missing',len(miss),miss[:10])
P
A=$(python3 -c "print(226-$S/24)"); SS=$(python3 -c "print($S/24)")
ffmpeg -loglevel error -y -framerate 24 -i $T/a/%05d.jpg -framerate 24 -i $T/b/%05d.png -loop 1 -framerate 24 -t 4.2 -i "$PH" -ss $SS -i "$MIX" -filter_complex "
[0]scale=1920:1080:flags=lanczos,format=gbrp,unsharp=5:5:0.55,format=gbrp,split[a][b];[b]scale=480:270,curves=all='0/0 0.72/0 1/1',gblur=sigma=9,scale=1920:1080,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=0.55,format=gbrp,eq=saturation=1.04,vignette=PI/7[v];
[2]format=gbrp,split[p][q];[p]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,gblur=sigma=40,eq=brightness=-0.08[pb];[q]scale=-2:1080:flags=lanczos[pf];[pb][pf]overlay=(W-w)/2:0,scale=3840:2160,zoompan=z='1+0.0006*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=24,format=rgba,fade=in:st=0:d=1.1:alpha=1,fade=out:st=3.4:d=0.45:alpha=1,setpts=PTS+$A/TB[ph];
[v][ph]overlay=eof_action=pass[vp];[vp][1]overlay=format=auto,format=yuv420p,fade=out:st=$(python3 -c "print(238.8-$SS)"):d=0.8[o]" -map "[o]" -map 3:a -frames:v $n -c:v libx264 -preset ${PRE:-medium} -crf ${CRF:-19} -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
rm -rf "$T"
