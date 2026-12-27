#!/bin/bash
# voice.sh <recording> <out.wav> : each spoken line cut from the recording and laid at its place in the film (seconds)
python3 - "$1" "$2" <<'P'
import sys,subprocess,numpy as np
R=48000;a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4');o=np.zeros(int(69*R),'f4')
for s,e,t in [(.2,4.68,4.0),(6.28,12.33,9.1),(13.86,15.14,16.2),(16.65,19.19,18.1),(20.8,24.36,22.6),(25.85,33.88,27.5),(35.47,36.67,36.1),(38.27,48.15,38.0),(49.57,50.85,48.9),(52.48,60.55,51.0)]:
    p=a[int((s-.12)*R):int((e+.25)*R)].copy();n=int(.04*R);p[:n]*=np.linspace(0,1,n);p[-3*n:]*=np.linspace(1,0,3*n);i=int((t-.12)*R);o[i:i+len(p)]+=p
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','1','-i','-','-c:a','pcm_s16le',sys.argv[2]],input=o.tobytes(),check=True)
P
