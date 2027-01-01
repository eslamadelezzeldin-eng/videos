# the short cut of the risk part: the sets of riskshow.py retimed, the narration says only the four names, then the table.
# python riskcut.py frames RENDERED OUT N | python riskcut.py voice IN.wav OUT.wav
import numpy as np,sys,os
# (second of the cut, second of riskshow.py): the actions run a little faster, the holds are skipped through
SETS=[[(0,0),(7.,6.0),(10.6,12.),(11.8,18.),(15.,23.5)],[(15.,23.6),(19.1,29.6),(19.8,32.7),(23.,37.35)],[(23.,37.45),(26.7,42.5),(27.5,45.3),(31.,49.85)],[(31.,49.95),(34.2,54.),(35.,57.35),(39.,62.4),(40.2,63.45)]]
def sm(k): # monotone cubic through the knots
    x,y=np.array(k,float).T; h=np.diff(x); d=np.diff(y)/h; m=np.r_[d[0],[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d,d[1:])],d[-1]]
    def f(t):
        t=min(max(t,x[0]),x[-1]); i=min(np.searchsorted(x,t,'right')-1,len(h)-1); u=(t-x[i])/h[i]
        return float((1+2*u)*(1-u)**2*y[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*y[i+1]+u*u*(u-1)*h[i]*m[i+1])
    return f
FS=[(k,sm(k)) for k in SETS]
def src(t): return next((f for k,f in FS if t<k[-1][0]-1e-6 and (k is SETS[-1] or t<k[-1][0]-1e-6)),FS[-1][1])(t)
_T=np.arange(0,40.2,1/48); _S=np.array([src(t) for t in _T])
def cut(s): return float(_T[abs(_S-s).argmin()]) # second of the cut that shows second s of riskshow.py
# (start, end) in the recording, second of the cut
VOICE=[(.15,6.62,.3),(8.17,11.02,7.2),(30.92,33.72,15.12),(49.42,54.98,23.15),(66.17,69.12,31.25),(83.55,89.22,39.1)]
if __name__=='__main__':
    if sys.argv[1]=='frames':
        R,O,N=os.path.abspath(sys.argv[2]),sys.argv[3],int(sys.argv[4]); os.makedirs(O,exist_ok=True); last=max(int(f[:5]) for f in os.listdir(R) if f[:5].isdigit() and not os.path.islink(R+'/'+f))
        for i in range(N):
            p='%s/%05d.jpg'%(O,i)
            if os.path.islink(p): os.unlink(p)
            os.symlink('%s/%05d.jpg'%(R,min(last,round(src(i/24)*24))),p)
    else:
        import subprocess,wave; sr=44100; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-ar',str(sr),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32); o=np.zeros(int((VOICE[-1][2]+VOICE[-1][1]-VOICE[-1][0]-.3+.05)*sr),np.float32); f=int(.02*sr)
        for a,b,t in VOICE: y=x[int(a*sr):int(b*sr)].copy(); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); i=int((t-.3)*sr); o[i:i+len(y)]+=y
        with wave.open(sys.argv[3],'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes())
