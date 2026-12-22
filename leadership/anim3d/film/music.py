# original closing music, synthesised here: soft strings under "Thank You", silence on black, then a grand orchestral theme with one card per bar
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
def track(end, n, SR):
    """stereo music from T0 to the end; n cards, one per 1.5 s bar from 1624.2"""
    T0=1614.0; rng=np.random.default_rng(7); N=int((end-T0)*SR); dry=np.zeros((N,2)); wet=np.zeros((N,2)); hz=lambda m: 440*2**((m-69)/12)
    def put(x,t,g,pan=0.,rv=.4):
        i=int((t-T0)*SR); x=x[:max(0,N-i)]; s=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.414; dry[i:i+len(x)]+=s; wet[i:i+len(x)]+=s*rv
    tt=lambda d: np.arange(int(d*SR))/SR
    filt=lambda x,f,k: sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
    env=lambda x,d,a,r: np.minimum(1,x/a)*np.clip((d-x)/r,0,1)
    memo={}
    def strings(m,d,att=.12,cut=2600):             # a section: five slightly detuned bowed voices
        k0=(m,round(d,3),att,cut)
        if k0 not in memo:
            x=tt(d); y=0; f0=hz(m)
            for v in range(5):
                f=f0*2**((v-2)*4.5/1200); ph=2*np.pi*f*x+.006*f0/5.2*np.sin(2*np.pi*(5.0+.17*v)*x+v)*np.minimum(1,x/.4)+v*1.7
                for k in range(1,min(18,int(9000/f0))+1): y=y+np.sin(k*ph+k*v)/k/(1+(k*f0/cut)**2)
            memo[k0]=y*env(x,d,att,.22)/4
        return memo[k0]
    def brass(m,d,br=1.):                          # horns and trumpets: the tone opens up as the note swells
        x=tt(d); f0=hz(m); e=env(x,d,.045,.14)*(.78+.22*np.exp(-x*5)); y=0
        for v in (-1,1):
            ph=2*np.pi*f0*2**(v*3/1200)*x+.004*f0/5.5*np.sin(2*np.pi*5.5*x)*np.clip((x-.25)/.3,0,1)-.10*np.exp(-x*30)
            for k in range(1,min(16,int(9000/f0))+1): y=y+np.sin(k*ph)*np.exp(-k*f0/(320+850*br*e))*(1 if k>1 else .8)
        return y*e*.8
    def harp(m,d=1.6): x=tt(d); f=hz(m); return np.minimum(1,x*700)*sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*(2.6+1.8*k))/k**1.3 for k in range(1,7))
    def bell(m,d=2.6): x=tt(d); f=hz(m); return np.minimum(1,x*900)*(np.sin(2*np.pi*f*x)*np.exp(-x*2.2)+.4*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*5)+.15*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*12))
    def timp(m,d=1.4): x=tt(d); f=hz(m); return np.minimum(1,x*500)*(sum(np.sin(2*np.pi*f*r*x*(1+.012*np.exp(-x*20)))*a*np.exp(-x*q) for r,a,q in ((1,1,3.2),(1.5,.5,4.5),(1.98,.3,6),(2.44,.15,8))))+filt(rng.standard_normal(len(x)),[80,700],'band')*np.exp(-x*40)*.8
    def boom(d=1.8): x=tt(d); return np.sin(2*np.pi*(38*x+2.2*(1-np.exp(-x*22))))*np.exp(-x*3)
    def snare(): x=tt(.18); return .3*filt(rng.standard_normal(len(x)),[900,3800],'band')*np.exp(-x*26)+.16*np.sin(2*np.pi*190*x)*np.exp(-x*35)
    def crash(d=2.8): x=tt(d); return .4*filt(rng.standard_normal(len(x)),[2500,8000],'band')*np.exp(-x*1.9)*np.minimum(1,x*60)
    def swell(d): x=tt(d); return .4*filt(rng.standard_normal(len(x)),[2000,7000],'band')*(x/d)**3*np.clip((d-x)/.03,0,1)
    CH=dict(C=(36,(55,60,64,67)),G=(31,(55,59,62,67)),A=(33,(57,60,64,69)),F=(29,(57,60,65,69)),D=(38,(57,62,65,69)))
    def chord(c,t,d,g,hi=False,att=.12):
        b,ch=CH[c]; put(strings(b+12,d,att,1500),t,g*1.25,.35); put(strings(b,d,att,900),t,g*1.2,.2)
        for i,m in enumerate(ch): put(strings(m,d,att),t,g*.72,-.45+.25*i)
        if hi:
            for i,m in enumerate(ch[1:]): put(strings(m+12,d,att,4200),t,g*.42,-.6+.25*i)
    # soft close under the last words on screen
    for k,c in enumerate('CAFG'):
        t=1614.75+k*1.2; chord(c,t,1.55,.03,False,.35)
        for i,m in enumerate(CH[c][1]): put(harp(m+12),t+i*.15,.05,-.4+.25*i,.6)
    # the curtain opens: rising strings, harp run, timpani roll into the theme
    B0=1624.2; Q=.1875; t=B0-3
    chord('F',t,1.62,.034,False,.25); chord('G',t+1.5,1.58,.045,True,.2); put(timp(43),t,.2); put(swell(1.45),B0-1.45,.10,.2)
    for i,m in enumerate((53,57,60,65,69,72,77,81)): put(harp(m),t+i*Q/2,.075,-.5+.13*i,.5)
    for i,m in enumerate((55,59,62,67,71,74,79,83)): put(harp(m),t+1.5+i*Q/2,.08,-.5+.13*i,.5)
    for i in range(16): put(timp(43,.5),B0-1.5+i*Q/2,.03+.008*i,-.1)
    # theme: positions and lengths in eighth notes
    ML=dict(C=(((0,3,72),(3,1,76),(4,4,79)),((0,3,79),(3,1,76),(4,4,84))),G=(((0,3,74),(3,1,79),(4,4,83)),((0,3,83),(3,1,81),(4,4,79))),A=(((0,3,84),(3,1,83),(4,4,81)),((0,3,81),(3,1,84),(4,4,88))),F=(((0,3,81),(3,1,79),(4,2,77),(6,2,81)),((0,3,84),(3,1,81),(4,4,77)))); seen={}
    bars=['CGAF'[i%4] if i<n-1 else 'F' for i in range(n)]+['G']
    for i,c in enumerate(bars):
        t=B0+i*1.5; last=i==n; full=i>=n-3; v=seen.get(c,0); seen[c]=v+1; b,ch=CH[c]; g=.040+.014*min(1,i/max(1,n-2))
        chord(c,t,1.62,g,i>=2)
        for p in (range(8) if full else (0,2,3,4,6,7)):                       # driving low strings
            put(strings(b+12,Q*1.05,.012,2200),t+p*Q,g*1.0,.35,.25)
        mel=((0,2,79),(2,2,81),(4,2,83),(6,2,86)) if last else ML[c][v%2]
        for p,l,m in mel:
            put(brass(m-12,l*Q+.05,.8),t+p*Q,.07,-.3); put(strings(m,l*Q+.12,.07,3000),t+p*Q,.06,-.5)
            if full: put(brass(m,l*Q+.04,.9),t+p*Q,.026,.25)
        for j,m in enumerate(ch[:3]): put(brass(m-12 if m>60 else m,1.42,.45),t,.03,.1+.15*j)
        put(timp(b+12),t,.15,-.1); put(timp(b+12 if c=='G' else b+19 if b+19<50 else b+7),t+4*Q,.08,.1); put(boom(),t,.09)
        for p,a in ((2,.5),(3,.35),(6,.6),(7,.4))+(((4.5,.3),(5,.4)) if full else ()): put(snare(),t+p*Q,.075*a*(1.2 if full else .8),.15)
        if i%4==0 or i==n-3: put(crash(),t,.05,.3,.5)
        for j,m in enumerate(ch+tuple(q+12 for q in ch)): put(harp(m+12,.9),t+j*Q,.028,.5-.12*j,.5)
    # hold on the dominant while the camera returns, then the final hit on the wink
    CE=B0+n*1.5+1.6; W=CE+1.15; h=W-(B0+(n+1)*1.5)
    chord('G',W-h,h+.06,.05,True,.05); put(brass(74,h,1.),W-h,.06,-.3); put(brass(67,h,.8),W-h,.06,.2); put(swell(h),W-h,.14,.1)
    for i in range(int(h/.055)): put(timp(43,.4),W-h+i*.055,.02+.045*(i*.055/h),-.05)
    for i in range(int(h/.05)): put(snare(),W-h+i*.05,.012+.035*(i*.05/h),.15)
    d=1.9; chord('C',W,d,.055,True,.05)
    for j,(m,g) in enumerate(((60,.075),(67,.06),(72,.07),(76,.05),(79,.045),(84,.04))): put(brass(m,d*.72,.9),W,g*.6,-.4+.16*j,.5)
    put(timp(36,2),W,.2); put(boom(2.2),W,.16); put(crash(3),W,.10,.2,.6); put(snare(),W,.08)
    for i,m in enumerate((84,88,91,96)): put(bell(m),W+i*.05,.045,-.3+.2*i,.6)
    put(timp(36,1),CE+2.62,.12); put(boom(1),CE+2.62,.1)                      # the curtain shuts
    x=tt(2.0); ir=np.stack([filt(rng.standard_normal(len(x)),[180,5200],'band') for _ in 'lr'],1)*(np.exp(-x*2.9)*np.minimum(1,x/.012))[:,None]; ir/=np.sqrt((ir**2).sum(0)); r=np.stack([fftconvolve(wet[:,k],ir[:,k])[:N] for k in (0,1)],1)
    out=dry+.8*r; a,b=int((1619.75-T0)*SR),int((1621.15-T0)*SR); g=np.ones(N); g[a:b]=np.maximum(.0,1-np.arange(b-a)/(.5*SR)); g*=np.minimum(1,(N-np.arange(N))/(.5*SR)); out=out*g[:,None]
    ref=np.sqrt((out[int(10*SR):int((W-T0)*SR)]**2).mean()); out*=.07/ref; out=.45*out+.55*sosfilt(butter(1,3200,'low',fs=SR,output='sos'),out,axis=0)   # warm, never harsh
    return T0,np.tanh(out*1.15)/1.15
