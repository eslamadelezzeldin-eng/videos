# original closing music, synthesised here: a soft close under "Thank You", silence on black, then a cheerful tune with one card per bar
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
def track(end, n, SR):
    """stereo music from T0 to the end; n cards, one per 1.5 s bar from 1624.2"""
    T0=1614.0; rng=np.random.default_rng(7); N=int((end-T0)*SR); dry=np.zeros((N,2)); wet=np.zeros((N,2)); hz=lambda m: 440*2**((m-69)/12)
    def put(x,t,g,pan=0.,rv=.25):
        i=int((t-T0)*SR); x=x[:max(0,N-i)]; s=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.414; dry[i:i+len(x)]+=s; wet[i:i+len(x)]+=s*rv
    tt=lambda d: np.arange(int(d*SR))/SR
    filt=lambda x,f,k: sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
    memo={}
    def pluck(m,d=1.1,br=.5):                      # nylon string (Karplus-Strong)
        if (m,d) in memo: return memo[m,d]
        p=SR/hz(m); L=int(p); b=np.convolve(rng.uniform(-1,1,L),[.25,.5,.25],'same'); K=int(d*SR); y=np.zeros(K+L); y[:L]=b-b.mean()
        for a in range(L,K+L,L-1):
            e=min(a+L-1,K+L); q=np.arange(a,e); y[q]=.996*(.5*y[q-L]+.5*y[np.maximum(q-L-1,0)])
        y=y[:K]*np.minimum(1,(K-np.arange(K))/(.05*SR)); y=np.interp(np.arange(K)*(L+.5)/p,np.arange(K),y); memo[m,d]=y/np.abs(y).max(); return memo[m,d]
    def mar(m,d=.9): x=tt(d); f=hz(m); return np.minimum(1,x*900)*(np.sin(2*np.pi*f*x)*np.exp(-x*6)+.35*np.sin(2*np.pi*f*3.93*x)*np.exp(-x*22)+.12*np.sin(2*np.pi*f*9.2*x)*np.exp(-x*45))
    def bell(m,d=2.2): x=tt(d); f=hz(m); return np.minimum(1,x*900)*(np.sin(2*np.pi*f*x)*np.exp(-x*2.6)+.4*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*6)+.15*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*14))
    def pad(m,d): x=tt(d); f=hz(m); e=np.minimum(1,x/.35)*np.minimum(1,(d-x)/.7); return e*sum(np.sin(2*np.pi*f*c*x+k)*a for k,(c,a) in enumerate(((1,.5),(1.003,.5),(2,.16),(3,.05))))
    def bass(m,d=.5): x=tt(d); f=hz(m); return np.minimum(1,x*300)*np.exp(-x*4.5)*np.minimum(1,(d-x)*40)*(np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x))
    def kick(): x=tt(.25); return np.sin(2*np.pi*(52*x+5.5*(1-np.exp(-x*32))))*np.exp(-x*15)
    def clap(): x=tt(.2); return filt(rng.standard_normal(len(x)),[900,4200],'band')*(np.exp(-x*28)+.7*(x>.012)*np.exp(-np.maximum(0,x-.012)*32))
    def shk(): x=tt(.07); return filt(rng.standard_normal(len(x)),6500,'high')*np.minimum(1,x*150)*np.exp(-x*55)
    CH=dict(C=(48,(60,64,67,72)),G=(43,(59,62,67,71)),A=(45,(60,64,69,72)),F=(41,(60,65,69,72)))
    def strum(c,t,g,up=False,d=1.1):
        for k,m in enumerate(CH[c][1][::-1] if up else CH[c][1]): put(pluck(m,d),t+k*.011,g*(.8 if up else 1),.35-.1*k,.2)
    # soft close
    for k,c in enumerate('CAFG'):
        t=1614.85+k*1.2; b,ch=CH[c]
        for m in ch[:3]: put(pad(m,1.75),t,.035,(m%5-2)*.15,.5)
        put(bass(b,1.1),t,.09,0,.2)
        for i,m in enumerate(ch): put(bell(m+12,1.8),t+i*.15,.04,-.3+.2*i,.6)
    # the tune
    S=.1875; B0=1624.2; bars=[('C',B0-3,0),('G',B0-1.5,0)]+[('CGAF'[i%4] if i<n-1 else 'F',B0+i*1.5,1) for i in range(n)]+[('G',B0+n*1.5,2)]
    ML=dict(C=(((0,76),(3,79),(4,76),(6,72)),((0,76),(3,79),(4,84),(6,79))),G=(((0,74),(3,79),(4,74),(6,71)),((0,83),(2,81),(4,79),(6,74))),A=(((0,72),(3,76),(4,81),(6,79)),((0,76),(3,81),(4,84),(6,81))),F=(((0,81),(2,79),(4,77),(6,76)),((0,81),(2,84),(4,81),(6,79)))); seen={}
    for c,t,lv in bars:
        b,ch=CH[c]; v=seen.get(c,0) if lv else 0; seen[c]=v+(lv>0)
        for p in (0,4): put(bass(b if p==0 else b+(7 if c!='F' else 12)),t+p*S,.17,0,.05)
        if lv==0:
            for p,m in ((0,ch[0]),(2,ch[1]),(3,ch[2]),(4,ch[3]),(6,ch[2])): put(pluck(m+12,.5),t+p*S,.11,-.2+.1*p,.3)
            for p in (2,6): put(shk(),t+p*S,.06,.3)
            continue
        for p in (0,2,3,5,6,7): strum(c,t+p*S,.062 if p in(0,5) else .046,p in(3,5,7),.7)
        for p in range(8): put(shk(),t+p*S,.075 if p%2 else .045,.35,.1)
        for p in (0,4): put(kick(),t+p*S,.3,0,.05)
        for p in (2,6): put(clap(),t+p*S,.075,-.15,.35)
        mel=((0,79),(1,81),(2,83),(4,86)) if lv==2 else ML[c][v%2]
        for p,m in mel: put(mar(m),t+p*S,.15,-.1,.3); put(bell(m+12,1.2),t+p*S,.03,.25,.5)
    CE=B0+n*1.5+1.6; W=CE+1.15
    for i,m in enumerate((67,71,74,77,79,83)): put(mar(m),W-.95+i*.15,.07+.012*i,-.4+.16*i,.4)       # run up to the wink
    for m in (60,64,67,72,76): put(pluck(m,1.6),W,.09,(m%7-3)*.12,.4); put(pad(m,2.2),W,.022,0,.5)
    put(bass(36,1.2),W,.22); put(kick(),W,.32); put(clap(),W,.09,0,.5)
    for i,m in enumerate((84,88,91,96)): put(bell(m,2.4),W+i*.05,.06,-.3+.2*i,.6)
    put(bass(36,.5),CE+2.62,.16); put(pluck(48,1),CE+2.62,.08,0,.4); put(bell(84,1.2),CE+2.62,.035,0,.6)
    x=tt(1.3); ir=np.stack([filt(rng.standard_normal(len(x)),[300,6000],'band') for _ in 'lr'],1)*np.exp(-x*4.2)[:,None]; ir/=np.sqrt((ir**2).sum(0)); r=np.stack([fftconvolve(wet[:,k],ir[:,k])[:N] for k in (0,1)],1)
    out=dry+.75*r; f=np.minimum(1,(N-np.arange(N))/(.35*SR)); return T0,out*f[:,None]
