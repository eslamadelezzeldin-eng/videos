"""Cut the user's recording into script lines: monotone match of recording pieces to script.txt.
usage: cut_voice.py <recording> ; needs build/rec.json from asr_rec.py ; writes build/v/<id>.wav"""
import sys,re,json,difflib,subprocess,numpy as np,soundfile as sf
def norm(x):
    x=re.sub('[\u064b-\u0652\u0640]','',x); x=re.sub('[إأآ]','ا',x).replace('ة','ه').replace('ى','ي').replace('ظ','ض'); return re.sub(r'[^\w]','',x).lower()
R=json.load(open('build/rec.json')); L=[]
for l in open('script.txt'):
    if re.match(r'[a-z]\d+\|',l): i,sp,x=l.strip().split('|',2); a,_,b=x.partition('||'); L.append((i,sp,norm(a),norm(b or a)))
n,m=len(L),len(R); INF=-1e9; D=np.full((n+1,m+1),INF); B=np.zeros((n+1,m+1),int); D[0,0]=0; tot=R[-1][1]-R[0][0]; ch=sum(len(l[2]) for l in L)
for i in range(1,n+1):
    for j in range(i,m+1):
        for k in range(max(i-1,j-9),j):
            if D[i-1,k]<=INF/2: continue
            h=norm(''.join(p[3] for p in R[k:j])); q=max(difflib.SequenceMatcher(None,h,t,autojunk=False).ratio() for t in L[i-1][2:]); d=R[j-1][1]-R[k][0]; e=len(L[i-1][2])/ch*tot*.85
            g=(R[k][0]-R[k-1][1]) if k else 1
            s=D[i-1,k]+q-.25*abs(np.log(d/e))+.15*min(g,1.5)*(1 if i>1 and L[i-2][1]!=L[i-1][1] else .4)
            if s>D[i,j]: D[i,j]=s; B[i,j]=k
j=m; out=[]
for i in range(n,0,-1): k=B[i,j]; out.append((L[i-1][0],k,j)); j=k
sf_=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout; x=np.frombuffer(sf_,'f4'); sr=48000; C={}
# the average is read as 35 at 207.1-208.4 s; the right value is 53, so drop the word (53 stays on screen)
x=x.copy(); x[int(207.05*sr):int(208.45*sr)]=0; DROP=(207.35,208.35)
for i,k,j in out[::-1]:
    a,b=R[k][0],R[j-1][1]; lo=max(R[k-1][1]+.03 if k else 0,a-.07); hi=min(R[j][0]-.03 if j<m else 1e9,b+.16); y=x[int(lo*sr):int(hi*sr)]; y=np.concatenate([x[int(lo*sr):int(DROP[0]*sr)],x[int(DROP[1]*sr):int(hi*sr)]]) if lo<DROP[0]<hi else y; sf.write(f'build/v/{i}.wav',y,sr,subtype='FLOAT'); C[i]=(round(lo,2),round(hi,2)); h=' '.join(p[3] for p in R[k:j]); q=max(difflib.SequenceMatcher(None,norm(h),t,autojunk=False).ratio() for l in L if l[0]==i for t in l[2:])
    if q<.72: print(i,round(q,2),C[i],h)
json.dump(C,open('cuts.json','w')); print(len(C),'lines')
