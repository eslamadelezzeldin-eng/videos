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
for i,f in [('s2',.55),('s3',.45),('s3',.62),('s3',.79),('s4',.35),('s5',0),('s6',0),('s7',0),('l2',.75),('s10',.8),('s11',.5),('s12',.2),('s12',.75),('s17',.1),('s19',.1),('s21',.1),('s23',.1),('s28',.2),('s28',.4),('s28',.6),('s29',.7),('s30',.71),('s31',.9),('s34',.8),('s35',.05),('s35',.55),('s36',.1),('s41',.3),('s42',.45),('s43',.4),('s44',.4),('s53',.05),('s53',.2),('s53',.35),('v12',.4),('v24',.15),('v24',.3),('s78',.1),('l14',.02),('l14',.38),('l14',.7),('l15',.02),('l15',.33),('l15',.62)]: add(fx,pop(460+rng.uniform(0,160)),at(i,f),.13)
for i in('s14','s26','l8','s79'): add(fx,bells([72,76,79,84]),at(i),.05)
add(fx,bells([79,84]),at('h5'),.04); add(fx,womp(),at('s1',.1),.03); add(fx,womp(),at('s47',.62),.025); add(fx,bells([84,83,80,79,76]),max(0,at('z1')-.6),.035)
p=[l for l in TL['lines'] if l['sp']=='-'][0]
for k in range(3): add(fx,pop(880),p['s']+k,.14)
for i,d in(('v21',.6),('v30',.5)): add(fx,keys(d),at(i,.1),.035)
for i,f in[('v6',.55),('v6',.95),('v8',.22),('v8',.5),('v9',.72),('v9',.98),('v10',.24),('v10',.48),('v10',.72),('v10',.93),('v14',.1),('v14',.35),('v14',.6),('v17',.25),('v17',.4),('v19',.62),('v21',.18),('v21',.4),('v22',.1),('v23',.53),('v23',.66),('v23',.72),('v23',.81),('v23',.88),('v23',.97),('v26',.33),('v26',.75),('v30',.05),('v30',.4),('v33',.15),('v33',.27),('v33',.35),('v33',.4),('v33',.64),('v33',.72),('v34',.48)]: add(fx,pop(1500)[:1800],at(i,f),.16)
for i,f in(('v3',.1),('v16',.1),('v27',.45),('v32',.75),('v34',.55)): add(fx,bells([72,76,79,84]),at(i,f),.05)
# duck music under speech
w=int(.02*SR); e=np.sqrt(np.convolve(v**2,np.ones(w)/w,'same'))>.01; n=int(.35*SR); env=np.convolve(e.astype(float),np.ones(n)/n,'same'); g=1-.55*np.clip(env*2,0,1)
t=np.arange(N)/SR; fade=np.minimum(1,np.minimum(t/1.2,(TL['total']-t)/2.5)).clip(0,1); mus/=np.sqrt((mus**2).mean())
m=mus*.026*g*fade; d=int(.011*SR); left=v+fx+m; right=v+fx+np.concatenate([np.zeros(d),m[:-d]])
o=np.stack([left,right],1); print('peak',np.abs(o).max()); o=np.tanh(o*1.15)/1.15 if np.abs(o).max()>.9 else o; sf.write(B/'mix.wav',o,SR)
