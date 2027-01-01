# the short cut of the risk part: the sets of riskshow.py retimed, the narration says only the four names, then the table.
# python riskcut.py frames RENDERED OUT N | python riskcut.py voice IN.wav OUT.wav
import numpy as np,sys,os
# (second of the cut, second of riskshow.py): each set stops before its answer: only the risk is shown, the answers are in the table
SETS=[[(0,1.2),(4.7,6.1),(9.6,12.),(11.2,14.6)],[(11.2,23.6),(17.7,31.2)],[(17.7,37.5),(24.4,44.5)],[(24.4,49.95),(31.,56.),(32.2,56.5)]]
def sm(k): # monotone cubic through the knots
    x,y=np.array(k,float).T; h=np.diff(x); d=np.diff(y)/h; m=np.r_[d[0],[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d,d[1:])],d[-1]]
    def f(t):
        t=min(max(t,x[0]),x[-1]); i=min(np.searchsorted(x,t,'right')-1,len(h)-1); u=(t-x[i])/h[i]
        return float((1+2*u)*(1-u)**2*y[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*y[i+1]+u*u*(u-1)*h[i]*m[i+1])
    return f
FS=[(k,sm(k)) for k in SETS]
def src(t): return next((f for k,f in FS if t<k[-1][0]-1e-6 and (k is SETS[-1] or t<k[-1][0]-1e-6)),FS[-1][1])(t)
_T=np.arange(0,32.2,1/48); _S=np.array([src(t) for t in _T])
def cut(s): i=abs(_S-s).argmin(); return float(_T[i]) if abs(_S[i]-s)<.1 else None # second of the cut that shows second s of riskshow.py, None if it is left out
# (start, end) in the recording, second of the cut
VOICE=[(2.72,6.62,.3),(8.17,11.02,4.9),(30.92,33.72,11.4),(49.42,54.98,17.9),(66.17,69.12,24.6),(83.55,89.22,31.1)]
IN,OUT,CUE=[4.9,11.4,17.9,24.6],[10.55,17.05,23.75,30.3],[33.8,34.3,34.6,35.,35.8] # names in, names to their slots, columns of the table (as in riskcut.html)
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
