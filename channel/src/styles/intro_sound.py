"""intro_sound.py <out.wav> [first|short|long] : the openings' own sounds, timed to CUE and CUE2 in styles.js. Soft marimba, a fall, a clack, a click, one closing chord."""
import sys, numpy as np, wave
KIND=sys.argv[2] if len(sys.argv)>2 else "first"; DUR=8.4 if KIND=="long" else 4; SR=48000; N=int(DUR*SR); L=np.zeros((N+SR,2)); rng=np.random.default_rng(3)
def add(s,t,g=1,p=0): i=int(t*SR); s=s[:len(L)-i]; L[i:i+len(s),0]+=s*g*np.cos((p+1)*np.pi/4); L[i:i+len(s),1]+=s*g*np.sin((p+1)*np.pi/4)
T=lambda d: np.arange(int(d*SR))/SR
def mar(f,d=.9): t=T(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*22)+.1*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*60))*np.minimum(1,t/.002)
def bell(f,d=1.6): t=T(d); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,1,3),(2,.4,4.5),(3.01,.15,8)))*np.minimum(1,t/.004)
def clack(g): t=T(.12); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in((1450,1,55),(2650,.6,80),(4300,.3,120),(420,.7,45)))*g+rng.normal(0,1,len(t))*np.exp(-t*300)*.35*g
hz=lambda m:440*2**((m-69)/12)
def fall(at,g=.10,d=.55,lo=500,hi=2600,p=-.35):
    t=T(d); n=rng.normal(0,1,len(t)); fc=np.geomspace(hi,lo,len(t)); y=v=0; w=np.zeros(len(t))
    for i in range(len(t)): f=2*np.sin(np.pi*fc[i]/SR); y+=f*v; h=n[i]-y-.5*v; v+=f*h; w[i]=v
    add(w*(t/d)**2.2*np.minimum(1,(d-t)/.02),at,g,p)
def slide(at,f0,f1,d=.13,g=.16,p=-.3): t=T(d); add(np.sin(2*np.pi*(f0*t+(f1-f0)/(2*d)*t*t))*np.sin(np.pi*t/d)**2,at,g,p)
def thud(at,g=.45): t=T(.3); add(np.sin(2*np.pi*(70*t+30*(1-np.exp(-t*18))/18*2))*np.exp(-t*14),at,g)
def slogan(a,b):
    for m,g in((36,.5),(43,.34),(48,.3),(55,.2)): add(bell(hz(m),1.3),a,g*.62)
    for i,m in enumerate((72,76,79,84)): add(bell(hz(m)),b+i*.045,.17,-.3+i*.2)
if KIND=="first":
    for i,m in enumerate((60,64,67,69,72,76)): add(mar(hz(m)),.33+i*.13,.42,.5-i*.2) # letters
    for i in range(9): add(mar(hz((84,88,91,88,91,96,91,96,100)[i]),.35),.98+i*.05+.3,.13,.6-i*.15) # dots
    fall(1.46); thud(2.0); add(clack(.34),2.0,1,-.35); add(clack(.13),2.0+np.pi/13,1,-.3); slide(2.5,620,1556); add(clack(.16),2.63,1,-.3); slogan(2.86,3.06)
else:
    fall(.12,.09,.5,p=0); thud(.62,.35); add(clack(.32),.62); add(clack(.12),.62+np.pi/12) # the glasses land
    add(mar(hz(67)),.78,.32,.3); add(mar(hz(72)),.86,.32,-.3); slide(.98,380,900,.24,.26,.1); add(mar(hz(79),.6),1.17,.2) # the eyes, the smile
    add(clack(.05),1.36); add(clack(.05),1.44); fall(1.58,.12,.57,2400,500); thud(2.15); add(clack(.26),2.15,1,-.4) # a blink, the flight, in place
    for i,m in enumerate((60,64,67,69,72,76)): add(mar(hz(m)),2.2+i*.075,.36,-.5+i*.2)
    for i in range(9): add(mar(hz((84,88,91,88,91,96,91,96,100)[i]),.35),2.9+i*.04,.12,-.6+i*.15)
    slogan(3.2,3.42)
if KIND=="long":
    for i,m in enumerate((67,72,76)): add(mar(hz(m),.5),4.38+i*.09,.26,.5-i*.5) # the buttons
    for i,(c,m) in enumerate(zip((5.15,5.95),(72,76))): add(clack(.3),c,1,.5-i*.5); add(mar(hz(m),.7),c+.02,.3,.5-i*.5); add(mar(hz(m+12),.5),c+.07,.14,.5-i*.5)
    add(clack(.3),6.75,1,-.5)
    for k in range(6): add(bell(hz(91 if k%2 else 88),.9),6.77+k*.13,.24*np.exp(-k*.22),-.5) # the bell
    for i,m in enumerate((48,55,64,72,79)): add(bell(hz(m),1.5),7.5+i*.04,.24 if i<2 else .15,-.4+i*.2) # and done
wet=np.zeros_like(L); 
for d,g in((.031,.3),(.047,.24),(.071,.19),(.103,.14),(.149,.1),(.211,.06)): k=int(d*SR); wet[k:]+=L[:-k,::-1]*g
o=(L+.55*wet)[:N]; o*=np.minimum(1,(DUR-np.arange(N)/SR)/.35)[:,None]; o=np.tanh(o*1.1); o*=.72/abs(o).max()
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*32767).astype('<i2').tobytes())
