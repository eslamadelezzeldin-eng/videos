# check_sync.py <film.mp4> <voice.mp3> <summaries.mp3> : is the recorded voice where it should be after every insertion?
import json,sys,subprocess,math,numpy as np
q,v,s=sys.argv[1:]; R=8000; rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4')
a,b,c=map(rd,(q,v,s)); M=json.load(open('log_meta.json')); P=json.load(open('pages.json')); S=json.load(open('../src/sums.json')); add=0
def lag(x,y,t,u,w=6):
    A=x[int(t*R)-R:int((t+w)*R)+R]; B=y[int(u*R):int((u+w)*R)]; n=2**18; k=np.fft.irfft(np.fft.rfft(A,n)*np.conj(np.fft.rfft(B,n)),n)[:2*R]; i=int(k.argmax()); return round((i-R)/R*1000,1), round(float(k[i]/np.linalg.norm(B)/np.linalg.norm(A[i:i+len(B)])),2)
print('start',lag(a,b,20,20))
for n,(i,_,d) in enumerate(P):
    t=math.ceil(M[i][0]*25-.01)/25; g=t+add; e=S[n]; r=lag(a,c,g+e['lead']+1,e['a']+1,8) if 'a' in e else None; m=lag(a,b,g-1,t-1,1.25); left=lag(a,b,g+d,t,.25) if n in(1,2,5,8) else None; add+=d; print('page',n+1,'last word',m,'left over after page',left,'summary',r,'| film after it',lag(a,b,t+add+6,t+6))
