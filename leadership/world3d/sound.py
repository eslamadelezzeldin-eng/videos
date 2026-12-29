"""sound.py <events.json> <logo sound.wav> <out.wav> : music at the opening and the closing, and light scene sounds between; instruments from anim3d/wl/sfx.py"""
import sys,re,wave,json,os
import numpy as np
evf,logo,out_f=sys.argv[1:4]; Q=json.load(open(evf)); X=dict(logo=Q['LOGO']); A=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../anim3d/wl'); src=open(A+'/sfx.py').read(); END=X['logo']+8.4
src=src.replace("H=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(H+'/events.json'))",f"H={A!r}; E=dict(end={END})"); a=src.index('last={}'); m0=src.index('hz=lambda m'); m1=src.index('chord(.1,5.2'); P1,P2=src[:a],src[m0:m1]; exec(P1); exec(P2)
MAP={'drop':('pop',.55),'pop':('pop',.5),'thud':('thud',.4),'tick':('tick',.8),'whoosh':('whoosh',.8),'off':('off',1.1),'grand':('grand',.8),'cheer':('cheer',.45)}
ev=[(t+.12*(k=='drop'),MAP[k][0],MAP[k][1]) for t,k in Q['ev'] if k in MAP]+[(t,'cut',.8) for t in Q['IRIS']]+[(t+.1,'chapter',.9) for t in Q['CARDS']]
last={}
for t,k,g in sorted(ev,key=lambda q:q[0]):
    if t<last.get(k,-9)+(.09 if k in('pop','tick','thud') else .2) or t>END-.5: continue
    last[k]=t; F[k](max(.05,t),g)
bed(5.6,Q['CARDS'][0]-24,60,260,.014,.3,.8); bed(244.6,264.8,60,260,.014,.3,.8)
chord(.1,3.0,(36,48,55,64,71,74),.028); chord(2.9,3.2,(41,53,57,60,64,72),.026); [harp(m,.35+j*.19,.045,-.5+j*.14) for j,m in enumerate((60,64,67,71,74,79,83,86))]; [harp(m,3.1+j*.17,.045,.5-j*.14) for j,m in enumerate((65,69,72,76,79,84,88))]
[chord(254+i*4.6,5.2,ms,.011) for i,ms in enumerate([(41,53,57,60,64),(36,48,55,60,64,67)])]; [chord(265.3+i*4.0,4.7,ms,.013) for i,ms in enumerate([(45,57,60,64,67),(41,53,57,60,64,69)])]
w=wave.open(logo); L=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32767.; i=int(X['logo']*SR); n=min(len(L),len(out)-i); assert w.getframerate()==SR; out[i:i+n]+=L[:n]*.62
out=out[:int(END*SR)]; pk=np.abs(out).max(); out*=.9/max(.9,pk)
with wave.open(out_f,'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out*32767).astype('<i2').tobytes())
print('peak',round(float(pk),2),'secs',len(out)/SR)
