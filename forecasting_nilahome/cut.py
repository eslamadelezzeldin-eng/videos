"""Cut the recording into build/v/n1..n52.wav; needs build/rec48.wav and build/rec.json (asr_rec.py). F = first piece of each line."""
import json,soundfile as sf
R=json.load(open('build/rec.json')); x,sr=sf.read('build/rec48.wav')
F=[0,1,2,5,6,8,12,14,15,16,18,20,24,27,33,37,38,41,43,47,52,57,59,61,64,68,70,73,78,80,84,87,91,93,95,98,100,104,106,110,112,116,118,119,123,126,128,130,137,140,141,143,len(R)]
for i,(a,b) in enumerate(zip(F,F[1:]),1):
    s,e=max(0,R[a][0]-.08),min(R[b-1][1]+.2,(R[b][0]-.05) if b<len(R) else 1e9); sf.write(f'build/v/n{i}.wav',x[int(s*sr):int(e*sr)],sr,subtype='FLOAT')
    if b-a>1: print(f'n{i}',' '.join(f'{(R[k][0]-s)/(e-s):.2f}-{(R[k][1]-s)/(e-s):.2f}' for k in range(a,b)))
