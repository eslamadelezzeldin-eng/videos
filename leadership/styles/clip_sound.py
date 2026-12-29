"""clip_sound.py <ev.json> <voice.wav of the whole episode> <out.wav> : the twenty seconds of voice with light effects"""
import sys,json,os,wave,subprocess
import numpy as np
ev,voice,outf=sys.argv[1:4]; Q=json.load(open(ev)); D=Q['T1']-Q['T0']; A=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../anim3d/wl')
src=open(A+'/sfx.py').read().replace("H=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(H+'/events.json'))",f"H={A!r}; E=dict(end={D+1.5})"); a=src.index('last={}'); exec(src[:a])
g={'cut':.5,'whoosh':.9,'off':1.2,'pop':.8,'thud':.6,'tick':.8}
for t,k in Q['CUTS']: F[k](max(.05,t-Q['T0']),g.get(k,.8))
for t in Q['HITS']: F['pop'](max(.05,t-Q['T0']),.9)
for t in Q.get('THUD',[]): F['thud'](max(.05,t-Q['T0']),.5)
fx=out[:int(D*SR)]*1.; fx*=.35/max(.35,np.abs(fx).max())
r=subprocess.run(['ffmpeg','-v','error','-ss',str(Q['T0']),'-t',str(D),'-i',voice,'-af','highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9','-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True).stdout; v=np.frombuffer(r,'<f4').reshape(-1,2).copy(); n=min(len(v),len(fx)); k=np.ones(n); m=int(.04*SR); k[:m]=np.linspace(0,1,m); m=int(.25*SR); k[-m:]=np.linspace(1,0,m); y=np.clip((v[:n]+fx[:n])*k[:,None],-.92,.92)
with wave.open(outf,'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y*32767).astype('<i2').tobytes())
