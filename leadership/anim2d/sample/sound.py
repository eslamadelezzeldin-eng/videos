"""sound.py <out.wav> <logo sound.wav> : music and scene sounds of the one-minute sample (seconds of the film); the instruments come from anim3d/wl/sfx.py"""
import sys,re,wave,json,os
import numpy as np
out_f,logo=sys.argv[1:3]; A=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../anim3d/wl'); src=open(A+'/sfx.py').read(); END=69.2
src=src.replace("H=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(H+'/events.json'))",f"H={A!r}; E=dict(end={END})"); a=src.index('last={}'); m0=src.index('hz=lambda m'); m1=src.index('chord(.1,5.2'); P1,P2=src[:a],src[m0:m1]; exec(P1); exec(P2)
chord(.1,3.9,(36,48,55,64,71,74),.03); [harp(m,.4+j*.2,.05,-.5+j*.14) for j,m in enumerate((60,64,67,71,74,79,83,86))]
ev=[(3.15,'whoosh',1.6),(6.0,'pop',1),(9.45,'whoosh',.8),(10.7,'dull',1.1),(12.5,'dull',.9),(14.2,'dull',.7),(12.9,'pop',1),(15.78,'off',1.2),(17.7,'tick',1),(18.5,'pop',1),(20.75,'solo',1),(21.5,'swell',1),(23.4,'swell',1.1),(22.0,'pop',1),
(24.3,'cut',1),(24.75,'grand',1),(25.0,'pop',1),(25.45,'pop',1),(27.2,'cut',1),(29.6,'gem',1),(33.75,'grand',1),(34.2,'pop',1),(35.65,'whoosh',.5),(37.85,'cut',1),(39.75,'pop',1),(41.05,'pop',1),(42.1,'gem',0),(43.25,'gem',1),(45.1,'gem',2),(46.95,'gem',4),(48.45,'whoosh',.5),(50.5,'chapter',1),(52.2,'pop',1),(54.15,'grand',1),(55.6,'pop',1),(56.15,'pop',1),(59.65,'whoosh',1.1),(60.35,'whoosh',.6)]+[(31.42+i*.1,'thud',.35) for i in range(24)]+[(31.6+i*.09,'tick',.7) for i in range(24)]
for t,k,g in ev: F[k](t,g)
chord(51.2,5.2,(41,53,57,60,64),.012); chord(55.6,5.4,(36,48,55,60,64,67),.014)
w=wave.open(logo); L=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32767.; i=int(60.8*SR); n=min(len(L),len(out)-i); assert w.getframerate()==SR; out[i:i+n]+=L[:n]*.62
out=out[:int(END*SR)]; pk=np.abs(out).max(); out*=.9/max(.9,pk)
with wave.open(out_f,'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out*32767).astype('<i2').tobytes())
print('peak',round(float(pk),2),'secs',len(out)/SR)
