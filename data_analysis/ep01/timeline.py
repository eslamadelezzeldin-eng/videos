"""Place every spoken line on the timeline, mix nothing yet: build/timeline.json + build/voice.wav"""
import re,json,numpy as np,soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly
H=Path(__file__).parent; V=H/'build/v'; SR=48000; FPS=25
t=.8; lines=[]; scenes=[]; clips=[]; prev=None
fake=[]
for l in (H/'script.txt').read_text().splitlines():
    if l.startswith('=='):
        if scenes: t+=.55; scenes[-1]['e']=t; t+=.65
        scenes.append(dict(id=l[3:].split('|')[0].strip(),s=t-(.65 if len(scenes) else .8))); prev=None
    elif re.match(r'-\d',l): t+=float(l[1:]); lines.append(dict(id='pause%d'%len(lines),sp='-',s=t-float(l[1:]),e=t,cap=''))
    elif re.match(r'[a-z]\d+\|',l):
        id,sp,x=l.split('|',2); say,_,cap=x.partition('||')
        if prev: t+=.5 if prev!=sp else .36
        f=V/f'{id}.wav'
        if f.exists():
            y,sr=sf.read(f); y=y if sr==SR else resample_poly(y,SR//100,sr//100); y=y*(.09/np.sqrt((y[np.abs(y)>.02]**2).mean()))
            n=int(.012*SR); y[:n]*=np.linspace(0,1,n); y[-n*3:]*=np.linspace(1,0,n*3)
        else: y=np.zeros(int(max(1.1,len(say)*.071)*SR)); fake.append((t,t+len(y)/SR))
        clips.append((t,y)); lines.append(dict(id=id,sp=sp,s=round(t,3),e=round(t+len(y)/SR,3),cap=(cap or say).strip())); t+=len(y)/SR; prev=sp
t+=.8; scenes[-1]['e']=t
out=np.zeros(int(t*SR)+SR)
for s,y in clips: i=int(s*SR); out[i:i+len(y)]+=y
sf.write(H/'build/voice.wav',np.clip(out,-.98,.98),SR)
N=int(t*FPS); k=SR//FPS; amp=[round(float(min(1,np.sqrt((out[i*k:i*k+k]**2).mean())/.13)),2) for i in range(N)]
# lines not recorded yet: the mouths still move
for a,b in fake:
    for i in range(int(a*FPS),min(N,int(b*FPS))): amp[i]=round(float(max(0,.45+.4*np.sin(i*1.9)*np.sin(i*.47+1))),2)
json.dump(dict(total=t,frames=N,fps=FPS,scenes=scenes,lines=lines,amp=amp),open(H/'build/timeline.json','w'),ensure_ascii=False)
print(len(fake),'lines without a recording;',f'{t/60:.2f} min',N,'frames')
