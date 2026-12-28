"""cues.py <script.md> <recording> <transcripts folder s1.json...> <out folder> <plan.json>
Lays every line of the script at its place in the film: cues.js (times of all words), voice.wav, and the mouth's movement.
plan.json: {"start": s of line 1, "gap": normal pause, "pause": {"3": pause before line 3}}, all in seconds."""
import re,sys,json,difflib,subprocess,numpy as np
md,rec,tr,out,plan=sys.argv[1:6]; P=json.load(open(plan)); R=48000
L=[(m[1],m[2]) for l in open(md) if (m:=re.match(r'\d+\. \*\*(.+?)\*\*[^:]*: (.+)',l))]
def n(t):
    t=re.sub(r'[\u064B-\u0652\u0640]','',t.lower()); t=re.sub('[إأآ]','ا',t).replace('ة','ه').replace('ى','ي'); return re.sub(r'[^\w]','',t)
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',rec,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4'); T=P['start']; C=[]; put=[]
for i,(who,text) in enumerate(L,1):
    q=json.load(open(f'{tr}/s{i}.json')); s,e=q['s'],q['e']; W=[w for w in text.split() if n(w)]; A=q['w']; t=[None]*len(W)
    if i>1: T+=P['pause'].get(str(i),P['gap'])
    B={}; S=[[0]*(len(A)+1) for _ in range(len(W)+1)]
    for x in range(1,len(W)+1):
        for y in range(1,len(A)+1):
            k=difflib.SequenceMatcher(None,n(W[x-1]),n(A[y-1][1])).ratio(); S[x][y],B[x,y]=max((S[x-1][y],0),(S[x][y-1],1),(S[x-1][y-1]+(k if k>.5 else -1),2))
    x,y=len(W),len(A)
    while x and y:
        m=B[x,y]
        if m==2: t[x-1]=A[y-1][0]; x-=1; y-=1
        elif m==0: x-=1
        else: y-=1
    hit=sum(v is not None for v in t)/len(W); t[0]=s; c=np.cumsum([0]+[len(w)+1 for w in W]); kx=[c[j] for j in range(len(W)) if t[j] is not None]+[c[-1]]; ky=[t[j] for j in range(len(W)) if t[j] is not None]+[e]
    t=[float(np.interp(c[j],kx,ky)) if v is None else v for j,v in enumerate(t)]
    d=T-s; C.append(dict(who=who,s=round(T,2),e=round(e+d,2),w=[[round(v+d,2),w] for v,w in zip(t,W)])); put.append((s,e,T)); print(i,who,round(T,2),round(e+d,2),'match',round(hit,2),'| heard:',' '.join(w for _,w in A) if hit<.75 else ''); T=e+d
o=np.zeros(int((T+12)*R),'f4')
for s,e,t in put: p=a[max(0,int((s-.12)*R)):int((e+.25)*R)].copy(); k=int(.04*R); p[:k]*=np.linspace(0,1,k); p[-3*k:]*=np.linspace(1,0,3*k); j=int((t-min(s,.12))*R); o[j:j+len(p)]+=p
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','1','-i','-',out+'/voice.wav'],input=o.tobytes(),check=True)
b=R//25; v=np.array([np.sqrt((o[i:i+b]**2).mean()) for i in range(0,len(o)-b,b)]); v=np.convolve(np.minimum(1,v/np.percentile(v[v>.005],92)),[.25,.5,.25],'same')
open(out+'/cues.js','w').write('var CUES='+json.dumps(C,ensure_ascii=False)+',VOICE='+json.dumps([round(float(x),2) for x in v])+';'); print('last word ends',round(T,2))
