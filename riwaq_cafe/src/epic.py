"""Grand orchestral score of the film: choir, horns, driving strings, war drums.  epic.py OUT.wav
96 bpm, one bar = 2.5 s of film. Every section of the orchestra is rendered dry and placed in one synthetic concert hall."""
import sys,os,subprocess,tempfile,wave,numpy as np
from concurrent.futures import ThreadPoolExecutor
from music import Score
SF='/usr/share/sounds/sf2/MuseScore_General_Full.sf2'; SR=44100; PRE,CUT,GAP=10.,60.,22.5; END=277.; N=int(END*SR); BAR=2.5 # a 10 s teaser first, and 22.5 s of cost and risk screens after second 60 of the first cut
# name: (GM program, pan, dry gain, hall send)
INS=dict(vln=(48,40,1.35,.5),vla=(48,56,2.1,.5),vlc=(48,84,2.4,.45),cb=(43,92,1.9,.35),slow=(49,60,.9,.7),trem=(44,50,.7,.7),horn=(60,46,1.05,.8),tpt=(56,74,.75,.7),tbn=(57,80,.75,.6),tuba=(58,86,.9,.5),brs=(61,70,.65,.7),choir=(52,64,.95,1.),bell=(14,30,1.1,.9),harp=(46,36,2.,.7),pno=(0,58,1.,.6),glk=(9,34,.6,.9),timp=(47,64,1.9,.7),taiko=(116,64,1.7,.6),solo=(42,72,1.1,.8))
S={}
def n(i,m,beat,dur,vel,hum=.01):
    if vel<8: return
    if i not in S: S[i]=Score(96); S[i].inst(i,INS[i][0],110,INS[i][1],0); S[i].rng.seed(len(S))
    S[i].n(i,m,beat,dur,min(vel,122),hum)
boom=[]; crash=[]; swell=[]; snare=[]
AM,F_,C_,G_=(57,60,64),(53,57,60),(55,60,64),(55,59,62)
A=[(AM,45),(F_,41),(C_,48),(G_,43),(AM,45),(F_,41),(G_,43),(AM,45)]            # the struggle, A minor
Z=[(C_,48),(G_,43),(AM,45),(F_,41),(C_,48),(G_,43),(F_,41),(G_,43)]            # the triumph, C major
TA=[(69,0,1.5),(72,1.5,.5),(76,2,2)],[(77,0,1.5),(76,1.5,.5),(72,2,2)],[(76,0,1.5),(79,1.5,.5),(76,2,1),(74,3,1)],[(74,0,3),(71,3,1)],[(69,0,1.5),(72,1.5,.5),(76,2,2)],[(81,0,1.5),(79,1.5,.5),(77,2,1),(76,3,1)],[(79,0,1.5),(81,1.5,.5),(83,2,2)],[(81,0,4)]
TZ=[(76,0,1.5),(79,1.5,.5),(84,2,2)],[(83,0,1.5),(81,1.5,.5),(79,2,2)],[(81,0,1.5),(84,1.5,.5),(83,2,1),(81,3,1)],[(81,0,1.5),(79,1.5,.5),(77,2,2)],[(76,0,1.5),(79,1.5,.5),(84,2,2)],[(83,0,1.5),(84,1.5,.5),(86,2,2)],[(84,0,2),(81,2,2)],[(83,0,4)]
# until(s): ostinato, bass, pad, choir, brass chords, melody, trumpets, drums, key
LEV=[(5,(0,.3,.45,0,0,0,0,0,A)),(10,(0,.5,.6,.5,0,.5,0,.15,A)),(20,(.5,.5,.4,.2,0,0,0,.25,A)),(27.5,(.6,.6,.5,.3,0,.45,0,.35,A)),(35,(.6,.7,.5,.4,.25,0,0,.45,A)),(47.5,(.7,.8,.5,.4,.3,.6,0,.55,A)),(60,(.85,.9,.6,.6,.5,.7,0,.7,A)),(77.5,(.55,.6,.7,.5,.2,.6,0,.35,A)),(97.5,(.8,.8,.5,.4,.3,.55,0,.6,A)),(110,(.9,1,.6,.5,.6,.7,0,.85,A)),(130,(.95,1,.6,.6,.65,.8,.3,.9,A)),(145,(1,1,.8,.85,.8,.95,.6,1,A)),(150,(.9,1,1,1,1,1,.9,1,Z)),(157.5,(.7,.7,.6,.4,.3,.6,0,.5,A)),(172.5,(.95,1,.7,.7,.7,.9,.4,.9,A)),(185,(1,1,.8,.8,.8,.9,.5,1,A)),(197.5,(.85,.9,.8,.6,.5,.7,.2,.7,A)),(207.5,(.7,.7,.9,.7,.4,.7,.2,.6,A)),(217.5,(1.05,1.1,1,1.1,1.1,1.1,1.1,1.15,Z)),(230,(.9,1.1,1.1,1.2,1.05,1.1,1.1,1,Z))]
def lev(t): # level of the score at a second of the final film
    t-=PRE
    if t<0: return None
    if t<CUT: return next(l for e,l in LEV if t<e)
    if t<CUT+12.5: return (.9,.95,.6,.55,.55,.75,0,.8,A)
    if t<CUT+GAP: return (.6,.9,.8,.75,.5,.6,0,.55,A)
    return next(l for e,l in LEV if t-GAP<e)
st=0; prev=None
NB=105
for b in range(4,NB):
    z=b*BAR; L=lev(z+.01); O,B,P,H,R,M,T,D,K=L; t=b*4; new=L is not prev
    if prev is None or K is not prev[8]: st=b
    if prev is not None and new and D-prev[7]>.12: boom.append((z,1.2)); crash.append((z,min(1,D)))
    k=(b-st)%8; c,r=K[k]; prev=L; last=b==NB-1
    nx=lev(min(z+BAR,(NB-1)*BAR+.1))
    if nx[7]-D>.12 and b<NB-1: swell.append((z+BAR,.9*nx[7])); [n('timp',r if r<48 else r-12,t+2+.125*i,.12,46+4.5*i,0) for i in range(16)]
    if last: t_end=1.1
    if O and not last: # driving strings: low eighths with accents, sixteenths on top
        for i in range(8): a=i in(0,3,6); n('vlc',r+(12 if i in(3,6) else 0),t+i*.5,.3,(92 if a else 66)*O)
        q=(c[0],c[2],c[1],c[2]); hi=O>=.9
        for i in range(16): a=i%4==0 or i in(6,14); n('vla',q[i%4]+(0 if not hi else 12*(i%8>3)),t+i*.25,.2,(80 if a else 54)*O)
        if hi: [n('vln',c[(0,1,2,1)[i%4]]+12+12*(i%8==6),t+i*.5,.35,72*O) for i in range(8)]
    d=1.1 if last else 4.05
    if B: n('cb',r-12,t,d,92*B); n('slow',r,t,d,70*B)
    if B>=.9: n('tuba',r-12 if r>43 else r,t,min(d,3.6),80*B)
    if P: [n('slow',m,t,d,76*P) for m in c+(c[0]+12,)]; [n('trem',m+12,t,d,50*P) for m in c[1:]] if P<.7 and O else None
    if H: [n('choir',m,t,d,92*H) for m in (c[0],c[1],c[2],c[0]+12)+((c[1]+12,c[2]+12) if H>=.8 else ())]
    if R:
        for x,l in(((0,2.8),(3,.8)) if R<.75 else((0,1.4),(1.5,.45),(2,1.4),(3.5,.45))):
            if x<d: [n('tbn',m,t+x,min(l,d),84*R) for m in(r+12 if r<48 else r,c[0],c[1])]; [n('horn',m,t+x,min(l,d),74*R) for m in c]
    if M and not last:
        for m,x,l in (TA if K is A else TZ)[k]:
            if M<.55: n('solo',m-12,t+x,l*1.02,92*M+18)
            else:
                n('horn',m-12,t+x,l*.98,104*M); n('horn',m-12,t+x+.01,l*.98,92*M)
                if O>=.8: n('vln',m,t+x,l,92*M); n('slow',m,t+x,l*1.03,84*M)
                if M>=1: n('vln',m+12,t+x,l,80*M); n('choir',m,t+x,l*1.02,82*M)
            if T: n('tpt',m,t+x,l*.96,92*T)
    if D and not last:
        for x,v in((0,1),(1.5,.72),(2,.6),(2.75,.5),(3,.85),(3.5,.7)) if D>=.5 else((0,.9),(3,.55)): n('taiko',45 if x else 40,t+x,.6,112*v*D+6); 
        if D>=.5: boom.append((z,.55*D)); n('timp',r if r<48 else r-12,t,1,98*D); n('timp',(r if r<48 else r-12),t+3.5,.4,70*D)
        if D>=.85: snare+=[(z+(i*.25)*.625,(.5 if i in(0,6,12) else .16)*D*(1+.5*(i/16)*(k%4==3))) for i in range(16)]; [n('taiko',52,t+3+.25*i,.25,64+10*i) for i in range(4)] if k%4==3 else None
        if D>=1 and k%4==0: crash.append((z,.8))
    if K is Z and not last: n('bell',c[0]+12,t,4,92); [n('harp',m+24,t+.25*i,1.5,66) for i,m in enumerate(c+tuple(x+12 for x in c))]
# teaser: a breath, the sign strikes on, four shots, time runs backwards, the title
w=lambda s:s/.625
def hit(s,c,lo,d,g):
    for m in c: [n(i,m+o,w(s),d,v*g,0) for i,o,v in(('horn',-12,116),('tbn',-12,106 if m<74 else 0),('choir',0,118),('slow',0,110),('vln',12,104),('tpt',0,100 if m>66 else 0))]
    [n(i,lo+o,w(s),d,118*g,0) for i,o in(('cb',0),('vlc',12),('tuba',0),('slow',0))]; n('timp',lo if lo>36 else lo+12,w(s),1,118*g,0); n('taiko',40,w(s),1,120*g,0); boom.append((s,1.3*g))
KIND=os.environ.get('INTRO','a')
if KIND=='a':
    [n('trem',m,0,1.95,30+8*i,0) for i,m in enumerate((57,64,69,76))]; [n('timp',45,w(.55)+.09*i,.1,30+7*i,0) for i in range(12)]; swell.append((1.25,1.5))
    hit(1.25,(57,60,64,69,76),33,1.95,1.); crash.append((1.25,1.3)); [n('vla',(57,64,69,64)[i%4]+12*(i%8>3),2+.25*i,.2,70+3*i,0) for i in range(8)]
    for j,(c,lo) in enumerate((((57,60,64,69),45),((53,57,60,72),41),((55,60,64,76),48),((55,59,62,79),43))): # one stab per shot
        s=2.5+.625*j; hit(s,c,lo-12 if lo>44 else lo,.5,.95); crash.append((s,.35)); [n(i,c[k%4]+o,4+j+.25*k,.2,88,0) for k in range(4) for i,o in(('vla',0),('vln',12))]; n('taiko',45,4+j+.5,.4,90,0); n('taiko',52,4+j+.75,.3,80,0)
    for k in range(20): n('vln',93-k,8+.25*k,.22,104-2*k,0); n('vla',81-k,8+.25*k,.22,98-2*k,0); n('harp',96-k-(k%2)*5,8+.25*k,.6,84-2*k,0) # the rewind slides down twenty steps
    [n('trem',m,8,4.9,74,0) for m in(57,60,63,66)]; [n('timp',45,8+.625*k,.4,92,0) for k in range(8)]; [n('taiko',45,8+.625*k,.4,84,0) for k in range(8)]; swell+=[(5.0,.7),(8.12,1.7)]
if KIND=='b': # a quiet piano over long strings, then the dive
    for m,x in((57,0),(64,.5),(69,1),(72,1.5),(76,2),(72,3),(53,4),(60,4.5),(65,5),(69,5.5),(77,6),(76,7)): n('pno',m,x,3.2,74 if m>70 else 60,0); n('pno',m+12,x+.02,3,40,0) if m>70 else None
    for c,x in(((45,57,64,72),0),((41,53,60,69),4)): [n('slow',m,x,4.1,58+4*x,0) for m in c]; [n('choir',m,x,4.1,34+7*x,0) for m in c[1:]]
    n('glk',88,2,3,46,0); n('glk',89,6,3,50,0); n('timp',45,0,2,46,0); n('timp',41,4,2,56,0); boom+=[(0.,.5),(2.5,.6),(5.,1.),(6.25,1.6)]; swell+=[(5.,.6),(6.25,1.5),(8.12,1.5)]; crash.append((6.25,1.1))
    for m in(48,55,60,64,67): n('slow',m,8,2,96,0); n('horn',m,8,2,92,0) if m<62 else None
    [n('vla',(60,64,67,72)[i%4]+(12 if i>3 else 0),8+.25*i,.22,74+5*i,0) for i in range(8)]; [n('timp',43,9+.125*i,.12,56+7*i,0) for i in range(8)]
    for m in(41,53,60,65,69,72,77): n('slow',m,10,1.5,104,0); n('horn',m-12 if m>64 else m,10,1.5,100,0); n('choir',m,10,1.5,96,0) if m>50 else None
    for m in(43,55,59,62,67,71,79): n('slow',m,11.5,1.45,112,0); n('horn',m-12 if m>64 else m,11.5,1.45,106,0); n('choir',m,11.5,1.45,102,0) if m>50 else None
    [n('harp',m,10+.1*i,2,92,0) for i,m in enumerate((53,57,60,65,69,72,77,81,84,89))]; [n('vln',77+(0,2,4,5,7,9,11,12)[i],11.5+.18*i,.2,88+3*i,0) for i in range(8)]; n('taiko',40,10,1,118,0); n('taiko',40,11.5,1,108,0)
if KIND=='c': # the drawing ticks, then one step up for every stage
    [n('harp',m,.25*i,.8,52+2*i,0) for i,m in enumerate((69,72,76,81,76,72,69,64)*2)]; [n('glk',m,x,1.5,50,0) for m,x in((81,0),(84,1),(88,2),(93,3))]; [n('trem',m,0,3.95,46,0) for m in(57,64,69)]; [n('vlc',45,.5*i,.3,48+7*i,0) for i in range(8)]; [n('timp',45,3+.125*i,.12,46+8*i,0) for i in range(8)]; swell+=[(2.5,1.3),(8.12,1.7)]
    for j,(c,lo) in enumerate((((57,60,64),45),((57,60,65),41),((55,60,64),48),((55,59,62),43),((57,60,64,69),45),((57,60,65,69),41),((55,60,64,72),48),((59,62,67,74),43),((59,62,65,67,77),43))):
        x=4+j; g=.55+.055*j; boom.append((x*.625,.5+.09*j)); crash.append((x*.625,.12+.05*j))
        for m in c: n('horn',m,x,.7,104*g,0); n('tbn',m-12 if m>59 else m,x,.5,96*g,0); n('slow',m,x,.98,100*g,0); n('vln',m+12,x,.9,92*g,0); n('choir',m,x,.98,(70+6*j)*g*1.2,0)
        [n(i,lo+o_,x,.9,112*g,0) for i,o_ in(('cb',-12),('vlc',0),('tuba',-12 if lo>43 else 0))]; n('taiko',40,x,.6,118*g,0); n('taiko',45,x+.5,.3,84*g,0); n('taiko',52,x+.75,.3,72*g,0); n('timp',lo,x,.6,112*g,0)
        for k in range(4): n('vla',c[k%3]+12*(k==3),x+.25*k,.2,112*g,0); n('vlc',lo,x+.25*k,.2,86*g,0)
        n('bell',c[-1]+12,x,1.4,84*g,0); n('tpt',c[-1]+(12 if c[-1]<67 else 0),x,.7,104*g,0) if j>3 else None
    [n('timp',43,12+.125*i,.12,70+6*i,0) for i in range(8)]
if KIND in 'de':
    if KIND=='d': # the book: a music box, the cover opens, pages turn, the building climbs
        for i,m in enumerate((81,76,72,76,83,79,76,72)): n('glk',m,.375*i,1.6,70-3*(i%2),0); n('harp',m-12,.375*i,1.4,66,0)
        [n('slow',m,0,3.1,40,0) for m in(45,57,64)]; [n('choir',m,1.5,1.7,38,0) for m in(57,64)]; swell+=[(3.0,1.1)]; boom+=[(1.9,.5),(3.0,1.)]
        for j in range(5): [n('harp',m,3.2+.72*j+.045*k,1.2,66+5*j,0) for k,m in enumerate(((57,60,64,69,72,76,81),(53,57,60,65,69,72,77),(55,60,64,67,72,76,84),(55,59,62,67,71,74,83),(57,60,64,69,76,81,88))[j])]
        for c,x,l in(((45,57,60,64,69),3,1.6),((41,53,57,60,69),4.6,1.5),((48,55,60,64,72),6.1,1.5)): [n('slow',m,x,l+.05,74+4*x,0) for m in c]; [n('choir',m,x,l+.05,56+5*x,0) for m in c[1:]]; [n('horn',m,x,l,62+4*x,0) for m in c[1:3]]; n('cb',c[0]-12,x,l,80,0)
    else: # the galaxy: a low drone, falling bells, arpeggios that keep doubling
        [n('cb',33,0,7.6,84,0),n('vlc',45,0,7.6,70,0)]; [n('choir',m,0,3.9,62,0) for m in(57,64,69)]; [n('choir',m,3.9,3.7,74,0) for m in(57,60,65,69)]; [n('trem',m,0,7.6,46,0) for m in(69,76)]; boom+=[(0.,1.),(2.5,1.1)]; swell+=[(2.5,.8),(5.,.9)]; crash.append((2.5,.35))
        for i,m in enumerate((93,88,84,81,88,84,81,76,84,81,76,72)): n('glk',m,.32*i,2.4,58,0); n('bell',m-12,.32*i,3,34,0) if i%4==0 else None
        for i in range(16): n('harp',(57,64,69,72,76,72,69,64)[i%8]+(12 if i>7 else 0),2+.25*i,1.,62+2*i,0)
        for i in range(8): n('vla',(57,60,64,69)[i%4],6+.2*i,.2,66+4*i,0)
    c=((57,60,64,69),45),((53,57,60,65),41),((55,60,64,72),48),((55,59,62,67),43),((57,60,65,69),41) # the climb: half-beat ostinato, drums and brass growing to the edge
    for j,(h_,lo) in enumerate(c):
        x=7.6+.96*j if j<4 else 11.44; l=.96 if j<4 else 1.1; g=.62+.09*j; n('cb',lo-12 if lo>40 else lo,x,l,104*g,0); [n('slow',m,x,l+.04,108*g,0) for m in h_]; [n('choir',m,x,l+.04,112*g,0) for m in h_]; [n('horn',m,x,l,104*g,0) for m in h_[:3]]; [n('vln',m+12,x,l,96*g,0) for m in h_[1:]]
        for k in range(4): n('vlc',lo,x+.24*k,.2,100*g,0); n('vla',h_[k%4]+(12 if j>2 else 0),x+.24*k,.2,108*g,0)
        n('taiko',40,x,.6,114*g,0); n('taiko',45,x+.48,.4,90*g,0); n('timp',lo if lo>40 else lo+12,x,.6,104*g,0); boom.append((x*.625,.5*g))
        if j>1: [n('tbn',m-12,x,l,92*g,0) for m in h_[2:]]; n('tpt',h_[-1]+(12 if h_[-1]<67 else 0),x,l,88*g,0)
    [n('timp',43,11.6+.11*i,.11,52+7*i,0) for i in range(9)]; [n('vln',72+i,11.0+.15*i,.16,64+4*i,0) for i in range(12)]; swell.append((8.12,1.8))
hit(8.125,(60,64,67,72,79),36,2.5,1.05); crash.append((8.125,1.5)); n('bell',72,13,4,110,0); n('bell',79,14,4,84,0); [n('harp',m,13.2+.09*i,3,96,0) for i,m in enumerate((60,64,67,72,76,79,84,88,91,96))]
# first ten seconds of the story: one piano note, one idea
for m,x in((69,0),(76,1.5),(72,2),(81,4),(76,5.5),(79,6),(76,8),(74,10),(72,12)): n('pno',m,x+16.4,3.5,74,0); n('glk',m+12,x+16.4,2,34,0)
n('pno',33,16.4,8,80); n('pno',45,16.4,8,70); boom.append((10.25,.6))
LG=262. # second the logo scene starts
# logo: every page, letter and slogan word has its own note, then the full orchestra (seconds from LG)
q=lambda s:(LG+s)/.625
[n('trem',m,q(.1),7.1,62,0) for m in(55,60,64)]; [n('choir',m,q(.1),7.1,74,0) for m in(48,55,60,64)]
for i,m in enumerate((67,72,76,79)): n('horn',m-12,q(.52+.375*i),1.2,96,0); n('bell',m,q(.52+.375*i),2,74,0); n('harp',m,q(.52+.375*i),2,96,0); boom.append((LG+.52+.375*i,.35))
for i,m in enumerate((72,74,76,79,81,83,84,88,91)): n('harp',m,q(2.28+.09*i),1.5,82+3*i,0); n('glk',m,q(2.28+.09*i),1,60,0)
# the narrator says the three words over three rising chords ...
for s,c,lo,g in((4.6,(60,65,69,72),41,.62),(5.73,(62,67,71,74),43,.74),(6.83,(62,65,67,71,77),43,.86)):
    for m in c: [n(i,m+o,q(s),1.05 if s<6 else 1.0,v*g,0) for i,o,v in(('horn',-12,108),('tbn',-12,96),('choir',0,112),('slow',0,104),('vln',12,86))]
    [n(i,lo+o,q(s),1.1,108*g,0) for i,o in(('cb',0),('vlc',12),('slow',0))]; n('timp',lo,q(s),1.2,112*g,0); n('bell',c[-1],q(s),3,92*g,0); boom.append((LG+s,.7*g))
# ... then silence for a blink and the whole orchestra on the last chord
HIT=8.0; swell.append((LG+HIT-.05,1.7)); [n('timp',43,q(6.95+.075*i),.11,34+6*i,0) for i in range(13)]; [n('trem',m,q(6.83),1.7,96,0) for m in(67,71,74,79)]
for d0,dur,g in((0,8.6,1.),):
    for m in(60,64,67,72,76,79): [n(i,m+o,q(HIT+d0),dur,v*g,0) for i,o,v in(('horn',-12,118 if m<77 else 0),('tbn',-12,108 if m<73 else 0),('choir',0,122),('choir',12,100 if m in(67,72) else 0),('tpt',0,112 if m in(67,72,76,79) else 0),('slow',0,114),('vln',12,110),('trem',12,70))]
    for i,m in(('cb',24),('cb',36),('tuba',36),('tuba',24),('vlc',36),('vlc',48),('slow',36),('slow',48),('tbn',36)): n(i,m,q(HIT+d0),dur,120*g,0)
n('timp',36,q(HIT),2,122,0); n('timp',48,q(HIT),2,122,0); [n('timp',36,q(HIT+.45+.07*i),.1,max(14,78-1.6*i),0) for i in range(38)]
n('taiko',40,q(HIT),1,122,0); n('taiko',45,q(HIT),1,122,0); boom+=[(LG+HIT,2.),(LG+HIT+.62,.8),(LG+HIT+1.25,.9)]; crash+=[(LG+HIT,1.7),(LG+HIT+1.25,.7)]
n('taiko',40,q(HIT+.625),1,104,0); n('taiko',40,q(HIT+1.25),1,114,0); n('timp',36,q(HIT+1.25),1,112,0)
for i,m in enumerate((84,79,76,72,79,76,72,67)): n('bell',m,q(HIT+.3125*i),3,104-5*i,0)
[n('harp',m,q(HIT+.2+.055*i),2.5,104,0) for i,m in enumerate((48,52,55,60,64,67,72,76,79,84,88,91,96))]
# ---------------- render + hall ----------------
rng=np.random.default_rng(5); tt=lambda d:np.arange(int(d*SR))/SR
def band(x,a,b): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/b)**4)*(f/a)**2/(1+(f/a)**2),len(x))
def rd(k,tmp):
    p=f'{tmp}/{k}.wav'; mid=p[:-4]+'.mid'; import mido; s=S[k]; f=mido.MidiFile(ticks_per_beat=480); t=mido.MidiTrack(); f.tracks.append(t); t.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(96))); c=0
    for b,_,m in sorted(s.ev,key=lambda e:(e[0],e[1])): u=int(b*480); t.append(m.copy(time=max(0,u-c))); c=max(c,u)
    f.save(mid); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','.5','-r',str(SR),'-F',p,SF,mid],check=True,stdout=subprocess.DEVNULL)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2); o=np.zeros((N,2),np.float32); m=min(N,len(x)); o[:m]=x[:m]; return k,o
dry=np.zeros((N,2)); wet=np.zeros((N,2))
with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as ex:
    for k,x in ex.map(lambda k:rd(k,tmp),S): g=INS[k]; dry+=x*g[2]; wet+=x*g[2]*g[3]
def add(x,t,g,s=.6,w=1.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]; X=x if x.ndim==2 else np.stack([x,x],1); dry[i:i+len(X)]+=X*g*w; wet[i:i+len(X)]+=X*g*s
t=tt(2.2); BM=np.sin(2*np.pi*(38*t+34*(1-np.exp(-t*14))/14*2.2))*np.exp(-t*2.6)+band(rng.standard_normal(len(t)),60,420)*np.exp(-t*16)*.9
t=tt(4.5); CR=np.stack([band(rng.standard_normal(len(t)),3200,15000)*(np.exp(-t*1.5)*.7+np.exp(-t*12)) for _ in(0,1)],1)
t=tt(2.4); SW=np.stack([band(rng.standard_normal(len(t)),2200,14000)*(t/2.4)**3.2 for _ in(0,1)],1)
t=tt(.35); SN=band(rng.standard_normal(len(t)),900,7500)*np.exp(-t*22)+np.sin(2*np.pi*185*t)*np.exp(-t*30)*.5
for a,g in boom: add(BM,a,.27*g,.3)
for a,g in crash: add(CR,a,.085*g,.5)
for a,g in swell: add(SW,a-2.4,.07*g,.5)
for a,g in snare: add(SN,a,.075*g,.6)
t=tt(3.6); L=N+len(t); early=lambda c:sum(np.roll(np.eye(1,len(t),0)[0],int(SR*d))*g for d,g in((.019+c*.004,.5),(.031-c*.003,.42),(.047+c*.005,.33),(.068,.25)))
out=dry.copy()
for c in(0,1):
    ir=band(rng.standard_normal(len(t)),180,5200)*np.exp(-t*2.3)*np.minimum(1,t/.03); ir=ir/np.sqrt((ir**2).sum())+early(c)*.35
    out[:,c]+=.62*np.fft.irfft(np.fft.rfft(wet[:,c]*.8+wet[:,1-c]*.2,L)*np.fft.rfft(ir,L),L)[:N]
def eq(x): # clear the crowded middle, more floor and more air
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR)+1; db=-4*np.exp(-(np.log2(f/650)/.75)**2)+2.5*np.exp(-(np.log2(f/85)/.7)**2)+4.5/(1+(4200/f)**2); return np.fft.irfft(X*10**(db/20),len(x))
for c in(0,1): out[:,c]=eq(band(out[:,c],28,17000))
# glue: slow level rider, then a soft ceiling
e=np.sqrt(np.convolve((out**2).mean(1)[::441],np.hanning(150)/np.hanning(150).sum(),'same')); e=np.interp(np.arange(N),np.arange(len(e))*441,e); ref=np.percentile(e,80); out*=((np.maximum(e,ref*.12)/ref)**-.3)[:,None]
out/=np.percentile(np.abs(out),99.9); out=np.tanh(out*.95)*.88; out*=np.clip((END-.4-np.arange(N)/SR)/1.2,0,1)[:,None]
with wave.open(sys.argv[1],'wb') as o: o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((out*32000).astype('<i2').tobytes())
print('stems',len(S),'peak',abs(out).max().round(2),'rms per 10 s',[round(20*np.log10(np.sqrt((out[i*SR:(i+10)*SR]**2).mean())+1e-9),1) for i in range(0,270,10)])
