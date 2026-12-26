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
for i,f in C('n1@.42 n5@.05 n6@.22 n6@.51 n9@.35 n9@.47 n9@.59 n9@.71 n9@.83 n10@.1 n12@.3 n17@.1 n18@.15 n20@.05 n23@.05 n28@.42 n28@.55 n28@.7 n29@.12 n32@.2 n32@.29 n32@.38 n32@.47 n32@.56 n33@.4 n34@.35 n38@.35 n39@.2 n39@.45 n40@.2 n45@.2 n45@.72 n48@.13 n48@.26 n48@.36 n48@.48 n48@.6 n48@.75 n48@.88 n49@.2'): add(fx,pop(460+rng.uniform(0,160)),at(i,f),.13)
for i,f in C('n5@.1 n17@.84 n22@.1 n35@.1 n37@.75 n41@.79 n47@.84 n52@.6'): add(fx,bells([72,76,79,84]),at(i,f),.05)
for i,f in C('n13@.45 n39@.6 n46@.5'): add(fx,womp(),at(i,f),.022)
for i,f in C('n3@.75 n51@0'): add(fx,bells([84,83,80,79,76]),max(0,at(i,f)-.4),.03)
for i,f in C('n11@.66 n11@.8 n14@.22 n14@.3 n14@.4 n15@.22 n15@.34 n20@.2 n20@.46 n20@.7 n21@.18 n21@.3 n21@.41 n21@.5 n21@.61 n21@.69 n21@.78 n21@.87 n25@.1 n25@.18 n25@.3 n25@.4 n25@.65 n25@.72 n31@.4 n31@.48 n31@.54 n31@.6 n31@.66 n31@.71 n31@.77 n31@.82 n31@.89 n31@.94 n37@.21 n37@.4 n41@.05 n41@.35 n44@.32'): add(fx,pop(1500)[:1800],at(i,f),.16)
add(fx,keys(.5),at('n21',.88),.035); add(fx,keys(.6),at('n41',.38),.035)
# duck music under speech
w=int(.02*SR); e=np.sqrt(np.convolve(v**2,np.ones(w)/w,'same'))>.01; n=int(.35*SR); env=np.convolve(e.astype(float),np.ones(n)/n,'same'); g=1-.55*np.clip(env*2,0,1)
t=np.arange(N)/SR; fade=np.minimum(1,np.minimum(t/1.2,(TL['total']-t)/2.5)).clip(0,1); mus/=np.sqrt((mus**2).mean())
m=mus*.026*g*fade; d=int(.011*SR); left=v+fx+m; right=v+fx+np.concatenate([np.zeros(d),m[:-d]])
o=np.stack([left,right],1); print('peak',np.abs(o).max()); o=np.tanh(o*1.15)/1.15 if np.abs(o).max()>.9 else o; sf.write(B/'mix.wav',o,SR)
