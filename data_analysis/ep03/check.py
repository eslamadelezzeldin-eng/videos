"""Is the voice in the finished film where the timeline says? Shift (ms) and match for every line. usage: check.py <film>"""
import sys,json,subprocess,numpy as np,soundfile as sf
from scipy.signal import correlate,resample_poly
subprocess.run(f'ffmpeg -v error -y -i {sys.argv[1]} -vn -ac 1 -ar 8000 build/chk/f.wav',shell=True,check=True)
f,_=sf.read('build/chk/f.wav'); bad=0; W=[]
for l in json.load(open('build/timeline.json'))['lines']:
    if l['sp']=='-': continue
    y,sr=sf.read(f"build/v/{l['id']}.wav"); y=resample_poly(y,1,sr//8000); i=int(l['s']*8000); m=2400; z=f[max(0,i-m):i+len(y)+m]; k=correlate(z,y,'valid'); n=np.sqrt(np.convolve(z**2,np.ones(len(y)),'valid')*(y**2).sum()) if len(y)<9000 else np.sqrt((z**2).sum()*(y**2).sum()); q=k/n; j=int(q.argmax()); W.append(((j-min(i,m))/8,float(q[j]),l['id']))
print('lines',len(W),'max shift ms',max(abs(w[0]) for w in W),'weakest match',sorted((round(w[1],2),w[2]) for w in W)[:5])
