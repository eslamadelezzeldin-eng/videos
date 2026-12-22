# scene sounds for the story minute; times are absolute narration seconds
import wave, numpy as np
from scipy.signal import butter, sosfilt
SR=48000; A,B=303.07,363.9; n=int((B-A)*SR); out=np.zeros((n,2)); rng=np.random.default_rng(4); pi2=2*np.pi
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def norm(x): return x/np.abs(x).max()
def put(x,t,g,pan=0.0):
    i=int((t-A)*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,n-i)]; out[i:i+len(x),0]+=x*g*(1-max(0,pan)); out[i:i+len(x),1]+=x*g*(1+min(0,pan))
def T(d): return np.arange(int(d*SR))/SR
def bed(t0,t1,lo,hi,g,lfo=0.3,fade=.5):
    t=T(t1-t0); x=norm(bp(rng.standard_normal(len(t)),lo,hi))*(.7+.3*np.sin(pi2*lfo*t)); put(x*np.clip(np.minimum(t,t[-1]-t)/fade,0,1),t0,g)
def whoosh(t,g=.13,d=.6,lo=250,hi=2500): x=T(d); put(norm(bp(rng.standard_normal(len(x)),lo,hi))*np.sin(np.pi*x/d)**2,t-d*.55,g)
def tone(t,f,g,d=.25,dec=14,slide=0,pan=0): x=T(d); put(np.sin(pi2*(f*x+slide*x*x/2))*np.exp(-x*dec)*np.minimum(1,x*400),t,g,pan)
def bell(t,g=.07,fs=(659.25,987.77,1318.5)): 
    for k,f in enumerate(fs): tone(t+k*.09,f,g,1.6,3)
def thud(t,g=.3,f=95): x=T(.35); put(np.sin(pi2*np.cumsum(f*np.exp(-x*9)+35)/SR)*np.exp(-x*13),t,g); put(norm(bp(rng.standard_normal(len(x)),200,1400))*np.exp(-x*45),t,g*.4)
def step(t,g=.07,pan=0): x=T(.09); put(norm(bp(rng.standard_normal(len(x)),180,900))*np.exp(-x*55),t,g,pan)
def ding(t,pan): tone(t,1175,.045,.3,14,pan=pan); tone(t+.08,1568,.045,.35,12,pan=pan)
def ring(t,pan):
    x=T(.4); put((np.sin(pi2*1400*x)+np.sin(pi2*1750*x))*.5*(np.sin(pi2*22*x)>0)*np.exp(-x*3),t,.035,pan)
def tick(t): tone(t,2400,.03,.05,90)
# office
bed(303.07,312.9,80,300,.05); 
for i in range(21):
    t=305.5+i*.235; p=float(np.cos(i*2.4))*.6; [ding,ring,lambda t,p:tick(t)][i%3](t+.3,p); whoosh(t+.25,.03,.35,600,3000)
for k in range(9): tick(309.4+k*.17)
for k in range(3): thud(310.95+k*.62,.1,140)
whoosh(313.1,.15,1.1); bell(313.5,.045)
whoosh(316.9,.08,.6)
for t in (317.25,317.65,318.05): thud(t+.22,.22,120); tone(t+.24,880,.04,.3,10)
tone(319.6,440,.06,.6,5,slide=500); bell(319.75,.035,(1318.5,1760))
for k in range(9): step(319.3+k*.17,.06,.4)
whoosh(321.1,.09,.9)
# map
whoosh(322.4,.2,1.0,80,900); bell(322.55,.05)
bed(322.4,327.3,300,1400,.022,.4)
for k in range(8): step(323.05+k*.26,.13); tone(323.05+k*.22,523.25*2**(k/12),.03,.2,14)
thud(325.05,.2); bell(325.1,.08,(523.25,659.25,783.99,1046.5))
# sea, then under water
whoosh(327.35,.2,1.2,200,1800); bed(327.1,336.4,250,1600,.075,.22,.4)
x=T(1.0); whoosh(336.35,.26,1.1,120,1500); thud(336.3,.22,70); bed(336.3,340.2,40,240,.13,.35,.3)
for k in range(26): tone(336.5+k*.135+rng.random()*.05,350+rng.random()*500,.028,.12,28,slide=2600,pan=float(rng.random()-.5))
bell(336.8,.04)
# bridge
bed(340,347.4,250,900,.035,.25)
for k in range(5): thud(340.75+k*.36+.2,.22,130)
for k in range(12): step(340+k*.42,.1); step(341.2+k*.42,.05,-.3); step(341.4+k*.42,.05,-.5)
bell(345.2,.05,(523.25,659.25,783.99))
# stage
whoosh(347.55,.18,.5)
for i,t in enumerate((347.75,349.35,349.65,349.95)): thud(t-.1,.13 if i==0 else .08,180); whoosh(t+.85,.06,.4); tone(t+1.05,659.25*2**([0,4,7,12][i]/12),.05,.6,5)
# balloon + bricks
whoosh(351.65,.18,.5)
for k in range(5): whoosh(353.35+k*.4,.07,.3,700,3500); tone(353.3+k*.4,180+k*40,.05,.25,9,slide=250)
x=T(.3); put(norm(rng.standard_normal(len(x)))*np.exp(-x*38),355.35,.3); thud(355.35,.25,160)
for k in range(21): thud(353+k*.205+.14,.055,210)
bell(357.35,.06)
# temple
whoosh(357.75,.18,.5); bed(357.9,363.9,60,220,.05)
for i in range(7): thud(359+abs(i-3)*.28+(.14 if i>3 else 0)+.25,.14,85)
thud(361.03,.5,75); whoosh(361.1,.12,1.2,80,700); bell(361.95,.08,(523.25,659.25,783.99,1046.5))
out*=.9/max(.9,np.abs(out).max())
with wave.open('sfx.wav','wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out*32767).astype('<i2').tobytes())
print('sfx ok',round(n/SR,2),'peak',round(float(np.abs(out).max()),2))
