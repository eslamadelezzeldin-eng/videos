"""Original score + sound effects, synthesised and synced to the 3D timeline (sfx.json written by render.py)."""
import numpy as np, json, sys, wave
INS=7.5; W=lambda t: t+INS*((t>=27.9)+(t>=31.6)) # two extra 7.5 s screens
SR=44100; DUR=193.0; N=int(SR*DUR); rng=np.random.default_rng(3)
mus=np.zeros((N,2)); fx=np.zeros((N,2)); send=np.zeros((N,2))
def put(b,x,t,g=1,pan=0,rev=0):
    i=int(t*SR); 
    if i<0 or i>=N: return
    x=x[:N-i]; st=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.3; b[i:i+len(x)]+=st
    if rev: send[i:i+len(x)]+=st*rev
T=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
def lp(x,c):
    X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(q/c)**4),len(x))
def hp(x,c): return x-lp(x,c)
def noise(d): return rng.standard_normal(int(d*SR))
_c={}
def memo(fn):
    def g(*a):
        k=(fn.__name__,)+a
        if k not in _c:_c[k]=fn(*a)
        return _c[k]
    return g
@memo
def keys(m,d,v=1.):   # soft electric piano
    t=T(d+1.2); F=f(m); e=np.exp(-t*2.1)*np.minimum(1,t/.006); r=np.minimum(1,np.maximum(0,(d+1.2-t)/.6))
    return (np.sin(2*np.pi*F*t+1.1*v*np.exp(-t*5)*np.sin(2*np.pi*F*2*t))+.25*np.sin(2*np.pi*F*2*t)*np.exp(-t*4))*e*r*.3
@memo
def pad(m,d):
    t=T(d+1.); x=sum(np.sin(2*np.pi*f(m)*(1+k*.0022)*t+k)*.5+.2*np.sin(4*np.pi*f(m)*(1+k*.0022)*t+2*k) for k in(-1,0,1)); return x*np.minimum(1,t/.7)*np.minimum(1,np.maximum(0,(d+1-t)/1.))*.12
@memo
def bass(m,d): t=T(d); F=f(m); return np.tanh(1.6*(np.sin(2*np.pi*F*t)+.35*np.sin(4*np.pi*F*t)))*np.exp(-t*1.8)*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.03)*.4
@memo
def bell(m,d):
    t=T(d); F=f(m); return sum(a*np.sin(2*np.pi*F*r*t)*np.exp(-t*k) for r,a,k in((1,1,2),(2.76,.45,3.5),(5.4,.2,6),(2,.3,2.5)))*np.minimum(1,t/.003)*.26
@memo
def pluck(m): t=T(.6); F=f(m); return (np.sin(2*np.pi*F*t)+.4*np.sin(2*np.pi*2*F*t)*np.exp(-t*12)+.15*np.sin(6*np.pi*F*t)*np.exp(-t*20))*np.exp(-t*8)*np.minimum(1,t/.003)*.35
@memo
def kick(): t=T(.32); return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))/2.0))*np.exp(-t*11)*.9
@memo
def snare(): t=T(.22); return (hp(noise(.22),1500)*.22*np.exp(-t*22)+np.sin(2*np.pi*190*t)*np.exp(-t*30)*.25)
@memo
def hat(o): d=.18 if o else .05; t=T(d); return hp(noise(d),7000)*np.exp(-t*(18 if o else 80))*.13
# ---- score ----
B=.625; BAR=2.5
P=[(60,64,67,71),(55,59,62,69),(57,60,64,67),(53,57,60,64)]; R=[36,43,45,41]
MEL=[(76,0),(79,1),(83,1.5),(81,2.5),(79,3.25)],[(74,0),(79,1),(78,1.5),(74,2.5)],[(72,0),(76,1),(79,1.5),(81,2.5),(83,3.25)],[(81,0),(79,1),(76,1.5),(72,2.5)]
def level(t): # pad, keys, bass, drums, arp, melody
    if t<5: return (.8,0,0,0,.5,0)
    if t<10: return (.9,.5,0,0,.8,0)
    if t<35: return (.6,1,.7,.55,.5,0)
    if t<47.5: return (.9,.7,.5,.2,.4,0)
    if t<82.5: return (.5,1,1,1,.6,0)
    if t<100: return (.7,1,1,1,.9,.6)
    if t<120: return (.6,1,1,1,.8,.5)
    if t<137.5: return (.8,1,.8,.6,.6,.4)
    if t<147.5: return (1,.8,.5,.3,.5,.4)
    if t<155: return (1,1,1,1.1,1,.9)
    if t<165: return (1.2,1,.8,.5,.9,.9)
    return None
for b in range(int(180/BAR)):
    t0=b*BAR; tt=t0 if t0<28 else max(28,t0-15); L=level(tt+.01); c=P[b%4]; r=R[b%4]
    if L is None: continue
    for m in c: put(mus,pad(m,BAR),t0,.55*L[0],(m%5-2)*.2,.5)
    if L[1]:
        for bt in(0,1.5,2.5): [put(mus,keys(m,.9),t0+bt*B+.006*i,.5*L[1]*(1 if bt==0 else .7),-.25+.12*i,.35) for i,m in enumerate(c)]
    if L[2]: [put(mus,bass(r+(12 if k==3 else 0),.55),t0+x*B,.75*L[2]) for k,x in enumerate((0,1.5,2,3.5))]
    if L[3]:
        g=L[3]
        for x in(0,2,2.75): put(mus,kick(),t0+x*B,.7*g)
        for x in(1,3): put(mus,snare(),t0+x*B,.8*g,0,.2)
        for x in range(8): put(mus,hat(x==7),t0+(x+.08*(x%2))*B/2,(.9 if x%2 else .55)*g,.25)
        if tt+BAR in(47.5,82.5,100,155): [put(mus,snare(),t0+3*B+j*B/4,.4+.12*j) for j in range(4)]
    if L[4]:
        for x in range(8): put(mus,pluck(c[(x*3+b)%4]+12),t0+x*B/2,.34*L[4],np.sin(x)*.6,.5)
    if L[5]: [put(mus,bell(m,1.6),t0+x*B,.3*L[5],.15,.6) for m,x in MEL[b%4]]
# ---- sfx voices ----
def sweep(d,a,b,k=1): 
    t=T(d); n=noise(d); o=np.zeros_like(n); 
    for i in range(6): 
        c=a*(b/a)**((i+.5)/6); w=np.exp(-((t/d-(i+.5)/6)/.16)**2); o+=lp(hp(n,c*.5),c*1.6)*w
    return o*np.sin(np.pi*np.minimum(1,t/d))**k*.55
def V(n):
    t=T(.5)
    if n=='whoosh': return sweep(1.1,250,3500)
    if n=='rise': return sweep(1.6,200,5000)+np.sin(2*np.pi*(180*T(1.6)+120*T(1.6)**2))*np.sin(np.pi*T(1.6)/1.6)*.15
    if n=='thud': return np.sin(2*np.pi*(62*t+4*(1-np.exp(-t*30))))*np.exp(-t*14)*.8+lp(noise(.5),500)*np.exp(-t*30)*.5
    if n=='pop': return np.sin(2*np.pi*(420*t+16*(1-np.exp(-t*40))))*np.exp(-t*30)*.6
    if n=='tick': return hp(noise(.05),2500)*np.exp(-T(.05)*110)*.5+np.sin(2*np.pi*1900*T(.05))*np.exp(-T(.05)*120)*.35
    if n=='switch': return np.concatenate([V('tick')*1.3,V('tick')*.6])
    if n=='tile': return np.sin(2*np.pi*1250*t)*np.exp(-t*55)*.35+np.sin(2*np.pi*330*t)*np.exp(-t*45)*.5+hp(noise(.5),3000)*np.exp(-t*120)*.3
    if n=='clank': return sum(np.sin(2*np.pi*q*t)*np.exp(-t*k)*a for q,k,a in((830,16,.3),(1370,20,.25),(2210,26,.18),(3190,34,.12)))+hp(noise(.5),2500)*np.exp(-t*70)*.25
    if n=='glass': return sum(np.sin(2*np.pi*q*t)*np.exp(-t*k)*.16 for q,k in((2093,8),(3136,10),(4699,14)))
    if n=='ding': return bell(84,1.6)*.9
    if n=='beep': return np.concatenate([np.sin(2*np.pi*1480*T(.08)),np.zeros(1200),np.sin(2*np.pi*1980*T(.12))])*.22
    if n=='zip': t=T(.45); return lp(np.sign(np.sin(2*np.pi*(90*t+260*t*t)))*.3,2500)*np.sin(np.pi*t/.45)
    if n=='spark': t=T(.6); return hp(noise(.6),3000)*(rng.random(len(t))>.985)*2*np.exp(-t*5)+bell(88,.6)*.5*np.minimum(1,1)
    if n=='pencil': d=.22; t=T(d); return lp(hp(noise(d),1800),5200)*np.sin(np.pi*t/d)*(.6+.4*np.sin(2*np.pi*38*t))*.35
    if n=='saw': d=.7; t=T(d); return lp(noise(d),4200)*np.sin(np.pi*t/d)*(.5+.5*np.sin(2*np.pi*9*t))*.22
    if n=='roller': d=1.4; t=T(d); return lp(hp(noise(d),500),2200)*(.5+.5*np.sin(2*np.pi*1.7*t))*np.sin(np.pi*t/d)*.35
    if n=='water': d=1.5; t=T(d); o=lp(hp(noise(d),300),1400)*np.sin(np.pi*t/d)*.3; return o+sum(np.where(t>s,np.sin(2*np.pi*(q*(t-s)+900*(t-s)**2))*np.exp(-np.maximum(t-s,0)*22),0)*.16 for s,q in((.2,420),(.5,560),(.8,380),(1.1,640)))
    if n=='truck': d=2.2; t=T(d); return lp(np.sign(np.sin(2*np.pi*(46*t+5*t*t)))+.6*noise(d),260)*np.sin(np.pi*t/d)*.7
    if n=='snip': return np.concatenate([hp(noise(.07),3000)*np.linspace(0,1,len(T(.07)))*.4,V('clank')[:8000]*.8])
    if n=='burst': t=T(1.); return lp(noise(1.),1800)*np.exp(-t*16)*.9+hp(noise(1.),5000)*np.exp(-t*5)*.12
    if n=='cheer':
        d=5.; t=T(d); o=np.zeros_like(t)
        for _ in range(620): i=int(min(rng.beta(1.3,2.4),.97)*len(t)); k=min(1500,len(t)-i); o[i:i+k]+=hp(noise(1500/SR),900)[:k]*np.exp(-np.arange(k)/260)*rng.uniform(.05,.16)
        crowd=sum(lp(hp(noise(d),q*.8),q*1.25)*(.7+.3*np.sin(2*np.pi*rng.uniform(.5,2)*t+q)) for q in(520,760,1150,1700)); return o*1.2+crowd*np.minimum(1,t/.35)*np.exp(-t*.75)*.55
S=json.load(open(sys.argv[1])); 
for t,n,g in S:
    k='v_'+n
    if k not in _c: _c[k]=V(n)
    put(fx,_c[k],W(t),g*.62,rng.uniform(-.45,.45),.12)
def s(t,n,g=.5,p=0): S_=_c.setdefault('v_'+n,V(n)); put(fx,S_,W(t),g*.62,p,.15)
for a in(10,18,23.2,28,32,36,48,57,100,106,155.2): s(a-.35,'whoosh',.75)
for i in range(5): s(11+.62*i,'zip',.4); s(11.35+.62*i,'pop',.6)
for i in range(9): s(18.6+.2*i,'thud',.35)
for i in range(4): s(23.6+.2*i,'pop',.5); s(25+.2*i,'ding',.25)
for i in range(20): s(28.5+.12*i,'tick',.5)
for i in range(20): s(32.4+.1*i,'pop',.22,(i-10)/14)
for i in range(7): s(48.5+.55*i,'whoosh',.18); s(49.4+.62*i,'ding',.3)
s(52.6,'tick',.8);s(53.9,'beep',.7);s(54.3,'ding',.6)
for i in range(3): s(100.5+.35*i,'thud',.5); [s(101.1+.35*i+.28*j,'pop',.45) for j in range(3)]
for i in range(4): s(158.4+.25*i,'pop',.6)
s(163.3,'rise',.5); s(164.2,'glass',.8); s(164.4,'ding',.5)
s(81.2,'ding',.7)
def raw(t,n,g,p=0): _c.setdefault('v_'+n,V(n)); put(fx,_c['v_'+n],t,g*.62,p,.15)
raw(35.15,'whoosh',.75); raw(46.65,'whoosh',.75)
for i in range(3): raw(28.4+.3*i,'pop',.5)
raw(29.7,'ding',.5)
for i in range(5): raw(30.4+.35*i,'thud',.4); raw(30.65+.35*i,'tick',.5)
for i in range(6): raw(39.8+.12*i,'pop',.3)
for i in range(9): raw(40.6+.36*i,'tick',.7,(i-4)/6); put(fx,pluck((60,62,64,67,69,72,74,76,79)[i]),40.6+.36*i,.4,(i-4)/6,.5)
raw(44.0,'ding',.6)
for q in(54.2,92.1,115.9,124.4,126.9,130.9,133.1): s(q+.1,'pop',.4); s(q+.45,'ding',.5)
# ambience: construction drill + café murmur
def drill(t0,d): t=T(d); put(fx,(lp(np.sign(np.sin(2*np.pi*118*t+3*np.sin(2*np.pi*31*t))),3000)*.5+hp(noise(d),2500)*.15)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08),W(t0),.055,.4,.2)
for a,d in((58.6,.7),(59.6,.5),(62.0,.8),(63.1,.5),(66.9,.6),(68.0,.5),(70.1,.7),(83.4,.6),(84.3,.5),(117.4,.4)): drill(a,d)
for a in(60.3,60.62,60.94,75.0,75.35,75.7,89.8,90.2,90.6,118.2,118.5): s(a,'clank',.35)
t=T(18); m=sum(lp(hp(noise(18),q*.8),q*1.2)*(.6+.4*np.sin(2*np.pi*rng.uniform(.3,1.4)*t+q)) for q in(300,480,700,1050)); put(fx,m*np.minimum(1,t/2)*np.minimum(1,(18-t)/2),W(137.5),.11,0,.2)
# ---- interactive logo sting: every page, letter and slogan word triggers its own note ----
G=182; put(mus,sweep(1.0,3500,200)*.9,G-.35,.35,0,.4)
for m in(36,48,55): put(mus,pad(m,3.2),G+.1,1.0,0,.6)
for i,m in enumerate((67,72,76,79)): put(mus,bell(m,2.4),G+.52+.375*i,.75,(-.4,.4,-.2,.2)[i],.9); put(fx,_c['v_whoosh'],G+.25+.375*i,.16)
for i,m in enumerate((72,74,76,79,81,83,84,88,91)): put(mus,pluck(m+0),G+2.28+.09*i,.75,(i-4)/6,.7); put(fx,_c['v_thud'],G+2.28+.09*i,.22)
put(fx,sweep(.7,600,6000),G+3.0,.45,0,.4)
for t0,ch,lo,top in((3.5,(65,69,72,76),41,84),(4.25,(67,71,74,79),43,86),(5.0,(60,64,67,72,76),36,91)):
    last=t0==5.0; d=4.2 if last else 1.0
    put(mus,kick(),G+t0,1.1,0,.3); put(mus,bass(lo,min(d,2.4)),G+t0,1.0); 
    for i,m in enumerate(ch): put(mus,keys(m,d),G+t0,.75,-.4+.2*i,.6); put(mus,pad(m,d),G+t0,.9,.4-.2*i,.7)
    put(mus,bell(top,3.),G+t0,.95,0,1.)
for i,m in enumerate((79,84,88,91,96)): put(mus,bell(m,3),G+5.6+.13*i,.42,(-1)**i*.6,1.)
t=T(2.6); put(mus,hp(noise(2.6),6000)*np.exp(-t*1.6)*.12,G+5.0,1,0,.6)
# ---- reverb, ducking, master ----
ir=np.stack([lp(noise(2.2),5200)*np.exp(-T(2.2)*2.6) for _ in range(2)],1); ir/=np.sqrt((ir**2).sum(0)); L=N+len(ir)
wet=np.stack([np.fft.irfft(np.fft.rfft(send[:,i],L)*np.fft.rfft(ir[:,i],L),L)[:N] for i in(0,1)],1)
env=np.abs(fx).max(1); w=int(.12*SR); env=np.convolve(env,np.ones(w)/w,'same'); duck=1/(1+1.6*env)
mix=mus*.62*duck[:,None]+fx*.95+wet*.33
mix*=.9/np.percentile(np.abs(mix),99.9); mix=np.tanh(mix*.95)
tt=np.arange(N)/SR; mix*=(np.minimum(1,tt/.4)*np.clip((192.3-tt)/2.2,0,1))[:,None]
with wave.open(sys.argv[2],'wb') as o: o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((mix*32000).astype('<i2').tobytes())
print('peak',abs(mix).max()); 
for a in range(0,192,12): print(a,round(float(np.sqrt((mix[a*SR:(a+12)*SR]**2).mean())),3),end=' | ')
