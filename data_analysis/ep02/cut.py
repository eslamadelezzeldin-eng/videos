"""Cut the recording into build/v/<line>.wav, long pauses inside a line shortened. Needs build/rec48.wav and build/rec.json (asr_rec.py). F = first piece of each line, in script order."""
import json,re,numpy as np,soundfile as sf
R=json.load(open('build/rec.json')); x,sr=sf.read('build/rec48.wav'); ID=[l.split('|')[0] for l in open('script.txt') if re.match(r'[a-z]\d+\|',l)]
F=[0,2,4,5,7,9,11,14,16,17,21,22,25,27,31,34,35,37,39,43,44,49,52,53,55,57,64,66,69,72,74,77,79,82,84,85,86,90,93,94,95,98,100,104,105,106,108,109,110,114,118,120,123,125,127,130,131,len(R)]
assert len(F)==len(ID)+1; MAX=.36
for i,a,b in zip(ID,F,F[1:]):
    y=[]; st=[]; n=0
    for k in range(a,b):
        s=R[k][0]-(.07 if k==a else min(.12,(R[k][0]-R[k-1][1])/2)); e=R[k][1]+(.2 if k==b-1 else min(MAX-.12,(R[k+1][0]-R[k][1])/2))
        if k+1<len(R): e=min(e,R[k+1][0]-.03)
        q=x[int(max(0,s)*sr):int(e*sr)].copy(); f=int(.006*sr); q[:f]*=np.linspace(0,1,f); q[-f:]*=np.linspace(1,0,f); st.append((n+(R[k][0]-s)*sr,R[k][3])); y.append(q); n+=len(q)
    if i=='a18': y=[np.concatenate(y)[int(3.20*sr):]]  # Like and Subscribe are in the channel's outro
    sf.write(f'build/v/{i}.wav',np.concatenate(y),sr,subtype='FLOAT'); print(i,f'{n/sr:.2f}s',' '.join(f'{p/n:.2f}:{t[:14].strip()}' for p,t in st))
