"""Transcribe a recording piece by piece (split at silences). usage: asr_rec.py <models> <shard> <n>"""
import sys,json,numpy as np,soundfile as sf,sherpa_onnx as s
M,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); x,sr=sf.read('build/rec16.wav'); h=160
e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); on=e>.012; seg=[]; i=0
while i<len(on):
    if on[i]:
        j=i; q=0
        while j<len(on) and q<28: q=0 if on[j] else q+1; j+=1
        a,b=i,j-q
        if b-a>8: seg.append((a/100,b/100))
        i=j
    else: i+=1
w=M+'/sherpa-onnx-whisper-turbo/turbo-'; r=s.OfflineRecognizer.from_whisper(encoder=w+'encoder.int8.onnx',decoder=w+'decoder.int8.onnx',tokens=w+'tokens.txt',language='ar',num_threads=1); o=[]
for q,(a,b) in enumerate(seg):
    if q%n!=k: continue
    y=x[int(max(0,a-.08)*sr):int((b+.12)*sr)]; y=np.concatenate([np.zeros(1600),y,np.zeros(3200)]).astype('float32'); st=r.create_stream(); st.accept_waveform(16000,y); r.decode_stream(st)
    c=y-y.mean(); p=[]
    for z in range(0,len(c)-800,800):
        v=c[z:z+800]
        if v.std()>.03: ac=np.correlate(v,v,'full')[799:]; p.append(16000/(40+np.argmax(ac[40:266])))
    o.append([a,b,round(float(np.median(p))) if p else 0,st.result.text])
json.dump(o,open(f'build/rec{k}.json','w'),ensure_ascii=False)
