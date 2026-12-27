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
    t0=bar*4*bt; q0=next((s for s in TL['scenes'] if s['id']=='genes')); r,cd=([(45,[57,60,64,69]),(41,[57,60,65,69]),(38,[57,62,65,69]),(40,[56,59,64,68])] if q0['s']-1<t0<q0['e'] else ch)[(bar//2)%4]; full=(bar//8)%4!=3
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
def box(x,n):  # moving average, same as np.convolve(x,ones(n)/n,'same') but fast
    c=np.concatenate([[0],np.cumsum(x)]); j=np.arange(len(x))+(n-1)//2; return (c[np.minimum(j+1,len(x))]-c[np.maximum(j+1-n,0)])/n
L={l['id']:l for l in TL['lines']}; WR=json.load(open(B.parent/'warp.json')); wp=lambda i,f:f if i not in WR or not 0<f<1 else float(np.interp(f,[0]+[a for a,_ in WR[i]]+[1],[0]+[b for _,b in WR[i]]+[1])); at=lambda i,f=0:L[i]['s']+(L[i]['e']-L[i]['s'])*wp(i,f); SC={s['id']:s for s in TL['scenes']}
T=lambda d:np.arange(int(d*SR))/SR
def boom(d=1.3,f0=110,f1=38):
    t=T(d); f=f1+(f0-f1)*np.exp(-t*14); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.6); n=rng.standard_normal(len(t))*np.exp(-t*30)*.5; return x+n
def click(): t=T(.05); return np.sin(2*np.pi*1900*t)*np.exp(-t*120)
def tick(hi): t=T(.09); return np.sin(2*np.pi*(1500 if hi else 1050)*t)*np.exp(-t*60)+.5*rng.standard_normal(len(t))*np.exp(-t*200)
def riser(d):
    t=T(d); x=rng.standard_normal(len(t)); b=np.concatenate([[0],np.diff(x)])*(t/d)**2; return .5*b+.5*np.sin(2*np.pi*np.cumsum(180+700*(t/d)**2)/SR)*(t/d)**2.5
def roll(d):
    o=np.zeros(int(d*SR)); t0=0
    while t0<d-.05: t=T(.05); i=int(t0*SR); o[i:i+len(t)]+=rng.standard_normal(len(t))*np.exp(-t*80)*(.35+.65*t0/d); t0+=.047
    return o
def scratch():
    t=T(.55); f=900+700*np.sin(2*np.pi*5.2*t); return (np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.35+rng.standard_normal(len(t))*.5)*np.abs(np.sin(2*np.pi*5.2*t))*np.exp(-t*3)
def rew(d):
    t=T(d); f=500+1500*(t/d)+260*np.sin(2*np.pi*17*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*.5*(.6+.4*np.sin(2*np.pi*23*t))+rng.standard_normal(len(t))*.12
def heart():
    o=np.zeros(int(2.6*SR))
    for k in range(3):
        for q in(0,.22): b=boom(.35,80,42)*.9; i=int((k*.85+q)*SR); o[i:i+len(b)]+=b
    return o
def buzz(d=.45): t=T(d); return np.sign(np.sin(2*np.pi*118*t))*.5*np.minimum(1,(d-t)/.05)
def alarm():
    t=T(.8); return np.sin(2*np.pi*np.where((t*6).astype(int)%2,880,660)*t)*np.minimum(1,(.8-t)/.08)
def horn():
    o=np.zeros(int(1.1*SR))
    for i,(m,d) in enumerate(((67,.12),(67,.12),(72,.55))):
        t=T(d); x=sum(np.sin(2*np.pi*hz(m+q)*k*t)/k for k in(1,2,3,4,5) for q in(0,4))*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.05); j=int((0,.15,.3)[i]*SR); o[j:j+len(t)]+=x
    return o
def cheer(d=2.4):
    t=T(d); x=rng.standard_normal(len(t)); F=np.fft.rfft(x); f=np.fft.rfftfreq(len(t),1/SR); F*=np.exp(-((np.log(f+1)-np.log(1400))/.5)**2); x=np.fft.irfft(F,len(t)); return x/np.abs(x).max()*np.minimum(1,t/.25)*np.exp(-t*1.1)
def steps():
    o=np.zeros(int(2.2*SR))
    for k in range(9): b=boom(.16,170,75); i=int(k*.22*SR); o[i:i+len(b)]+=b*(1 if k%2 else .75)
    return o
add(fx,riser(1.3),SC['title']['s']+.1,.10)
FXS=dict(whoosh=lambda t:add(fx,whoosh(),t-.2,.16),boom=lambda t:add(fx,boom(),t,.36),party=lambda t:(add(fx,cheer(),t,.12),add(fx,horn(),t+.1,.035)),drum=None,
 shock=lambda t:(add(fx,boom(1.8,140,32),t,.55),add(fx,scratch(),t+.02,.2)),womp=lambda t:add(fx,womp(),t,.045),pop=lambda t:add(fx,pop(460+rng.uniform(0,160)),t,.2),ding=lambda t:add(fx,bells([72,76,79,84]),t,.08),
 rewind=None,title=lambda t:(add(fx,boom(1.6),t,.4),add(fx,bells([60,67,72,76,79,84]),t+.05,.09)),type=lambda t:add(fx,keys(1.0),t,.07),sweep=lambda t:(add(fx,whoosh(1.1),t-.1,.16),add(fx,bells([60,64,67,72,76,79]),t+.5,.045)),
 buzz=lambda t:add(fx,buzz(),t,.10),slam=lambda t:add(fx,boom(.6,170,55),t,.36),alarm=lambda t:add(fx,alarm(),t,.09),steps=lambda t:add(fx,steps(),t,.22),light=lambda t:(add(fx,click(),t,.4),add(fx,boom(.3,200,90),t,.16)),
 stamp=lambda t:(add(fx,boom(.5,210,60),t,.5),add(fx,bells([79,84]),t+.12,.06)),heart=lambda t:add(fx,heart(),t,.45),guilty=lambda t:(add(fx,boom(1.8,150,33),t,.55),add(fx,alarm(),t+.12,.05)),
 slice=lambda t:(add(fx,whoosh(.35),t-.1,.25),add(fx,click(),t+.1,.3)),shockm=lambda t:(add(fx,boom(1.2,140,40),t,.42),add(fx,womp(),t+.35,.035)),horn=lambda t:add(fx,horn(),t,.05))
FXS['like']=lambda t:(add(fx,click(),t,.5),add(fx,pop(620),t+.03,.28),add(fx,bells([76,83]),t+.05,.07))
FXS['bell']=lambda t:[add(fx,bells([88]),t+k*.16,.07) for k in range(4)]
FXS['drops']=lambda t:[add(fx,pop(300+500*(k/34)),t+.5+(k/40)**.8*(L['a3']['s']-t),.10) for k in range(40)]
def clang():
    t=T(1.2); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,d in((310,5),(743,7),(1190,9),(1870,12),(2650,16)))*.4+boom(1.2,160,45)
def thunder(d=2.6):
    t=T(d); x=np.cumsum(rng.standard_normal(len(t))); x-=np.linspace(x[0],x[-1],len(x)); n=int(.05*SR); x=x-box(x,n); x/=np.abs(x).max(); return x*(np.exp(-t*1.5)+.5*np.exp(-((t-.7)/.25)**2))*np.minimum(1,t/.02)
def creak(d=.7): t=T(d); f=170+130*(t/d)+25*np.sin(2*np.pi*9*t); return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.25*np.abs(np.sin(2*np.pi*14*t))*np.sin(np.pi*t/d)
FXS['clang']=lambda t:add(fx,clang(),t,.22)
FXS['thunder']=lambda t:add(fx,thunder(),t,.42)
FXS['door']=lambda t:(add(fx,creak(),t,.10),add(fx,whoosh(.9),t+.1,.13))
FXS['stack']=lambda t:[add(fx,pop(380+70*k),t+k*.14,.2) for k in range(7)]
FXS['fly']=lambda t:(add(fx,whoosh(1.4),t,.3),add(fx,riser(1.1),t,.06))
FXS['coins']=lambda t:[add(fx,bells([88+int(rng.integers(0,8))]),t+k*.085+rng.uniform(0,.04),.03) for k in range(28)]
FXS['magic']=lambda t:[add(fx,bells([76+[0,3,6,9,12,15][k%6]]),t+k*.12,.035) for k in range(9)]
FXS['drum']=lambda t:(add(fx,roll(L['a4']['s']-t-.12),t,.17),add(fx,riser(L['a4']['s']-t-.1),t,.09))
def siren(d=2.6): t=T(d); f=760+240*np.sign(np.sin(2*np.pi*1.55*t)); x=np.sin(2*np.pi*np.cumsum(f)/SR); return (x+.3*np.sign(x))*np.minimum(1,np.minimum(t/.05,(d-t)/.5))
FXS['siren']=lambda t:(add(fx,siren(),t,.055),add(fx,boom(),t,.3))
FXS['saw']=lambda t:(lambda d:add(fx,np.sign(np.sin(2*np.pi*190*T(d)))*.3*np.sin(np.pi*T(d)/d)+rng.standard_normal(len(T(d)))*.5*np.sin(np.pi*T(d)/d),t,.05))(.9)
FXS['ring']=lambda t:[add(fx,bells([84,88]),t+k*.13,.045) for k in range(9)]
FXS['zeros']=lambda t:[add(fx,pop(260+45*k),t+k*.11,.16) for k in range(12)]
FXS['heat']=lambda t:add(fx,riser(1.4),t,.07)
hush=[]
for q in (B.parent/'events_sound.txt').read_text().splitlines():
    if not q.strip() or q.startswith('#'): continue
    k,n=q.split()[:2]; i,f=k.split('@'); t=SC[i]['s']+float(f) if i in SC else at(i,float(f))
    if n.startswith('clock'):
        m=int(n[5:]); s0=L[i]['e']+(.18 if m==3 else .07); hush.append((s0-.1,s0+m))
        for z in range(m*2): add(fx,tick(z%2==0),s0+z*.5,.3 if z%2==0 else .13)
        add(fx,riser(m),s0,.05)
    else: FXS[n](t)
hush+=[(at('a3',.5),at('a4',.02)),(at('e2',1),at('e3',0)),(at('f1',.45),at('f1',.68))]
# duck music under speech
w=int(.02*SR); e=np.sqrt(np.maximum(0,box(v**2,w)))>.01; n=int(.35*SR); env=box(e.astype(float),n); g=1-.55*np.clip(env*2,0,1)
h=np.ones(N)
for u,w0 in hush: h[int(u*SR):int(w0*SR)]=0
z=int(.12*SR); h=box(h,z); g=g*h
t=np.arange(N)/SR; fade=np.minimum(1,np.minimum(t/1.2,(TL['total']-t)/2.5)).clip(0,1); mus/=np.sqrt((mus**2).mean())
fx=fx*(1-.66*np.clip(env*2,0,1)); m=mus*.026*g*fade; d=int(.011*SR); left=v+fx+m; right=v+fx+np.concatenate([np.zeros(d),m[:-d]])
o=np.stack([left,right],1); print('peak',np.abs(o).max()); o=np.tanh(o*1.15)/1.15 if np.abs(o).max()>.9 else o; sf.write(B/'mix.wav',o,SR)
