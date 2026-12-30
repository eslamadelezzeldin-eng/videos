"""Alternative closes under the logo, 229.5 s to the end.  closes.py STYLE FILM.wav OUT.wav   STYLE: trailer | oriental | electro | groove
The three spoken words and the last hit fall on one grid: k beats around the hit at 8.0 s, 106 bpm."""
import sys,wave,subprocess,tempfile,mido,numpy as np
from music import Score
SF='/usr/share/sounds/sf2/MuseScore_General_Full.sf2'; SR=44100; D=15.; N=int(D*SR); BT=1.1333/2; g=lambda k:8.0+BT*k; STY,SRC,OUT=sys.argv[1:4]
rng=np.random.default_rng(8); T=lambda d:np.arange(int(d*SR))/SR; hz=lambda m:440*2**((m-69)/12)
S=Score(60); used={}                                  # 60 bpm: beats are seconds
def I(name,prog,pan=64,vol=112): S.inst(name,prog,vol,pan,0)
def n(i,m,t,d,v): S.n(i,m,t,d,min(122,v),.004)
dry=np.zeros((N,2)); wet=np.zeros((N,2)); PUMP=[]; syn=np.zeros((N,2))
def band(x,a,b): X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR); H=1/(1+(f/b)**4)*(f/a)**2/(1+(f/a)**2); return np.fft.irfft(X*(H if x.ndim==1 else H[:,None]),len(x),axis=0)
def add(x,t,gain=1.,send=.2,bus=None):
    i=int(t*SR); x=x if x.ndim==2 else np.stack([x,x],1)
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]*gain; b=dry if bus is None else bus; b[i:i+len(x)]+=x; wet[i:i+len(x)]+=x*send
def fade(x,a=.004,r=.05): e=np.minimum(1,np.arange(len(x))/(a*SR))*np.minimum(1,np.arange(len(x))[::-1]/(r*SR)); return x*(e if x.ndim==1 else e[:,None])
def saw(ms,d,cut=(6000,1500),det=.09,nv=7,dec=1.5): # wide detuned saws; the filter closes from cut[0] to cut[1]
    t=T(d); o=np.zeros((len(t),2))
    for m in ms:
        for j in range(nv):
            F=hz(m+det*(j-(nv-1)/2)/(nv-1)*2); s=2*((F*t+rng.random())%1)-1; p=j/(nv-1); o+=np.stack([s*np.cos(p*1.57),s*np.sin(p*1.57)],1)
    o/=len(ms)**.6*nv**.5; e=np.exp(-t*dec)[:,None]; return fade(band(o,40,cut[1])*(1-e)+band(o,40,cut[0])*e)
def boom(d=2.5,f=40): t=T(d); return np.sin(2*np.pi*(f*t+5.5*(1-np.exp(-t*16))))*np.exp(-t*1.9)+band(rng.standard_normal(len(t)),50,500)*np.exp(-t*14)
def kick(): t=T(.45); return np.sin(2*np.pi*(48*t+6*(1-np.exp(-t*38))))*np.exp(-t*8.5)+band(rng.standard_normal(len(t)),2000,9000)*np.exp(-t*220)*.35
def clap(): t=T(.4); e=sum(np.where(t>=q,np.exp(-(t-q)*(70 if q<.03 else 16)),0) for q in(0,.011,.022,.033)); return band(rng.standard_normal((len(t),2)),900,8000)*e[:,None]*.6
def snare(): t=T(.35); return band(rng.standard_normal(len(t)),700,9000)*np.exp(-t*18)+np.sin(2*np.pi*190*t)*np.exp(-t*24)*.7
def hat(d=.05): t=T(max(.08,d*3)); return band(rng.standard_normal((len(t),2)),7000,16000)*np.exp(-t/d*1.3)[:,None]
def crash(): t=T(4); return band(rng.standard_normal((len(t),2)),3000,15000)*(np.exp(-t*1.4)*.7+np.exp(-t*12))[:,None]
def rise(d): t=T(d); x=rng.standard_normal((len(t),2)); return fade((band(x,900,3500)*(1-t/d)[:,None]+band(x,3500,15000)*(t/d)[:,None])*((t/d)**2.4)[:,None],.01,.006)
def doum(): t=T(.6); return np.sin(2*np.pi*(82*t+1.6*(1-np.exp(-t*30))))*np.exp(-t*8)+band(rng.standard_normal(len(t)),200,900)*np.exp(-t*60)*.4
def tek(v=1): t=T(.16); return (np.sin(2*np.pi*410*t)*.35+np.sin(2*np.pi*905*t)*.3)*np.exp(-t*45)+band(rng.standard_normal(len(t)),1800,8500)*np.exp(-t*70)*v
def riq(): t=T(.12); return band(rng.standard_normal((len(t),2)),6500,14000)*np.exp(-t*38)[:,None]
inst=1.
if STY=='trailer':     # cinema trailer: ticking, three braams, silence, one enormous hit
    I('ch',52); I('tp',57,72); I('hn',60,50); I('cb',43,80); I('tr',44,54); I('pn',0)
    for i in range(27): add(band(rng.standard_normal(1500),2500,9000)*np.exp(-np.arange(1500)/220),.25+BT/2*i,.10+.006*i,.5)
    for i,m in enumerate((60,63,67,72)): n('pn',m,.52+.375*i,2.5,88); n('pn',m-24,.52+.375*i,2.5,80); add(boom(1.2,46),.52+.375*i,.10,.3)
    n('tr',48,.1,7.4,70); n('tr',55,.1,7.4,60); add(rise(3.6),1.0,.10,.5)
    for t,r,c in((4.6,36,(60,63,67)),(5.73,32,(60,63,68)),(6.83,34,(58,62,65))):
        add(np.tanh(saw((r,r+12,r+12.05,r+19),1.35,(3800,300),.12,5,2.6)*2.2),t,.20,.55); add(boom(1.6),t,.32,.35)
        [(n('tp',m,t,.95,112),n('hn',m,t,.95,108)) for m in c]; n('cb',r,t,1,118); n('tp',r+12,t,.95,116)
    add(rise(1.0),6.72,.34,.3)
    for t,a in((8.0,1.),(10.27,.55)):
        add(np.tanh(saw((24,36,36.06,43,48),4.2,(6000,260),.13,7,1.1)*2.4),t,.26*a,.6); add(boom(4,36),t,.62*a,.4); add(snare(),t,.3*a,1.); add(crash(),t,.13*a,.6)
        for m in(60,64,67,72): [n(i,m-o,t,3.2,120*a+8) for i,o in(('ch',0),('hn',12),('tp',12))]; n('ch',m+12,t,3.2,92*a)
        n('cb',36,t,3.4,122*a)
elif STY=='oriental':  # grand takht: qanun, oud, unison strings, darbuka in maqsum, D hijaz
    I('q',15,40); I('o',24,80); I('v',48,52); I('v2',49,76); I('c',42,90); I('ch',52); I('fl',73,46); I('b',43)
    H=[62,63,66,67,69,70,73,74,75,78,79,81,82,85,86]
    for i in range(12): n('q',H[i],.45+.125*i,1.4,72+3*i)
    [n('v2',m,.1,4.3,58) for m in(50,57,62)]; n('b',38,.1,4.3,72)
    for i in range(17): n('q',(86,82,81,79,78,75,74,73)[i%8]-(12 if i>8 else 0),2.2+.085*i,.6,70+(12 if i%4==0 else 0))
    for t,c,r in((4.6,(62,66,69,74),38),(5.73,(63,67,70,75),39),(6.83,(61,67,70,73),45)):
        for m in c: n('v',m,t,.8,112); n('v2',m,t,.9,100); n('q',m+12,t,1,104); n('ch',m,t,.9,84)
        n('o',r+12,t,1,118); n('c',r+12,t,.9,118); n('b',r,t,1,116); add(doum(),t,.42,.3); add(tek(),t+BT/2*1.5,.12,.4); add(tek(),t+BT/2*3,.16,.4); add(riq(),t+BT/2*1.5,.10,.4)
    for i in range(8): n('q',H[7+i%8] if i<7 else 86,7.42+.07*i,.4,86+4*i); add(tek(.7),7.42+.0708*i,.06+.014*i,.3)
    L=[(74,0,1),(75,1,.5),(78,1.5,.5),(79,2,1),(78,3,.5),(75,3.5,.5),(78,4,.5),(79,4.5,.5),(81,5,1),(79,6,.33),(78,6.33,.33),(75,6.67,.33),(73,7,.5),(75,7.5,.5)]
    for m,k,d in L:
        t=g(k); L_=d*BT
        n('v',m,t,L_*1.02,120); n('v',m-12,t,L_*1.02,112); n('v2',m,t,L_*1.05,110); n('c',m-24,t,L_,112); n('o',m-12,t,L_,118); n('fl',m,t,L_,96)
        for j in range(max(1,int(round(d*4)))): n('q',m,t+j*BT/4,.3,112-14*(j>0)); n('q',m+12,t+j*BT/4,.3,92-14*(j>0))
    for b,r,c in((0,38,(50,57,62,66)),(4,43,(50,55,58,62))): [n('ch',m,g(b),2.2,92) for m in c]; [n('v2',m,g(b),2.2,76) for m in c]; [n('b',r,g(b+x),.5,116) for x in(0,1.5,2.5)]
    for b in(0,4):
        for x in(0,2): add(doum(),g(b+x),.46,.25)
        for x,v in((.5,1),(1.5,1),(3,1),(.75,.4),(1.25,.4),(2.5,.5),(2.75,.4),(3.5,.6),(3.75,.45)): add(tek(),g(b+x),.21*v,.35)
        for x in range(8): add(riq(),g(b+x*.5),.10 if x%2 else .06,.3)
    for m in(62,66,69,74,78,86): n('v',m,g(8),1.5,120); n('q',m,g(8),2,116); n('ch',m-12 if m>74 else m,g(8),1.5,104)
    n('b',38,g(8),1.8,122); n('c',50,g(8),1.6,120); n('o',50,g(8),2,122); add(doum(),g(8),.6,.5); add(crash(),g(8),.07,.4); add(crash(),8.0,.08,.4); add(boom(2),8.0,.25,.3)
elif STY=='electro':   # modern launch: filtered chords open up into a big drop
    I('pl',46,50); I('bl',9,70); I('ch',52)
    for i in range(int(4.5/(BT/4))): t=.12+i*BT/4; c=(60,64,67,72,76,72,67,64); p=c[i%8]; add(saw((p+12,),.22,(1200+140*i,500),.05,3,14),t,.045+.0011*i,.5)
    for i,m in enumerate((67,72,76,79)): n('bl',m+12,.52+.375*i,2,92); n('pl',m,.52+.375*i,2,100)
    add(saw((48,55,60,64),4.4,(500,900),.08,7,.3),.1,.055,.5)
    for t,c,r in((4.6,(57,60,65,69),29),(5.73,(59,62,67,71),31),(6.83,(59,62,67,74),31)): add(saw(c+(c[-1]+12,),.9,(7000,900),.1,7,3),t,.24,.35); add(np.tanh(np.sin(2*np.pi*hz(r+12)*T(.9))*2)*np.exp(-T(.9)*2),t,.24,.0); add(kick(),t,.5,.05); add(clap(),t+BT,.22,.35)
    for i in range(16): add(snare(),6.87+i*BT/8,.03+.014*i,.3)
    add(rise(2.2),5.6,.26,.3); add(crash(),8.0,.15,.4); add(boom(2.2,42),8.0,.35,.2)
    P=[(0,(57,60,64,69,72),33),(2,(57,60,65,69,72),29),(4,(55,60,64,67,72),36),(6,(55,59,62,67,74),31)]
    for k,c,r in P:
        for x in(0,.75,1.5): add(saw(c+(c[-1]+7,),BT*(.62 if x<1.5 else .45),(11000,3500),.13,7,2),g(k+x),.27,.3,syn)
        for x in(0,.5,.75,1.25,1.5): t=T(BT*.42); b=2*((hz(r+12)*t)%1)-1; add(fade(np.tanh(band(b,30,900)*2.2+np.sin(2*np.pi*hz(r)*t)*1.2)),g(k+x),.24,.02,syn)
    for m,k,d in((76,0,.75),(79,.75,.75),(84,1.5,1),(81,2.5,.5),(84,3,1),(83,4,.75),(84,4.75,.75),(88,5.5,.5),(86,6,1),(83,7,1)): add(saw((m,m+12),BT*d*.95,(12000,6000),.1,5,1),g(k),.13,.6,syn); n('bl',m+12,g(k),1,90)
    for k in range(8): add(kick(),g(k),.62,.03); PUMP.append(g(k)); [add(hat(.03 if x!=.5 else .09),g(k+x),.05 if x!=.5 else .11,.1) for x in(0,.25,.5,.75)]
    for k in(1,3,5,7): add(clap(),g(k),.34,.35)
    add(kick(),g(8),.7,.1); add(boom(2,42),g(8),.35,.2); add(crash(),g(8),.12,.4); add(saw((48,55,60,64,67,72,79),1.9,(12000,500),.13,7,1.6),g(8),.34,.6)
else:                  # groove: boom-bap drums, Rhodes, upright bass, brass section
    I('r',4,52); I('b',32); I('br',61,60); I('t',56,74); I('sx',65,48); I('v',11,80); I('gt',27,88)
    for k,c,r in((-14,(60,64,67,71,74),41),(-10,(59,62,65,69,76),43)): [n('r',m,g(k)+.012*i,2.2,84) for i,m in enumerate(c)]; n('b',r-(0 if r<43 else 0),g(k),1,104); n('b',r+7,g(k+2.5),.4,92)
    for i,m in enumerate((67,72,76,79)): n('v',m+12,.52+.375*i,1.5,88)
    for t,c,r in((4.6,(65,69,72,76),41),(5.73,(67,71,74,77),43),(6.83,(67,71,74,81),43)):
        for m in c: n('br',m,t,.34,120); n('t',m,t,.3,112); n('sx',m-12,t,.32,108); n('r',m,t,.9,100)
        n('b',r,t,.8,120)
    def beat(k0,k1,a=1.):
        for k in range(k0,k1):
            j=(k-k0)%4
            for x,v in((0,1),(.58,.6)): add(hat(.035),g(k+x),.10*v*a,.08)
            if j in(1,3): add(snare(),g(k),.36*a,.22); add(clap(),g(k),.12*a,.2)
            if j==0: add(kick(),g(k),.62*a,.03)
            if j==2: add(kick(),g(k+.58),.5*a,.03); add(kick(),g(k),.34*a,.03)
    for i in range(1200//40): add(band(rng.standard_normal(60),1500,8000),rng.random()*7.8,.05,0)   # vinyl dust
    beat(-14,-1,.72); [add(snare(),g(-1+x),.2+.1*i,.2) for i,x in enumerate((0,.33,.58,.83))]
    beat(0,8); add(crash(),8.0,.10,.3)
    for k,c,r in((0,(64,67,71,74),36),(2,(64,67,72,76),45),(4,(65,69,72,76),38),(6,(65,69,71,76),43)):
        [n('r',m,g(k)+.01*i,1.0,104) for i,m in enumerate(c)]; [n('gt',m,g(k+x),.12,84) for m in c[1:] for x in(1,1.58)]
        for x,m in((0,r),(.58,r),(1,r+7),(1.58,r+10 if r!=36 else r+12)): n('b',m,g(k+x),.3,118)
    for k,c in((0,(67,72,76,79)),(.58,(67,72,76,79)),(1.58,(69,74,77,81)),(2,(69,72,76,84)),(4,(69,74,77,81)),(4.58,(69,74,77,81)),(5.58,(71,74,79,83)),(6,(71,77,79,86)),(7,(71,74,77,83)),(7.58,(71,74,77,83))):
        L_=.2 if k not in(2,6) else .62
        for m in c: n('br',m,g(k),L_,120); n('t',m,g(k),L_,114); n('sx',m-12,g(k),L_,108)
    for m in(60,64,67,71,74,79): n('br',m,g(8),.9,122); n('t',m,g(8),.9,112); n('r',m,g(8),1.9,110); n('v',m+12,g(8)+.03,1.8,80)
    n('b',36,g(8),1.8,122); add(kick(),g(8),.75,.1); add(snare(),g(8),.35,.4); add(crash(),g(8),.13,.4)
# --- instruments, pump, hall ---
f=mido.MidiFile(ticks_per_beat=960); t=mido.MidiTrack(); f.tracks.append(t); t.append(mido.MetaMessage('set_tempo',tempo=1000000)); c=0
for b,_,m in sorted(S.ev,key=lambda e:(e[0],e[1])): u=int(b*960); t.append(m.copy(time=max(0,u-c))); c=max(c,u)
with tempfile.TemporaryDirectory() as tmp:
    f.save(tmp+'/a.mid'); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','.6','-r',str(SR),'-F',tmp+'/a.wav',SF,tmp+'/a.mid'],check=True,stdout=subprocess.DEVNULL)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',tmp+'/a.wav','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
add(x.astype(float),0,{'trailer':1.1,'oriental':1.5,'electro':1.0,'groove':1.5}[STY],{'trailer':.6,'oriental':.4,'electro':.4,'groove':.16}[STY])
p=np.ones(N); tt=np.arange(N)/SR
for a in PUMP: q=(tt>=a)&(tt<a+BT); p[q]=np.minimum(1,.22+((tt[q]-a)/BT)*1.5)
dry+=syn*p[:,None]
t=T(2.6); L=N+len(t); out=dry
for c in(0,1): ir=band(rng.standard_normal(len(t)),200,6500)*np.exp(-t*{'trailer':2.,'groove':5.}.get(STY,3.)); ir/=np.sqrt((ir**2).sum()); out[:,c]=out[:,c]+.6*np.fft.irfft(np.fft.rfft(wet[:,c],L)*np.fft.rfft(ir,L),L)[:N]
out=band(out,28,17500); ref=np.percentile(np.abs(out[int(8*SR):]),99.5); out=np.tanh(out/ref*1.0)*.86
w=wave.open(SRC); film=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32000.; F=int(245.5*SR); o=np.zeros((F,2)); o[:min(F,len(film))]=film[:F]; k=int(229.5*SR); o[k-int(.15*SR):k]*=np.linspace(1,0,int(.15*SR))[:,None]; o[k:]=0; m=min(N,F-k); o[k:k+m]=out[:m]
with wave.open(OUT,'wb') as h: h.setnchannels(2);h.setsampwidth(2);h.setframerate(SR);h.writeframes((o*32000).astype('<i2').tobytes())
d=lambda a,b:round(20*np.log10(np.sqrt((out[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
raw=lambda z,a,b:round(20*np.log10(np.sqrt((z[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
print(STY,'intro',d(.5,4.5),'words',d(4.6,7.6),'hit',d(8,12),'tail',d(13,14.5),'| instr share at hit',raw(x*1.,8,12),'all',raw(dry/ref*.86,8,12))
