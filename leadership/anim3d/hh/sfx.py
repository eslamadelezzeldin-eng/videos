# scene sounds + opening / closing music for "Heat and Heart", from events.json (film seconds)
import json,os,wave,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(H+'/events.json')); END=E['end']; src=open(H+'/../story/sfx.py').read().split('# office\n')[0].replace('A,B=303.07,363.9',f'A,B=0.0,{END}'); exec(src)
def pop(t,g=1): tone(t,480,.05*g,.14,26,slide=2200); tone(t+.07,1318.5,.02*g,.5,8)
def gem(t,g=0): whoosh(t-.2,.07,.7); [tone(t+j*.07,f*2**([0,2,4,7,9][int(g)]/12),.035,1.0,5) for j,f in enumerate((783.99,1174.7,1568))]; thud(t,.08,160)
def lift(t): bed(t,t+1.5,90,420,.05,.6,.25); tone(t,130,.03,1.4,.5,slide=40)
def grand(t): whoosh(t-.1,.16,1.2,150,2400); thud(t,.28,70); bell(t+.05,.05,(523.25,659.25,783.99,1046.5,1318.5))
def chapter(t): whoosh(t+.12,.13,.8,200,2200); [tone(t+.35+j*.1,f,.032,1.5,3) for j,f in enumerate((392,523.25,659.25,783.99))]
def rev(t,g):
    x=T(1.5); f=70+130*np.sin(np.pi*np.minimum(1,x/1.1))**1.5; ph=pi2*np.cumsum(f)/SR; y=sum(np.sin(h*ph+h)/h for h in range(1,7)); put(y*np.minimum(1,x*9)*np.clip((1.5-x)/.6,0,1),t,.035*g)
def skid(t,g): x=T(.7); put((norm(bp(rng.standard_normal(len(x)),900,2300))*.7+np.sin(pi2*(1150*x-260*x*x))*.4)*np.minimum(1,x*20)*np.clip((.7-x)/.4,0,1),t,.05*g)
def gust(t,g): bed(t,t+2.4,150,900,.06*g,.3,1.0)
def thunder(t,g): bed(t,t+2.6,40,170,.22*g,.05,2.2); thud(t,.3*g,60)
def gull(t,g): [tone(t+j*.33,1750-j*90,.012*g,.24,3,slide=950) for j in range(3)]
def horn(t,g): [tone(t,f,.05*g,1.9,.6) for f in (98,147,196)]
def creak(t,g): tone(t,190,.012*g,.6,2,slide=120)
def bow(t,f,d,g,vib=5.4):
    x=T(d); ph=pi2*np.cumsum(f*(1+.006*np.sin(pi2*vib*x)*np.minimum(1,x/.25)))/SR; y=sum(np.sin(h*ph)/h**1.25 for h in range(1,9)); put(y*np.minimum(1,x/.09)*np.clip((d-x)/.16,0,1),t,g)
def solo(t,g): [bow(t+a,440*2**(n/12),d,.022*g) for a,n,d in ((0,-5,.8),(.7,0,.8),(1.4,4,.7),(2.0,2,.45),(2.4,0,.5),(2.8,4,1.5))]
def swell(t,g): [bow(t+j*.09,440*2**(n/12),2.6,.012*g) for j,n in enumerate((-21,-14,-9,-5,0,4,7))]
def dull(t,g): [bow(t+k*.42,440*2**(n/12),.3,.011*g,.1) for k in range(4) for n in (-21,-9,-5,0)]
def off(t,g): thud(t,.22*g,75); tone(t,220,.03*g,.9,3,slide=-150)
def tick(t,g): tone(t,1250,.012*g,.12,30)
def cheer(t,g): bed(t,t+3.2,500,2600,.05*g,.4,1.1)
F=dict(ding=lambda t,g:(tone(t,1568,.026*g,1.1,4),tone(t+.02,2349,.012*g,.9,5)),ignite=lambda t,g:(whoosh(t,.055*g,.6),thud(t+.12,.07*g,90)),solo=solo,swell=swell,dull=dull,off=off,tick=tick,cheer=cheer,rev=rev,skid=skid,gust=gust,thunder=thunder,gull=gull,horn=horn,creak=creak,step=lambda t,g:step(t,.05*g,float(rng.random()*.5-.25)),land=lambda t,g:thud(t,.1*g,130),pop=pop,thud=lambda t,g:thud(t,.16*g),whoosh=lambda t,g:whoosh(t,.07*g,.5),cut=lambda t,g:whoosh(t+.1,.08,.55),gem=gem,gavel=lambda t,g:(thud(t,.34,190),thud(t+.01,.2,420)),lift=lambda t,g:lift(t),bell=lambda t,g:bell(t,.035),grand=lambda t,g:grand(t),chapter=lambda t,g:chapter(t),row=lambda t,g:(whoosh(t-.2,.06,.6),bell(t+.15,.02,(523.25*2**(g*2/12),1046.5*2**(g*2/12)))))
last={}; cnt=0
for t,k,g in sorted(E['ev'],key=lambda q:q[0]):
    if t<last.get(k,-9)+(.07 if k in('step','pop') else .15) or t>END-.5: continue
    last[k]=t; F[k](max(.05,t),g); cnt+=1
BED=dict(wind=(220,900,.016),room=(80,300,.014),shop=(60,260,.022),city=(60,350,.024),space=(50,190,.03),sea=(120,700,.026),yard=(90,420,.022),storm=(70,1100,.06),crowd=(250,1300,.02),engine=(55,190,.05),sandy=(90,900,.05),fan=(70,420,.035),hush=(90,380,.012),kitchen=(1500,4200,.006))
for a,b,k in E['bed']: lo,hi,g=BED[k]; bed(a,b+.3,lo,hi,g,.2,.5)
# music: soft bowed chords and a harp, original
hz=lambda m:440*2**((m-69)/12)
def pad(m,t,d,g,cut=1500,pan=0):
    x=T(d); y=0; f0=hz(m)
    for v in range(4):
        ph=pi2*f0*2**((v-1.5)*5/1200)*x+.02*np.sin(pi2*(4.6+.2*v)*x+v)+v*1.7
        for h in range(1,min(12,int(6000/f0))+1): y=y+np.sin(h*ph+h*v)/h/(1+(h*f0/cut)**2)
    put(y/4*np.minimum(1,x/(d*.3))*np.clip((d-x)/(d*.4),0,1),t,g,pan)
def harp(m,t,g,pan=0): x=T(1.8); f=hz(m); put(np.minimum(1,x*600)*sum(np.sin(pi2*f*k*x)*np.exp(-x*(2.4+1.7*k))/k**1.4 for k in range(1,6)),t,g,pan)
def chord(t,d,ms,g,cut=1500): [pad(m,t,d,g,cut,((j%3)-1)*.4) for j,m in enumerate(ms)]
chord(.1,5.2,(36,48,55,64,71,74),.026); [harp(m,.6+j*.24,.045,(-.5+j*.14)) for j,m in enumerate((60,64,67,71,74,79,83,86))]
O=E['one']; Q=E['thanks']
for j,(c,ar) in enumerate((((41,53,57,60,64),(65,69,72,77)),((43,55,59,62,67),(67,71,74,79)))): t=O-4+j*2; chord(t,3.0,c,.012); [harp(m,t+i*.4,.018,-.3+i*.2) for i,m in enumerate(ar)]
chord(O,Q-O+2,(36,48,55,60,64,67),.017,1900); [harp(m,O+i*.22,.03,-.4+i*.16) for i,m in enumerate((60,64,67,72,76,79))]
t=Q+1.6; D=END-t; chord(t-.8,D+.6,(36,48,55,60,64,67,72),.034,2400); [harp(m,t-.4+i*.26,.055,-.5+i*.12) for i,m in enumerate((60,64,67,72,76,79,84,88))]
out*=np.clip((END-np.arange(len(out))/SR)/1.2,0,1)[:,None]; pk=np.abs(out).max(); out*=.9/max(.9,pk)
with wave.open(H+'/sfx.wav','wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out*32767).astype('<i2').tobytes())
print('sfx',cnt,'events, peak',round(float(pk),2),'secs',round(len(out)/SR,2))
