"""Cut the recording into build/v/<line>.wav, long pauses inside a line shortened. Needs build/rec48.wav and build/rec.json (asr_rec.py). F = first piece of each line, in script order."""
import json,re,numpy as np,soundfile as sf
R=json.load(open('build/rec.json')); x,sr=sf.read('build/rec48.wav'); ID=[l.split('|')[0] for l in open('script.txt') if re.match(r'[a-z]\d+\|',l)]
F=[0,3,5,6,7,9,11,15,17,18,23,24,26,28,30,31,34,40,45,47,50,52,54,60,61,64,66,71,73,75,78,84,85,90,92,95,97,100,102,106,108,110,112,114,116,119,120,123,124,128,132,133,139,142,145,147,len(R)]
assert len(F)==len(ID)+1; MAX=.36
for i,a,b in zip(ID,F,F[1:]):
    y=[]; st=[]; n=0
    for k in range(a,b):
        s=R[k][0]-(.07 if k==a else min(.12,(R[k][0]-R[k-1][1])/2)); e=R[k][1]+(.2 if k==b-1 else min(MAX-.12,(R[k+1][0]-R[k][1])/2))
        if k+1<len(R): e=min(e,R[k+1][0]-.03)
        q=x[int(max(0,s)*sr):int(e*sr)].copy(); f=int(.006*sr); q[:f]*=np.linspace(0,1,f); q[-f:]*=np.linspace(1,0,f); st.append((n+(R[k][0]-s)*sr,R[k][3])); y.append(q); n+=len(q)
    if i=='g5': y=[np.concatenate(y)[int(2.80*sr):]]  # Like and Subscribe are in the channel's outro
    sf.write(f'build/v/{i}.wav',np.concatenate(y),sr,subtype='FLOAT'); print(i,f'{n/sr:.2f}s',' '.join(f'{p/n:.2f}:{t[:14].strip()}' for p,t in st))
