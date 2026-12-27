"""Cut the recording into build/v/<line>.wav, long pauses inside a line shortened. Needs build/rec48.wav and build/rec.json (asr_rec.py). F = first piece of each line, in script order."""
import json,re,numpy as np,soundfile as sf
R=json.load(open('build/rec.json')); x,sr=sf.read('build/rec48.wav'); ID=[l.split('|')[0] for l in open('script.txt') if re.match(r'[ab]\d+\|',l)]
F=[0,2,3,4,6,9,12,15,17,18,21,26,28,30,35,38,40,43,46,48,56,58,61,66,69,70,72,74,76,77,80,82,83,85,86,91,92,96,98,99,100,101,104,106,110,112,117,118,121,123,124,len(R)]
assert len(F)==len(ID)+1; MAX=.36
for i,a,b in zip(ID,F,F[1:]):
    y=[]; st=[]; n=0
    for k in range(a,b):
        s=R[k][0]-(.07 if k==a else min(.12,(R[k][0]-R[k-1][1])/2)); e=R[k][1]+(.2 if k==b-1 else min(MAX-.12,(R[k+1][0]-R[k][1])/2))
        if k+1<len(R): e=min(e,R[k+1][0]-.03)
        q=x[int(max(0,s)*sr):int(e*sr)].copy(); f=int(.006*sr); q[:f]*=np.linspace(0,1,f); q[-f:]*=np.linspace(1,0,f); st.append((n+(R[k][0]-s)*sr,R[k][3])); y.append(q); n+=len(q)
    sf.write(f'build/v/{i}.wav',np.concatenate(y),sr,subtype='FLOAT'); print(i,f'{n/sr:.2f}s',' '.join(f'{p/n:.2f}:{t[:14].strip()}' for p,t in st))
