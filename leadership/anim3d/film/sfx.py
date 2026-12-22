# scene sounds for the whole film, from events.json (absolute narration seconds); the sample minute reuses ../story/sfx.py
import json, os, wave, numpy as np
from scipy.signal import resample_poly
H=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(H+'/events.json')); src=open(H+'/../story/sfx.py').read()
a,b=src.split('# office\n'); END=json.load(open(H+'/log_meta.json'))[-1][1]; a=a.replace('A,B=303.07,363.9',f'A,B=0.0,{END}'); exec(a)
exec(b.split('out*=')[0])                      # cues of the approved sample, at their own times
S0,S1=303.0,363.9; MU=1.0   # level of the closing music
def cheer(t,g=.09,d=2.2):
    x=T(d); e=np.minimum(1,x*5)*np.exp(-x*1.3); put(norm(bp(rng.standard_normal(len(x)),500,2600))*e,t,g)
    for _ in range(26): put(norm(bp(rng.standard_normal(int(.03*SR)),900,3500))*np.exp(-T(.03)*120),t+rng.random()*1.5,g*.5,float(rng.random()*1.2-.6))
def pop(t,g=1): tone(t,480,.06*g,.14,26,slide=2200); tone(t+.07,1318.5,.022*g,.5,8)
def crash(t):
    x=T(.8); put(norm(bp(rng.standard_normal(len(x)),120,3000))*np.exp(-x*7),t,.2)
    for k in range(5): thud(t+k*.09,.14,150-k*15)
def splash(t): x=T(1.2); put(norm(bp(rng.standard_normal(len(x)),300,3500))*np.exp(-x*4),t,.14)
def gallop(t,g=1):
    for k in (0,.12,.24): thud(t+k,.1*g,150)
def mapcue(t):
    whoosh(t,.16,1.0,80,900); bell(t+.15,.05); 
    for k in range(6): tone(t+.6+k*.12,523.25*2**([0,2,4,7,9,12][k]/12),.025,.22,13)
    thud(t+1.35,.15); bell(t+1.4,.06,(523.25,659.25,783.99,1046.5))
F=dict(step=lambda t,g:step(t,.06*g,float(rng.random()*.5-.25)),land=lambda t,g:thud(t,.14*g,130),pop=pop,thud=lambda t,g:thud(t,.2*g),whoosh=lambda t,g:whoosh(t,.08*g,.5),
  cut=lambda t,g:whoosh(t+.1,.12,.6),splash=lambda t,g:splash(t),map=lambda t,g:mapcue(t),cheer=lambda t,g:cheer(t),crash=lambda t,g:crash(t),gallop=gallop)
last={}; n_ev=0
for t,k,g in sorted(E['ev']):
    if S0<=t<S1 or t<last.get(k,-9)+(.07 if k in('step','pop') else .15): continue   # no doubled hits
    last[k]=t; F[k](t,g); n_ev+=1
def birds(t0,t1):
    t=t0+1
    while t<t1-1:
        f=2300+rng.random()*1200; p=float(rng.random()*1.4-.7)
        for k in range(rng.integers(2,5)): tone(t+k*.13,f,.012,.09,18,slide=float(rng.choice([-3500,3500])),pan=p)
        t+=2.5+rng.random()*4
BED=dict(room=(80,300,.028),wind=(250,1100,.028),birds=(300,1000,.012),city=(60,350,.045),shop=(60,260,.045),crowd=(300,1500,.03),sea=(250,1500,.05))
# temple functions: a soft chime as each gold icon lands
for k,t in enumerate((363.93,368.21,374.63,379.63,385.63,390.31,395.81)): whoosh(t+.1,.05,.45); tone(t+.3,523.25*2**([0,2,4,7,9,12,14][k]/12),.05,1.0,5)
bed(363.7,399.9,250,1000,.022,.2)
key=[k for k in E if k!='ev'][0]; n_b=0
for q in E[key]:
    t0,t1,k=q[0],q[1],q[2]
    if k not in BED or S0<=t0<S1-.5: continue
    lo,hi,g=BED[k]; bed(t0,t1+.3,lo,hi,g,.22,.5); n_b+=1
    if k=='birds': birds(t0,t1)
# the ending: the circle closes, then the hero opens the black screen, winks and shuts it
tone(1617.95,900,.045,.75,2,slide=-900); whoosh(1618.4,.09,.8); tone(1619.45,520,.05,.25,9,slide=-1300); thud(1619.72,.16,110)
for k in (0,.09): thud(1621.03+k,.12,240)
whoosh(1621.65,.16,.55,300,3200); tone(1621.5,170,.07,.5,4,slide=700); tone(1621.75,420,.06,.4,7,slide=900)
tone(1622.3,620,.03,.18,10,slide=500); tone(1622.9,760,.03,.18,10,slide=-500)
CE=END-4; WK=CE+1.15; SH=CE+2.3   # credits: pull back, one card per bar, return, wink, shut
whoosh(1623.8,.12,.9,200,1800)
for k in range(round((CE-1623.3-2.5)/1.5)): t=1624.2+k*1.5; [put(norm(bp(rng.standard_normal(int(.05*SR)),1500,4200))*np.exp(-T(.05)*70),t+j*.085,.014) for j in range(7)]   # soft chalk taps
whoosh(CE+.45,.12,.8,200,1800)
bell(WK+.07,.075,(1318.5,1975.5,2637)); tone(WK+.05,1500,.03,.15,18,slide=3000)
whoosh(SH+.15,.16,.45,300,2600); tone(SH,600,.05,.3,6,slide=-1300); thud(SH+.32,.32,90)
import sys; sys.path.insert(0,H); import music
T0,mu=music.track(END,round((CE-1623.3-2.5)/1.5),SR); i=int(T0*SR); mu=mu[:len(out)-i]; print('music peak',round(float(np.abs(mu).max()),2),'rms',round(float(np.sqrt((mu[int(8*SR):int(18*SR)]**2).mean())),3)); out[i:i+len(mu)]+=mu*MU
out*=.9/max(.9,np.abs(out).max())
with wave.open(H+'/sfx.wav','wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out*32767).astype('<i2').tobytes())
r=np.sqrt((out[:len(out)//SR*SR].reshape(-1,SR,2)**2).mean((1,2)))
print('sfx ok',n_ev,'events',n_b,'beds','peak',round(float(np.abs(out).max()),2),'rms/s median',round(float(np.median(r)),4),'max',round(float(r.max()),3),'at',int(r.argmax()),'silent s',int((r<1e-4).sum()))
