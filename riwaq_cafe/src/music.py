"""Score played on real instrument samples (FluidR3 GM through fluidsynth).  music.py STYLE OUT.wav [seconds]"""
import sys,mido,subprocess,random
from timeline import inv
# GM programs
PIANO,NYLON,STEEL,ABASS,STR,SLOW,HARP,FLUTE,CELLO,CHOIR,MARIMBA,PIZZ,GLOCK=0,24,25,32,48,49,46,73,42,52,12,45,9
class Score:
    def __init__(s,bpm): s.bpm=bpm; s.ev=[]; s.ch={}; s.rng=random.Random(4)
    def inst(s,name,prog,vol=90,pan=64,rev=60):
        c=[i for i in range(16) if i!=9][len(s.ch)]; s.ch[name]=c
        s.ev+=[(0,0,mido.Message('program_change',channel=c,program=prog)),(0,0,mido.Message('control_change',channel=c,control=7,value=vol)),(0,0,mido.Message('control_change',channel=c,control=10,value=pan)),(0,0,mido.Message('control_change',channel=c,control=91,value=rev))]
    def n(s,name,m,beat,dur,vel,hum=.012):
        c=9 if name=='drum' else s.ch[name]; b=max(0,beat+s.rng.uniform(-hum,hum)); v=max(1,min(127,int(vel+s.rng.uniform(-5,5))))
        s.ev+=[(b,1,mido.Message('note_on',channel=c,note=m,velocity=v)),(b+dur,0,mido.Message('note_off',channel=c,note=m,velocity=0))]
    def save(s,out,gain=.7):
        f=mido.MidiFile(ticks_per_beat=480); t=mido.MidiTrack(); f.tracks.append(t); t.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(s.bpm))); p=0
        for b,_,m in sorted(s.ev,key=lambda e:(e[0],e[1])): k=int(b*480); t.append(m.copy(time=max(0,k-p))); p=max(p,k)
        f.save(out[:-4]+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-g',str(gain),'-r','44100','-F',out,'/usr/share/sounds/sf2/FluidR3_GM.sf2',out[:-4]+'.mid'],check=True,stdout=subprocess.DEVNULL)
def cinematic(bars):   # A: warm piano and strings
    s=Score(84); s.inst('p',PIANO,100,60,75); s.inst('st',SLOW,72,74,90); s.inst('ce',CELLO,80,50,85); s.inst('g',GLOCK,46,84,90)
    C=[(57,60,64),(53,57,60),(48,55,64),(55,59,62)]; B=[45,41,48,43]; M=[(76,0,1.5),(74,1.5,.5),(72,2,2)],[(69,0,1),(72,1,1),(77,2,2)],[(76,0,2),(79,2,1),(76,3,1)],[(74,0,3),(71,3,1)]
    for b in range(bars):
        c,r,t=C[b%4],B[b%4],b*4; a=(c[0],c[1],c[2],c[1]+12 if c[1]+12<80 else c[1],c[2],c[1])
        for i in range(8): s.n('p',(c[0],c[2],c[1]+12,c[2],c[0]+12,c[2],c[1]+12,c[2])[i],t+i*.5,.9,52+8*(i==0))
        s.n('p',r,t,3.9,62)
        if b>=2: [s.n('st',m,t,4.1,60) for m in c+(c[0]+12,)]; s.n('ce',r,t,4,68)
        if b>=4: [s.n('p',m,t+x,d,74) for m,x,d in M[b%4]]; s.n('g',c[2]+24,t+2,1,50)
    return s
def oriental(bars):    # B: nylon plucks in an oud register, maqsum on hand drums, warm strings (D hijaz / nahawand)
    s=Score(92); s.inst('o',NYLON,112,58,55); s.inst('st',STR,62,72,80); s.inst('b',ABASS,92,64,30); s.inst('fl',FLUTE,70,78,85); s.inst('hp',HARP,64,44,80)
    C=[(62,65,69),(58,62,65),(55,58,62),(57,61,64)]; B=[38,34,43,45]
    L=[(74,0,.5),(76,.5,.5),(77,1,1),(76,2,.5),(74,2.5,.5),(73,3,.5),(74,3.5,.5)],[(77,0,.75),(76,.75,.25),(74,1,1),(70,2,.5),(72,2.5,.5),(74,3,1)],[(70,0,.5),(74,.5,.5),(79,1,1),(77,2,.5),(76,2.5,.5),(74,3,1)],[(73,0,.5),(76,.5,.5),(79,1,.5),(77,1.5,.5),(76,2,.5),(74,2.5,.5),(73,3,1)]
    for b in range(bars):
        c,r,t=C[b%4],B[b%4],b*4
        for m,x,d in L[b%4]:
            s.n('o',m-12,t+x,d,92); 
            if d>=1: [s.n('o',m-12,t+x+k*.125,.12,60) for k in range(3,int(d*8)-1,1)]
            if b>=6 and d>=.5: s.n('fl',m,t+x,d*.95,58)
        s.n('hp',c[0]-12,t,3,60); [s.n('hp',m,t+.5*i+.5,2,46) for i,m in enumerate(c)]
        if b>=2:
            [s.n('st',m,t,4,56) for m in c]
            for x in(0,1.5,2.5): s.n('b',r,t+x,.9,80)
            for x,k,v in((0,64,96),(.5,62,70),(1.5,62,74),(2,64,88),(3,62,72),(3.5,62,44),(2.75,62,34)): s.n('drum',k,t+x,.2,v)
            for x in range(8): s.n('drum',54,t+x*.5,.1,28+14*(x%2))
    return s
def modern(bars):      # C: light, optimistic: marimba, acoustic guitar, claps
    s=Score(104); s.inst('m',MARIMBA,96,50,55); s.inst('g',STEEL,84,78,45); s.inst('b',ABASS,100,64,25); s.inst('st',STR,58,70,75); s.inst('pz',PIZZ,78,84,60); s.inst('p',PIANO,84,56,60)
    C=[(60,64,67),(55,59,62),(57,60,64),(53,57,60)]; B=[36,43,45,41]
    for b in range(bars):
        c,r,t=C[b%4],B[b%4],b*4
        for i,x in enumerate((0,.5,1,1.5,2,2.5,3,3.5)): s.n('m',(c[0],c[2],c[1],c[2],c[0]+12,c[2],c[1],c[2])[i]+12,t+x,.4,70 if i%2==0 else 56)
        for x,u in((0,0),(1,1),(1.5,0),(2.5,0),(3,1),(3.5,0)): [s.n('g',m,t+x+.012*(j if not u else 2-j),.6,54) for j,m in enumerate(c)]
        if b>=2:
            for x in(0,1.5,2,3.5): s.n('b',r+(12 if x==3.5 else 0),t+x,.6,86)
            for x in(0,2,2.5): s.n('drum',36,t+x,.2,78)
            for x in(1,3): s.n('drum',39,t+x,.2,56); s.n('drum',37,t+x,.2,50)
            for x in range(8): s.n('drum',70,t+x*.5,.1,40+16*(x%2))
        if b>=4: [s.n('st',m+12,t,4,52) for m in c]; [s.n('pz',c[k]+24,t+x,.3,66) for k,x in((2,.5),(1,1.5),(0,2.5),(1,3))]; s.n('p',c[2]+12,t,2,66); s.n('p',c[1]+12,t+2,2,60)
    return s
def film(_=0):         # the chosen style over the whole film: 96 bpm, one bar = 2.5 s, 240 s
    s=Score(96); s.inst('m',MARIMBA,96,50,55); s.inst('g',STEEL,84,78,45); s.inst('b',ABASS,100,64,25); s.inst('st',STR,60,70,75); s.inst('pz',PIZZ,78,84,60); s.inst('p',PIANO,88,56,60); s.inst('gl',GLOCK,58,84,80); s.inst('sl',SLOW,64,60,85)
    C=[(60,64,67),(55,59,62),(57,60,64),(53,57,60)]; B=[36,43,45,41]
    MEL=[(76,0,1),(79,1,.5),(76,1.5,1),(74,3,1)],[(74,0,1),(71,1,.5),(74,1.5,1.5),(79,3,1)],[(76,0,1),(72,1,.5),(76,1.5,1),(74,3,.5),(72,3.5,.5)],[(72,0,1.5),(69,1.5,.5),(72,2,1),(74,3,1)]
    def lev(t): # marimba, guitar, bass, drums, strings, melody
        for e,l in((5,(.55,0,0,0,.6,0)),(10,(.8,0,0,0,.8,.4)),(27.5,(1,.8,.8,.5,0,0)),(35,(.8,.6,.8,.35,.7,0)),(50,(1,.9,1,.7,0,.5)),(62.5,(.6,.6,.6,0,.9,.4)),(72.5,(.9,.9,.9,.6,.4,0)),(97.5,(1,1,1,.9,.4,0)),(115,(1,1,1,.95,.8,.7)),(120,(.9,1,1,1,.5,.6)),(135,(1,1,1,1,.8,.8)),(152.5,(.9,.9,.9,.7,.7,.4)),(160,(.7,.6,.6,.3,1,.5)),(170,(1,1.1,1.1,1.1,1,1)),(180,(.9,.7,.8,.4,1.1,.9))):
            if t<e: return l
    for b in range(91):
        c,r,t=C[b%4],B[b%4],b*4; z=b*2.5; u=z if z<35 else (max(35,inv(z)[0]) if z<87 else 70 if z<97 else inv(z)[0]+15); M,G,Bs,D,S_,L=lev(u+.01)
        if M: [s.n('m',(c[0],c[2],c[1],c[2],c[0]+12,c[2],c[1],c[2])[i]+12,t+i*.5,.4,(70 if i%2==0 else 56)*M) for i in range(8)]
        if G:
            for x,u in((0,0),(1,1),(1.5,0),(2.5,0),(3,1),(3.5,0)): [s.n('g',m,t+x+.012*(j if not u else 2-j),.6,54*G) for j,m in enumerate(c)]
        if Bs: [s.n('b',r+(12 if x==3.5 else 0),t+x,.6,86*Bs) for x in(0,1.5,2,3.5)]
        if D:
            for x in(0,2,2.5): s.n('drum',36,t+x,.2,78*D)
            for x in(1,3): s.n('drum',39,t+x,.2,56*D); s.n('drum',37,t+x,.2,50*D)
            for x in range(8): s.n('drum',70,t+x*.5,.1,(40+16*(x%2))*D)
            if u+2.5 in(72.5,97.5,115,135,160): [s.n('drum',(48,47,45,43)[k],t+3+k*.25,.2,66+8*k) for k in range(4)]
            if u in(97.5,115,120,160): s.n('drum',49,t,1,72)
        if S_: [s.n('st',m+12,t,4,52*S_) for m in c]; s.n('sl',r+12,t,4,56*S_)
        if L: [s.n('p',m,t+x,d,70*L) for m,x,d in MEL[b%4]]; [s.n('pz',c[k]+24,t+x,.3,58*L) for k,x in((2,.5),(1,2.5))]
    # logo sting: every page, letter and slogan word plays its own note (seconds from 229.5)
    q=lambda sec:(229.5+sec)/.625
    [s.n('sl',m,q(.1),5.2,60,0) for m in(48,55,60,64)]
    for i,m in enumerate((67,72,76,79)): s.n('m',m,q(.52+.375*i),1,92,0); s.n('gl',m+12,q(.52+.375*i),1,70,0); s.n('p',m-12,q(.52+.375*i),1.5,62,0)
    for i,m in enumerate((72,74,76,79,81,83,84,88,91)): s.n('m',m,q(2.28+.09*i),.4,78+2*i,0); s.n('pz',m,q(2.28+.09*i),.3,66,0)
    for t0,c,lo,top in((3.5,(60,65,69,72),41,84),(4.25,(59,62,67,74),43,86),(5.0,(60,64,67,72,76),36,88)):
        e=t0==5; d=6 if e else 1.1
        [(s.n('p',m,q(t0),d,88,0),s.n('g',m,q(t0)+.02*i,d,84,0),s.n('st',m+12,q(t0),d,70,0)) for i,m in enumerate(c)]
        s.n('b',lo,q(t0),min(d,3),104,0); s.n('gl',top,q(t0),2,88,0); s.n('m',top,q(t0),1,96,0); s.n('drum',36,q(t0),.2,100,0); s.n('drum',39,q(t0),.2,84,0)
        if e: s.n('drum',49,q(t0),3,80,0); [s.n('gl',m,q(5.6+.13*i),2,64,0) for i,m in enumerate((84,88,91,96))]
    return s
STY={'A':cinematic,'B':oriental,'C':modern,'film':film}
if __name__=='__main__': STY[sys.argv[1]](int(sys.argv[3]) if len(sys.argv)>3 else 10).save(sys.argv[2])
