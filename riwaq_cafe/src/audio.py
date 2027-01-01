"""Original score + sound effects, synthesised and synced to the 3D timeline (sfx.json written by render.py)."""
import numpy as np, json, sys, wave
from timeline import fwd as W,INS # story time -> film time
SR=44100; DUR=244.5; N=int(SR*DUR); rng=np.random.default_rng(3)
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
raw(35.15,'whoosh',.75); raw(42.65,'whoosh',.75); raw(46.65,'whoosh',.75); raw(86.65,'whoosh',.75)
for i in range(5): raw(36.4+.25*i,'tick',.5)
raw(37.1,'thud',.4); raw(38.9,'thud',.4)
for i in range(10): raw(87.6+.22*i,'tick',.45,(i-5)/8)
for i in range(3): raw(28.4+.3*i,'pop',.5)
raw(29.7,'ding',.5)
for i in range(5): raw(30.4+.35*i,'thud',.4); raw(30.65+.35*i,'tick',.5)
for i in range(6): raw(47.3+.12*i,'pop',.3)
for i in range(9): raw(48.1+.5*i,'tick',.7,(i-4)/6);
raw(53.9,'ding',.6)
for q in(71.5,107.7,115.9,126.7): s(q+.1,'pop',.4); s(q+.45,'ding',.5)
for p,d,n in INS: # the activity box lifts out of the diagram and drops onto the site
    if len(n)>2: continue
    a=W(p)-2.5; raw(a+.02,'pop',.35); raw(a+.5,'whoosh',.45); raw(a+1.53,'thud',1.3); raw(a+1.53,'clank',.3); raw(a+2.4,'whoosh',.3)
# ambience: construction drill + café murmur
def drill(t0,d): t=T(d); put(fx,(lp(np.sign(np.sin(2*np.pi*118*t+3*np.sin(2*np.pi*31*t))),3000)*.5+hp(noise(d),2500)*.15)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08),W(t0),.055,.4,.2)
for a,d in((58.6,.7),(59.6,.5),(62.0,.8),(63.1,.5),(66.9,.6),(68.0,.5),(70.1,.7),(83.4,.6),(84.3,.5),(117.4,.4)): drill(a,d)
for a in(60.3,60.62,60.94,75.0,75.35,75.7,89.8,90.2,90.6,118.2,118.5): s(a,'clank',.35)
t=T(18); m=sum(lp(hp(noise(18),q*.8),q*1.2)*(.6+.4*np.sin(2*np.pi*rng.uniform(.3,1.4)*t+q)) for q in(300,480,700,1050)); put(fx,m*np.minimum(1,t/2)*np.minimum(1,(18-t)/2),W(137.5),.11,0,.2)
# ---- logo sting: whooshes and thuds under the instruments played in music.py film() ----
G=229.5; put(fx,sweep(1.0,3500,200),G-.35,.16,0,.4)
for i in range(4): put(fx,_c['v_whoosh'],G+.25+.375*i,.07)
for i in range(9): put(fx,_c['v_thud'],G+2.28+.09*i,.05)
put(fx,sweep(.7,600,6000),G+3.9,.08,0,.4); put(fx,sweep(1.0,400,7000),G+7.05,.09,0,.4)
# ---- music, narration, ducking, master: audio.py sfx.json out.wav film.wav VODIR ----
import subprocess,os; from vo import LINES
def rd(p,ch,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-af',af,'-ar',str(SR),'-ac',str(ch),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).astype(float)
def fit(x): o=np.zeros((N,x.shape[1])); k=min(N,len(x)); o[:k]=x[:k]; return o
vo=np.zeros(N)
def say(i,p,a,b,vo,keep=0): # keep: second 0 of the file stays at a (the pictures follow its words)
    if not os.path.exists(p): print('no line',i); return
    x=rd(p,1)[:,0]; e=np.convolve(np.abs(x),np.ones(882)/882,'same'); k=np.where(e>.012)[0]; q0,q1=max(0,k[0]-1300),min(len(x),k[-1]+6000); d=(q1-q0)/SR; r=max(1,d/(b-a)); a+=keep*q0/SR
    af=f'atrim=start_sample={int(q0)}:end_sample={int(q1)},atempo={r:.4f},highpass=f=75,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2'
    x=rd(p,1,f'aresample={SR},'+af)[:,0]; v=np.abs(x)>.02; x*=.17/np.sqrt((x[v]**2).mean()); x[:400]*=np.linspace(0,1,400); x[-2500:]*=np.linspace(1,0,2500)
    i0=int(a*SR); x=x[:len(vo)-i0]; vo[i0:i0+len(x)]+=x; print(i,'speech %.1f / slot %.1f  tempo %.2f'%(d,b-a,r))
for i,(a,b,_) in enumerate(LINES): say(i,f'{sys.argv[4]}/{i:02d}.wav',a,b,vo)
def env(x,at,re): # smoothed level, looking slightly ahead
    n=int(.02*SR); y=np.abs(x[:len(x)//n*n]).reshape(-1,n).max(1); o=np.zeros_like(y); c=0
    for i,u in enumerate(np.maximum(y,np.roll(y,-6))): c+= (u-c)*(at if u>c else re); o[i]=c
    return np.interp(np.arange(len(x)),np.arange(len(o))*n,o)
# the teaser goes in front and the cost and risk screens go in at 60.75: effects and narration keep their places around them
EX=(591 if os.environ.get('RISK')=='cut' else 1119)/24 # seconds the long risk part (riskshow) adds to the first version of the film
PRE,AT,GAP=10.,60.75,47.5+EX; M=int((PRE+GAP)*SR)
def spread(x): i=int(AT*SR); z=lambda s:np.zeros((int(s*SR),)+x.shape[1:]); return np.concatenate([z(PRE),x[:i],z(GAP),x[i:]])[:N+M]
fx,send,vo=spread(fx),spread(send),spread(vo); N=N+M; n0=N; C=PRE+AT+.25 # C: second 1000 of the overlay clock
say('cost',sys.argv[4]+'/i0.wav',C+.6,C+22.9,vo); say('risk',sys.argv[4]+'/i1.wav',C+23.3,C+46.9+EX,vo,1)
KIND=os.environ.get('INTRO','a'); TE={'a':[(1.22,'switch',.9,0),(1.35,'spark',.7,.3)]+[(2.42+.625*j,'whoosh',.5,(-.6,.6)[j%2]) for j in range(4)]+[(5+.39*j,'whoosh',.55,(.7,-.7)[j%2]) for j in range(8)]+[(5+.1*j,'tick',.45,0) for j in range(30)]+[(9.0+.12*j,'ding',.12,.2*j-.5) for j in range(4)],
 'b':[(.2,'whoosh',.25,-.5),(2.6,'whoosh',.25,.5),(5.0,'thud',.5,0),(5.55,'whoosh',.9,0),(6.15,'whoosh',.8,0)]+[(8.4+.12*j,'ding',.12,.2*j-.5) for j in range(4)],
 'c':[(.15+.22*j,'tick',.35,.1*j-.5) for j in range(10)]+[(2.3,'whoosh',.7,0)]+[(2.95+.625*j,'whoosh',.45,(-.5,.5)[j%2]) for j in range(8)]+[(2.5+.625*j,'thud',.45,0) for j in range(8)]+[(2.5+.1*j,'tick',.3,.4) for j in range(50)]+[(7.75,'whoosh',.8,0)],
 'd':[(1.75,'whoosh',.7,.3),(2.0,'thud',.4,0)]+[(2.45+.17*j,'whoosh',.3,.6-.15*j) for j in range(9)]+[(4.75,'rise',.5,0),(4.8,'whoosh',.5,0),(7.05,'thud',.7,0),(8.1,'switch',.8,0),(8.2,'spark',.6,.3)],
 'e':[(.1,'whoosh',.35,-.6),(1.6,'whoosh',.35,.6),(3.1,'whoosh',.4,-.5),(4.4,'whoosh',.4,.5),(5.7,'whoosh',.5,-.4),(6.9,'whoosh',.5,.4)]+[(3.6+.11*j,'tick',.22,(j%7)/3-1) for j in range(36)]+[(8.1,'switch',.8,0),(8.2,'spark',.6,.3)]}[KIND]
# the risk part (risks3d.py / risks3d.html): a pop per box, the fix switches on, boxes fly into the row, the table opens
Z=C+23. # second 0 of the risk part; the times are those of riskshow.py (the sets) and riskshow.html (the words)
R3=[(.0,'whoosh',.5,0),(.2,'whoosh',.6,-.3),(2.3,'thud',.35,0),(3.9,'ding',.3,.2),(5.9,'whoosh',.7,.3),(6.3,'thud',.5,0),(9.75,'tick',.6,-.3),(9.85,'whoosh',.5,-.3),(11.0,'burst',.8,.3),(11.05,'thud',1.1,.3),(14.4,'tick',.6,0),(16.65,'ding',.4,0),(18.2,'switch',.7,0),(18.4,'rise',.35,0),(20.2,'pop',.4,.5),(20.4,'pop',.4,.55),(20.6,'pop',.4,.6),(21.0,'cheer',.33,0),(21.6,'tick',.5,.5)]
_n=len(R3); B3=((6.0,8.4,9.9,14.35,15.3,16.3,18.5,21.6,23.25),(24.0,25.5,27.5,30.0,30.2,30.9,32.4,35.9,37.1),(37.9,38.3,42.0,44.4,44.6,44.8,45.6,48.2,49.6),(50.6,51.5,52.6,55.7,55.9,56.3,57.5,60.4,61.7)) # words flying into the table
for j,b in enumerate(B3): R3+=[(b[i]+d,k,g,p) for i,d,k,g,p in((0,-.1,'whoosh',.45 if j else 0,-.3),(1,.3,'pop',.45,-.4),(2,.3,'pop',.45,-.4),(3,.25,'pop',.35,-.3),(4,.3,'pop',.35,-.2),(5,.3,'thud',.45,-.2),(6,.25,'whoosh',.5,-.2),(7,.3,'ding',.4,.3),(8,0,'thud',.35,.3))]
R3+=[(c,'whoosh',.9,0) for c in(23.4,37.25,49.75)]; _W={q[0] for q in R3[_n:]}
R3+=[(24.2,'switch',.6,-.2),(24.55,'thud',.8,0),(25.0,'pop',.4,.3),(25.15,'pop',.4,.35),(26.35,'pop',.35,0),(26.5,'pop',.35,.1),(26.65,'pop',.35,.2)]+[(28.15+.3*i,'tick',.6,.6) for i in range(4)]+[(29.2,'thud',1.0,.4),(32.3,'rise',.35,0),(34.0,'whoosh',.6,.6),(34.3,'whoosh',.7,-.6),(35.2,'thud',.6,-.1),(35.6,'pop',.4,.3),(35.8,'pop',.4,.3),(36.0,'pop',.4,.3),(36.1,'cheer',.33,0)]
R3+=[(38.2,'pop',.5,-.3)]+[(40.4+.17*i,'tick',.5,.4) for i in range(9)]+[(40.5+.3*i,'ding',.14,.3+.05*i) for i in range(8)]+[(41.4,'thud',1.0,-.3),(46.2,'thud',.8,-.3),(46.75,'switch',.8,-.2),(46.9,'rise',.3,0),(47.9,'switch',.8,.4),(48.0,'ding',.3,.4)]
R3+=[(51.0,'whoosh',.4,.3),(52.0,'thud',1.1,.3),(53.2,'switch',.5,0),(53.6,'thud',.9,.5),(57.6,'rise',.35,0),(58.2,'whoosh',.5,-.5)]+[(59.25+.08*i,'tick',.35,-.5+.1*i) for i in range(10)]+[(59.9,'thud',.5,.2),(60.1,'pop',.45,-.4),(60.3,'pop',.45,.3),(60.45,'switch',.7,0),(60.6,'burst',.5,0),(60.8,'cheer',.4,0)]
_n=len(R3); R3+=[(62.5,'whoosh',.9,0),(63.35,'thud',.7,0),(64.65,'tick',.45,-.5),(65.1,'tick',.45,-.2),(65.77,'tick',.45,.3),(66.47,'ding',.4,.5)]; _W|={q[0] for q in R3[_n:]}
if os.environ.get('RISK')=='cut': # the short cut (riskcut.py): the sounds of the sets move with their pictures, new ones for the names and the table
    import riskcut; R3=[(riskcut.cut(t),k,g,p) for t,k,g,p in (q for q in R3 if q[0] not in _W)]
    for a,e,f in((7.2,14.35,11.95),(15.25,22.35,19.75),(23.15,30.35,27.6),(31.25,38.2,35.1)): R3+=[(a-.1,'whoosh',.45,-.3),(a+.5,'pop',.45,-.3),(f,'ding',.35,-.3),(e,'whoosh',.35,0),(e+.45,'pop',.5,0)]
    R3+=[(c-.18,'whoosh',.9,0) for c in(15,23,31)]+[(38.85,'whoosh',.9,0),(39.65,'thud',.7,0)]+[(t,'tick',.5,p) for t,p in((41.8,-.5),(42.3,-.2),(42.6,0),(43.0,.3))]+[(43.8,'ding',.45,.5)]
R3=[(Z+t,k,g,p) for t,k,g,p in R3 if g]
for t0,k,g,p in TE\
 +[(C-.4,'whoosh',.7,0)]+[(C+1.6+4.2/29*j,'tick',.35,j/20-.7) for j in range(29)]+[(C+t,k,g,p) for t,k,g,p in((5.8,'whoosh',.45,0),(6.2,'pop',.4,0),(7.4,'ding',.4,.3),(11.4,'pop',.4,0),(12.6,'ding',.4,.3),(13.0,'whoosh',.35,0),(13.4,'pop',.35,0),(14.5,'ding',.35,.3),(17.0,'whoosh',.45,0),(19.3,'pop',.4,0),(20.7,'ding',.7,0),(22.8,'whoosh',.7,0))]\
 +R3: put(fx,_c['v_'+k],t0,g*.5,p,.15)
if os.environ.get('CLOSE')=='city': # sounds of city.py / nightfx.py: a district switches on per note, rockets, shells, crackle (seconds from the logo scene)
    G2=287.+EX; d=lambda x,k:x*np.exp(-T(len(x)/SR)*k)
    shell=lambda:(lambda n_:np.sin(2*np.pi*(46*T(1.6)+26*(1-np.exp(-T(1.6)*16))/16))*np.exp(-T(1.6)*4)*1.1+lp(noise(1.6),520)*np.exp(-T(1.6)*5)*1.5+hp(noise(1.6),1800)*np.exp(-T(1.6)*30)*.35)(0)
    def crackle(): x=np.zeros(int(1.7*SR)); [x.__setitem__(slice(j,j+260),x[j:j+260]+rng.standard_normal(260)*np.exp(-np.arange(260)/45)*rng.uniform(.2,1)) for j in rng.integers(int(.3*SR),int(1.55*SR),130)]; return hp(x,2200)
    lift=lambda d_:hp(lp(noise(d_),5200),900)*np.linspace(0,1,int(d_*SR))**1.6*.5
    for i,s_ in enumerate((.52,.895,1.27,1.645)): put(fx,_c['v_switch'],G2+s_,.55,(-.4,.4,-.6,.6)[i],.3)
    put(fx,_c['v_whoosh'],G2+.35,.5,0,.2)
    SH=[(2.55,-.3,.45),(2.75,.35,.45),(3.0,0,.5)]+[(s_-.30,p,.4) for s_,p in((4.6,-.3),(5.73,0),(6.83,.3))]+[(8.,-.5,1.3),(8.,.5,1.3),(8.16,0,.9),(8.625,-.7,.9),(8.625,.7,.9),(9.25,-.4,1.),(9.25,.4,1.),(9.25,0,.9),(9.875,-.7,.8),(9.875,.7,.8),(10.5,-.5,1.),(10.5,.5,1.),(11.125,-.7,.8),(11.125,.7,.8),(11.75,-.4,.75),(11.75,.4,.75),(12.375,-.5,.85),(12.375,.5,.85),(13.,-.7,.5),(13.,.7,.5)]
    for t0,p,g in SH:
        put(fx,shell(),G2+t0+.03,g*.46,p,.5); put(fx,lift(.5),G2+t0-.5,g*.30,p,.2)
        if t0>7.9: put(fx,crackle(),G2+t0+.35,g*.30,p,.35)
E=np.clip(env(vo,.25,.035)/.12,0,1); F_=np.clip(env(np.abs(fx).max(1),.4,.1)/.6,0,1)
Q=np.clip(env(vo,.12,.04)/.10,0,1); Q=Q*Q*(3-2*Q) # the music steps back for the narration and stays back between words
mus=fit(rd(sys.argv[3],2)); mus*=.14/np.sqrt((mus**2).mean())
ir=np.stack([lp(noise(1.1),4500)*np.exp(-T(1.1)*6) for _ in range(2)],1); ir/=np.sqrt((ir**2).sum(0)); L=N+len(ir)
room=np.stack([np.fft.irfft(np.fft.rfft(send[:,i]*.5+vo*.10,L)*np.fft.rfft(ir[:,i],L),L)[:N] for i in(0,1)],1)
Q*=np.where(np.arange(N)/SR>287+EX,.72,1)*np.clip((294.92+EX-np.arange(N)/SR)/.25,0,1) # the closing chords stay present under the three words
mix=mus*((1-.82*Q)*(1-.25*F_))[:,None]+fx*.42*(1-.72*E)[:,None]+vo[:,None]+room*.5
mix*=.82/np.percentile(np.abs(mix),99.95); mix=np.where(np.abs(mix)>.8,np.sign(mix)*(.8+.17*np.tanh((np.abs(mix)-.8)/.17)),mix)
tt=np.arange(N)/SR; mix*=(np.minimum(1,tt/.4)*np.clip((301.5+EX-tt)/2.2,0,1))[:,None]
with wave.open(sys.argv[2],'wb') as o: o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((mix*24800).astype('<i2').tobytes())
v=E>.5; db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1)
print('peak',round(abs(mix).max(),3),'| voice vs bed while speaking: %.1f dB'%(db(vo[v])-db((mix-vo[:,None]*(mix.std()/max(mix.std(),1e-9)))[v].mean(1)*0+(mus*((1-.82*Q)*(1-.25*F_))[:,None]+fx*.42*(1-.72*E)[:,None])[v].mean(1))),'| level',db(mix))
