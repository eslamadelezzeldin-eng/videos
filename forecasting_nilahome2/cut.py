"""Cut the recording into build/v/p1..p50.wav; needs build/rec48.wav and build/rec.json (asr_rec.py). F = first piece of each line."""
import json,soundfile as sf
R=json.load(open('build/rec.json')); x,sr=sf.read('build/rec48.wav')
F=[0,2,3,5,8,12,16,17,19,22,23,25,28,32,34,36,39,42,45,48,50,54,57,58,60,64,66,69,72,78,81,83,85,88,91,97,101,103,106,109,111,115,117,119,121,122,123,128,131,133,len(R)]
for i,(a,b) in enumerate(zip(F,F[1:]),1):
    s,e=max(0,R[a][0]-.08),min(R[b-1][1]+.2,(R[b][0]-.05) if b<len(R) else 1e9); sf.write(f'build/v/p{i}.wav',x[int(s*sr):int(e*sr)],sr,subtype='FLOAT')
    if b-a>1: print(f'p{i}',' '.join(f'{(R[k][0]-s)/(e-s):.2f}-{(R[k][1]-s)/(e-s):.2f}' for k in range(a,b)))
