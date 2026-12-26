"""Playful light backing track + effects timed to the scenes, ducked under the voice -> build/mix.wav"""
import json,numpy as np,soundfile as sf
from pathlib import Path
B=Path(__file__).parent/'build'; SR=48000; TL=json.load(open(B/'timeline.json')); v,_=sf.read(B/'voice.wav'); N=int(TL['total']*SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]
rng=np.random.default_rng(2); mus=np.zeros(N); fx=np.zeros(N)
def add(b,s,t,g):
    i=int(t*SR); 
    if 0<=i<N: s=s[:N-i]; b[i:i+len(s)]+=s*g
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=.5):
    t=np.arange(int(d*SR))/SR; f=hz(m); x=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+4*k))/k**1.6 for k in(1,2,3,4)); x[:96]*=np.linspace(0,1,96); return x*np.minimum(1,(d-t)/.03)
def bass(m,d=.42):
    t=np.arange(int(d*SR))/SR; x=np.sin(2*np.pi*hz(m)*t)+.25*np.sin(4*np.pi*hz(m)*t); return x*np.minimum(1,t/.01)*np.exp(-t*4)*np.minimum(1,(d-t)/.05)
def shk():
    n=int(.06*SR); return np.diff(rng.standard_normal(n+1))*np.exp(-np.arange(n)/SR*70)
bt=60/104; ch=[(48,[60,64,67,71]),(45,[60,64,69,72]),(41,[60,65,69,72]),(43,[59,62,67,74])]; PL={m:pluck(m) for m in range(55,90)}; BS={m:bass(m) for m in range(36,56)}
mel=[4,None,2,None,3,None,None,1, 4,None,3,2,None,1,None,None]
for bar in range(int(TL['total']/(4*bt))+1):
    r,cd=ch[(bar//2)%4]; t0=bar*4*bt; full=(bar//8)%4!=3
    add(mus,BS[r],t0,.5); add(mus,BS[r+7 if r+7<56 else r],t0+2*bt,.38)
    for q in range(8):
        sw=.06*bt if q%2 else 0; t=t0+q*bt/2+sw
        if q%2 or q in(0,4): add(mus,PL[cd[(q*3+bar)%4]],t,.17)
        if full and q%2: add(mus,shk(),t,.03)
        k=mel[(bar%2)*8+q]
        if full and k and bar%4<2: add(mus,PL[cd[k-1]+12],t,.13)
def whoosh(d=.7):
    n=int(d*SR); x=rng.standard_normal(n); F=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR); F*=np.exp(-((np.log(f+1)-np.log(900))/.7)**2); x=np.fft.irfft(F,n); return x/np.abs(x).max()*np.sin(np.pi*np.linspace(0,1,n))**2
def pop(f=520):
    t=np.arange(int(.14*SR))/SR; return np.sin(2*np.pi*(f*t+f*.02*(1-np.exp(-t*30))*3))*np.exp(-t*34)*np.minimum(1,t/.004)
def bells(ns,g=.09):
    o=np.zeros(int(1.5*SR))
    for i,m in enumerate(ns):
        t=np.arange(int(.9*SR))/SR; j=int(i*.09*SR); o[j:j+len(t)]+=(np.sin(2*np.pi*hz(m)*t)+.4*np.sin(2*np.pi*hz(m)*2.76*t)*np.exp(-t*8))*np.exp(-t*5)*np.minimum(1,t/.003)
    return o
def womp():
    o=[]; 
    for m,d in((58,.24),(57,.24),(56,.24),(55,.7)):
        t=np.arange(int(d*SR))/SR; f=hz(m)*(1+.02*np.sin(2*np.pi*6*t)*(d>.5)); p=2*np.pi*np.cumsum(f)/SR; o.append(sum(np.sin(p*k)/k**1.5 for k in(1,2,3,4,5))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.06))
    return np.concatenate(o)
def keys(d):
    o=np.zeros(int(d*SR)); t=0
    while t<d-.05: n=int(.02*SR); i=int(t*SR); o[i:i+n]+=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*260)*rng.uniform(.5,1); t+=rng.uniform(.07,.14)
    return o
L={l['id']:l for l in TL['lines']}; at=lambda i,f=0:L[i]['s']+(L[i]['e']-L[i]['s'])*f
for s in TL['scenes'][1:]: add(fx,whoosh(),s['s']-.35,.10)
C=lambda s:[(x.split('@')[0],float(x.split('@')[1])) for x in s.split()]
for i,f in C('p5@.22 p5@.58 p7@.22 p7@.68 p9@.42 p9@.75 p11@.12 p12@.35 p14@.25 p15@.5 p15@.72 p16@.45 p18@.15 p22@.42 p22@.62 p22@.8 p24@.25 p25@.35 p27@.05 p28@.3 p29@.42 p32@.3 p33@.5 p35@.35 p35@.56 p35@.7 p35@.85 p40@.3 p44@.4 p47@.15 p47@.3 p47@.48 p47@.7 p47@.87 p48@.35'): add(fx,pop(460+rng.uniform(0,160)),at(i,f),.13)
for i,f in C('p5@.6 p13@.78 p25@.68 p29@.1 p32@.7 p37@.12 p37@.6 p50@.97'): add(fx,bells([72,76,79,84]),at(i,f),.05)
for i,f in C('p3@.97 p27@.97 p43@.15'): add(fx,womp(),at(i,f),.022)
for i,f in C('p4@0 p17@0 p30@0'): add(fx,bells([84,83,80,79,76]),max(0,at(i,f)-.4),.03)
for i,f in C('p6@.22 p6@.36 p6@.52 p6@.62 p6@.8 p6@.9 p13@.15 p13@.3 p13@.5 p16@.02 p16@.2 p19@.4 p21@.3 p21@.39 p21@.6 p21@.76 p21@.9 p26@.15 p26@.25 p26@.36 p28@.6 p28@.9 p31@.55 p31@.75 p34@.02 p34@.14 p35@.06 p36@.16 p36@.76 p36@.93 p39@.42 p39@.6 p41@0 p41@.12 p41@.34 p41@.67 p42@.1 p42@.9 p43@0'): add(fx,pop(1500)[:1800],at(i,f),.16)
add(fx,keys(.35),at('p36',.35),.035); add(fx,keys(.7),at('p41',.49),.035); add(fx,keys(.3),at('p42',.58),.035)
# duck music under speech
w=int(.02*SR); e=np.sqrt(np.convolve(v**2,np.ones(w)/w,'same'))>.01; n=int(.35*SR); env=np.convolve(e.astype(float),np.ones(n)/n,'same'); g=1-.55*np.clip(env*2,0,1)
t=np.arange(N)/SR; fade=np.minimum(1,np.minimum(t/1.2,(TL['total']-t)/2.5)).clip(0,1); mus/=np.sqrt((mus**2).mean())
m=mus*.026*g*fade; d=int(.011*SR); left=v+fx+m; right=v+fx+np.concatenate([np.zeros(d),m[:-d]])
o=np.stack([left,right],1); print('peak',np.abs(o).max()); o=np.tanh(o*1.15)/1.15 if np.abs(o).max()>.9 else o; sf.write(B/'mix.wav',o,SR)
