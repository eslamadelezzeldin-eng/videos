"""The four major risks as one 3D stage: a camera travels over four islands, each one shows the risk, then the answer.
risks3d.py OUT WIDTH SAMPLES k n          frames k::n up to second 85, 24 fps (second 0 = second 1023 of the overlay clock; the table covers the picture after that)
risks3d.py OUT WIDTH SAMPLES still t t t"""
import sys,os,time
AV=sys.argv[1:]; sys.argv=['x']
from equip import *
R2=P/2; D=15.0; XS=[i*D for i in range(4)]
RISK=[2.2,8.3,13.0,17.0]; FIX=[5.5,10.7,15.1,18.8]; LAST=20.6
# The scenes are written on a short clock (the lists above); WARP lays their cues on the words of the narration, so the actions keep their natural speed.
V0=.4 # the voice starts here
WP=[(-9,-9),(0,0),(2.2,8.2),(3.0,10.0),(3.45,11.6),(3.9,13.4),(4.35,15.2),(5.45,17.4),(5.5,24.0),(5.7,24.4),(6.0,25.0),(7.05,27.6),(8.0,29.6),(8.1,30.8),(8.3,31.0),(8.9,32.6),(9.98,36.6),(10.6,39),(10.7,42.1),(10.8,42.5),(11.8,44.1),(11.9,45.0),(12.3,46.2),(12.9,48.2),(13.0,49.5),(13.1,50.8),(13.35,52.6),(13.7,53.5),(14.1,54.6),(14.5,55.5),(14.9,57.2),(15.1,59.6),(15.15,59.8),(15.5,60.6),(15.75,61.0),(15.9,61.3),(16.0,61.6),(16.9,65),(17.0,66.2),(17.25,67.9),(17.35,68.1),(17.75,68.7),(18.55,69.55),(18.58,76.0),(18.8,76.4),(18.9,76.6),(19.5,77.4),(20.2,79.8),(20.6,83.2),(25,92),(99,999)]
def W(t):
    for (a,b),(c_,d) in zip(WP,WP[1:]):
        if t<=c_: return b+(d-b)*(t-a)/(c_-a)+(V0 if t>1 else 0)
    return t+V0
_an,_al,_wo,_wa=anim,alive,work,walk
def anim(o,mode,t,d=.55,out=None): return _an(o,mode,W(t),d,None if out is None else W(out))
def alive(o,a,b): return _al(o,W(a),W(b))
def work(J,k,a,b,ph=0): return _wo(J,k,W(a),W(b),ph,5.5)
def walk(J,pts): return _wa(J,[(W(q[0]),)+tuple(q[1:]) for q in pts])
NV=mat('stage','#16294f',.32); SLAB=mat('slab','#e9e1d3',.6); SIDE=mat('slabside','#2a4a86',.5); WARN=mat('warn','#e0100c',.5,emit=.75); OKM=mat('okm','#2fd18a',emit=3.2)
ASPH=mat('asph','#4a505c',.9); LINE=mat('line','#f7e9c0',.6,emit=.3); BRK=mat('brk','#b98d6d',.95,noise='#9d7458',kind='brick'); PNT=mat('pnt','#f3ead9',.65); TERRA=mat('terra','#c9784a',.7); MINT=mat('mint','#8fd0bd',.7); PAPR=mat('papr','#fbf7ec',.7)
GLD=mat('gld','#ffc24d',.3,metal=.6,emit=.25); CARDB=mat('cardb','#2f7bf0',.35,emit=.25); INK=mat('ink','#14264d',.6); OAK=mat('oak','#d3a873',.5,noise='#bd8f5c',kind='wood',scale=3); SEAL=mat('seal','#d8342c',.45,emit=.15)
box((600,400,.1),(22,10,-.62),NV,bev=0)
ST=[]
def rng(r,z,m,parent): # glowing rim of an island
    o=tor(r,.045,(0,0,z),m,(0,0,0),parent,72,8); return o
for i,x in enumerate(XS):
    g=empty((x,0,0)); ST.append(g); cyl(3.15,.34,(0,0,-.38),SIDE,parent=g,seg=72,r2=3.25); cyl(3.2,.06,(0,0,-.05),SLAB,parent=g,seg=72)
    a=rng(3.34,-.2,WARN,g); alive(a,RISK[i],FIX[i]); b=rng(3.34,-.2,OKM,g); alive(b,FIX[i],99); c=rng(3.34,-.2,mat('idle','#4f86ff',emit=.9),g); alive(c,-1,RISK[i])
def slam(o,t,out=None): anim(o,'drop',t,.5,out)
def bob(o,a,ph=0,h=.06):
    L=o.location.copy(); FUNCS.append(lambda t:(setattr(o,'location',L+Vector((0,0,h*math.sin((t+ph)*2.2)))),setattr(o,'rotation_euler',(0,0,.16*math.sin((t+ph)*1.3)))) and None)
# a 3D sign on a post: exclamation mark during the risk, tick during the answer
def marks(i,x,y,z):
    g=empty((x,y,z),0,ST[i]); w=empty((0,0,0),0,g); pm=empty((0,0,0),0,w)
    me=bpy.data.meshes.new('tri'); v=[(0,0,.46),(-.5,0,-.4),(.5,0,-.4)]; me.from_pydata([(a,-.07,c) for a,b,c in v]+[(a,.07,c) for a,b,c in v],[],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]); me.materials.append(SEAL); ob('tri',me,parent=pm)
    box((.1,.05,.36),(0,-.09,.03),WHITE,parent=pm); box((.1,.05,.1),(0,-.09,-.26),WHITE,parent=pm); anim(w,'pop',RISK[i]+.35,.45,FIX[i]-.05); bob(pm,0,i)
    k=empty((0,0,0),0,g); q=empty((0,0,0),0,k); cyl(.45,.13,(0,.06,0),mat('okd','#1fa971',.4,emit=.35),(R2,0,0),q,seg=48); box((.1,.05,.3),(-.14,-.1,-.06),WHITE,(0,-P/4,0),q); box((.1,.05,.52),(.08,-.1,.02),WHITE,(0,P/4,0),q); anim(k,'pop',FIX[i]+.45,.45); bob(q,0,i)
# ---------- 1 fewer customers ----------
g=ST[0]; box((4.6,.14,2.5),(0,1.75,0),PNT,parent=g,origin='b'); box((4.6,.16,.5),(0,1.74,0),OAK,parent=g,origin='b'); text('Riwaq Café',(1.0,1.6,2.06),.4,INK,parent=g,ext=.03); box((2.1,.04,.03),(1.0,1.62,1.74),LED,parent=g,bev=0)
ct=empty((.9,1.15,0),0,g); box((2.0,.5,.95),(0,0,0),OAK,parent=ct,origin='b'); box((2.1,.58,.06),(0,0,.95),MARBLE,parent=ct,origin='b'); espresso((.35,.02,1.01),ct); grinder((-.35,.05,1.01),ct,INOX); cupstack((-.72,0,1.01),ct)
ba=person((.95,1.5,0),-R2,NAVY,apron=DARK,hair=1,parent=g); work(ba,'talk',-1,99)
SEATS=[]
for (x,y) in((-1.45,-.45),(1.35,-.95)):
    roundtable((x,y,0),.48,.7,g)
    for a in(0.15,P-.15): tubchair((x+.85*math.cos(a),y+.85*math.sin(a),0),a+P,TERRA if x<0 else MINT,g).scale=(.9,)*3; SEATS.append((x+.78*math.cos(a),y+.78*math.sin(a),a+P))
    cup((x+.1,y-.12,.745),g); cup((x-.16,y+.1,.745),g,YEL)
plant((-2.35,1.15,0),1.3,g,2); plant((2.45,.9,0),1.1,g,5)
SH=[RED,YEL,BLUE,LEAF]; OUTT=[3.0,3.45,3.9,4.35]; INT=[6.0,6.35,6.7,7.05]
for j,(x,y,r) in enumerate(SEATS):
    a=person((x,y,-.02),r,SH[j],hair=j%4,skin=j%4,sit=True,longhair=j%2==1,parent=g,s=.8); anim(a['root'],'pop',-2,.1,OUTT[j]); work(a,'talk',-1,5,j)
    b=person((x,y,-.02),r,SH[(j+2)%4],hair=(j+1)%4,skin=(j+2)%4,sit=True,longhair=j%2==0,parent=g,s=.8); anim(b['root'],'pop',INT[j],.4); work(b,'talk',5,99,j)
for j,(t0,ph) in enumerate(((5.7,0),(6.2,1))): # new members walk in
    a=person((3,-1.5,0),0,(ORG,NAVY)[j],hair=j+1,skin=j,longhair=j==0,parent=g,s=.8); anim(a['root'],'pop',t0,.3); walk(a,[(t0,-2.9+.3*j,-1.9),(t0+1.9,-.35+.75*j,-1.15-.35*j)]); work(a,'wave',t0+2.1,99,j)
mc=empty((-1.35,.3,2.0),0,g); mp=empty((0,0,0),0,mc); box((1.5,.05,.92),(0,0,0),CARDB,parent=mp,bev=.024); text('MEMBER',(-.2,-.04,.2),.2,WHITE,parent=mp,ext=.01); text('Riwaq Café',(-.22,-.04,-.24),.14,GLD,parent=mp,ext=.01); cyl(.13,.03,(.5,-.03,.18),GLD,(R2,0,0),mp,seg=32); box((1.5,.02,.07),(0,-.03,-.02),GLD,parent=mp,bev=0); anim(mc,'pop',5.55,.5); bob(mp,0)
marks(0,2.25,-.5,2.15)
# ---------- 2 late equipment ----------
g=ST[1]; box((6.1,1.5,.03),(0,-1.1,0),ASPH,parent=g,bev=0); [box((.55,.07,.01),(-2.4+1.2*i,-1.1,.02),LINE,parent=g,bev=0) for i in range(5)]
bx=empty((1.45,1.05,0),0,g); box((2.5,.6,.95),(0,0,0),OAK,parent=bx,origin='b'); box((2.6,.68,.06),(0,0,.95),MARBLE,parent=bx,origin='b')
for o,t in((espresso((.1,0,1.01),bx),11.9),(grinder((.82,0,1.01),bx,INOX),12.1),(possys((-.8,0,1.01),bx),12.3)): slam(o,t)
gh=empty((0,0,0),0,bx); [box((w_,.03,h_),(x_,-.05,1.02),mat('ghost','#7fb0ff',.5,emit=.35),parent=gh,origin='b') for x_,w_,h_ in()]
def lorry(y,body,cab,label):
    q=empty((0,y,.03),0,g); q.scale=(.62,)*3; box((3.0,1.6,1.7),(-.5,0,.55),body,parent=q,origin='b',bev=.05); box((1.15,1.5,1.25),(1.65,0,.45),cab,parent=q,origin='b',bev=.16); box((.1,1.3,.5),(2.2,0,1.12),BLACK,parent=q,bev=.04); box((.5,1.53,.42),(1.8,0,1.14),BLACK,parent=q,bev=.05); box((4.2,1.3,.16),(0,0,.42),DARK,parent=q); text(label,(-.5,-.82,1.45),.34,cab,parent=q,ext=.006)
    wh=[]
    for x in(-1.5,-.6,1.6):
        for yy in(-.72,.72): w=empty((x,yy,.32),0,q); cyl(.32,.2,(0,.1,0),BLACK,(R2,0,0),w,seg=24); cyl(.16,.215,(0,.107,0),STEEL,(R2,0,0),w,seg=6); wh.append(w)
    return q,wh
def drive(q,WH,pts):
    y=q.location.y; pts=[(W(a),x,z) for a,x,z in pts]
    def f(t):
        p=path(pts,t); v=path(pts,t+.05).x-path(pts,t-.05).x; q.location=(p.x,y+p.y,.03); [setattr(w,'rotation_euler',(0,p.x/.2,0)) for w in WH]; q.rotation_euler=(0,-.12*v+.0,0) if v else (0,0,0)
    FUNCS.append(f)
t1,w1=lorry(-.92,WHITE,NAVY,'EQUIPMENT'); alive(t1,-1,99); drive(t1,w1,[(8.1,-2.3,0),(8.9,-1.45,0)])
for s in(-1,1): bl=ball(.07,(2.25,s*.5,.75),WARN,t1); FUNCS.append(lambda t,bl=bl:setattr(bl,'scale',(1.6 if (t*3)%1<.5 else .5,)*3))
for j in range(3): cn=empty((-.15+.0*j,-1.5+.42*j,.03),0,g); cyl(.13,.34,(0,0,0),HIVIS,parent=cn,r2=.03); box((.3,.3,.03),(0,0,0),HIVIS,parent=cn,origin='b'); cyl(.1,.07,(0,0,.12),WHITE,parent=cn,r2=.075); slam(cn,8.9+.12*j,10.9)
t2,w2=lorry(-1.1,YEL,DARK,'BACKUP'); alive(t2,10.9,99); drive(t2,w2,[(10.8,4.6,-.0),(11.8,1.35,-.0)]); 
cal=empty((-1.55,1.1,.55),0,g); box((.1,.1,1.5),(-.5,0,-.5),DARK,parent=cal,origin='b'); box((.1,.1,1.5),(.5,0,-.5),DARK,parent=cal,origin='b'); box((1.7,.12,1.5),(0,0,.75),PAPR,parent=cal,origin='b',bev=.04); box((1.72,.14,.38),(0,0,1.9),SEAL,parent=cal,origin='b',bev=.04); text('WEEK',(0,-.09,2.09),.24,WHITE,parent=cal)
for j,n in enumerate((27,28,29,30,31)):
    o=text(str(n),(0,-.09,1.3),.8,SEAL if j else INK,parent=cal,ext=.02); a=7.0 if j==0 else 8.9+.36*(j-1); anim(o,'pop' if j else 'cut',a,.25 if j else .01,None); ANIM[-1][1]='pop' if j else 'cut'; e_=(8.9+.36*j) if j<4 else 11.95; alive(o,a,e_)
o=text('27',(0,-.09,1.3),.8,mat('okt','#16915f',.5,emit=.2),parent=cal,ext=.02); anim(o,'pop',11.95,.4)
marks(1,2.45,.2,2.3)
# ---------- 3 exchange rate ----------
g=ST[2]; pd=empty((-.1,.5,0),0,g); cyl(.95,.55,(0,0,0),OAK,parent=pd,seg=48); cyl(1.0,.05,(0,0,.55),MARBLE,parent=pd,seg=48); e=espresso((0,0,.6),pd); e.scale=(1.55,)*3
def stack(x,y,n0,n1,seed): # coins that pile up with the price, then go back
    r=random.Random(seed)
    for j in range(n1):
        o=empty((x+r.uniform(-.02,.02),y+r.uniform(-.02,.02),.062*j),0,g); cyl(.24,.055,(0,0,0),GLD,parent=o,seg=28); cyl(.17,.06,(0,0,0),GOLD,parent=o,seg=28)
        if j>=n0: anim(o,'drop',13.35+.065*(j-n0)+.05*seed,.3,15.5+.03*(n1-j))
[stack(x,y,n0,n1,s) for s,(x,y,n0,n1) in enumerate(((1.5,.55,5,17),(2.05,.35,4,21),(1.72,-.15,3,13),(2.3,-.3,2,9)))]
dl=empty((1.75,.3,2.45),0,g); dq=empty((0,0,0),0,dl); cyl(.46,.1,(0,.05,0),GLD,(R2,0,0),dq,seg=48); text('$',(0,-.07,0),.62,INK,parent=dq,ext=.015); text('$',(0,.07,0),.62,INK,(R2,0,P),parent=dq,ext=.015); anim(dl,'pop',13.1,.4,15.3)
FUNCS.append(lambda t:(setattr(dq,'location',(0,0,-.9+1.0*ease((t-W(13.1))/2.5))),setattr(dq,'rotation_euler',(0,0,max(0,t-W(13.1))*2.2))) and None)
pr=empty((-.1,-.75,.0),0,g); box((1.9,.16,.5),(0,0,0),INK,parent=pr,origin='b',bev=.04)
for s_,a,b,m in(('EGP 1,150,000',-9,13.7,WHITE),('EGP 1,265,000',13.7,14.1,GLD),('EGP 1,380,000',14.1,14.5,GLD),('EGP 1,495,000',14.5,15.75,mat('hot','#ff6a5c',.5,emit=.8)),('EGP 1,150,000',15.75,99,mat('cool','#5fe0a8',.5,emit=.8))): alive(text(s_,(0,-.1,.25),.235,m,parent=pr,ext=.008),a,b)
co_=empty((-1.72,-.35,0),0,g); pg=empty((0,0,1.15),(-.12,0,.22),co_); box((1.15,.04,1.5),(0,0,0),PAPR,parent=pg,bev=.01); text('CONTRACT',(0,-.03,.56),.16,INK,parent=pg,ext=.004); [box((.85 if j%3 else .6,.01,.035),(0 if j%3 else -.125,-.025,.34-.1*j),mat('ln','#9aa8c4',.8),parent=pg,bev=0) for j in range(6)]; text('FIXED PRICE',(0,-.03,-.34),.12,mat('okt','#16915f'),parent=pg,ext=.004); anim(co_,'drop',15.15,.45)
sl=empty((.32,-.05,-.55),0,pg); cyl(.17,.05,(0,0,0),SEAL,(R2,0,0),sl,seg=28); cyl(.11,.06,(0,0,0),GLD,(R2,0,0),sl,seg=28); anim(sl,'pop',15.9,.3)
lk=empty((0,0,0),0,co_); lb=empty((-.5,-.32,.2),0,lk); box((.46,.2,.38),(0,0,0),GLD,parent=lb,origin='b',bev=.05); tor(.15,.035,(0,0,.4),STEEL,(R2,0,0),lb,28,8); cyl(.045,.03,(0,-.09,.2),INK,(R2,0,0),lb,seg=16); anim(lk,'pop',16.0,.35)
marks(2,2.75,.9,1.9)
# ---------- 4 contractor stops ----------
g=ST[3]; box((4.4,.2,2.5),(0,1.3,0),BRK,parent=g,origin='b',bev=0); box((.2,2.3,2.5),(-2.15,.25,0),BRK,parent=g,origin='b',bev=0)
NC=8
for i in range(NC): # plaster and paint, board by board: three are done before the work stops
    o=box((4.18/NC+.004,.05,2.42),(-2.04+4.18/NC*i,1.18,.02),PNT,parent=g,origin='l',bev=0); anim(o,'growz',-9 if i<3 else 19.15+.13*(i-3),.3)
o=empty((-2.03,-.88,0),0,g); [anim(box((.05,2.14/5+.004,2.42),(0,2.14/5*(j+.5),.02),PNT,parent=o,origin='b',bev=0),'growz',-9 if j>2 else 19.1+.12*j,.3) for j in range(5)]
for i in range(6):
    for j in range(4):
        o=box((.66,.66,.03),(-1.6+.68*i,-1.55+.68*j,0),TILE_A if (i+j)%2 else TILE_B,parent=g,origin='b',bev=.006) if 'TILE_A' in globals() else box((.66,.66,.03),(-1.6+.68*i,-1.45+.68*j,0),mat('t%d'%((i+j)%2),('#dccdb8','#cdb99d')[(i+j)%2],.3),parent=g,origin='b',bev=.006)
        anim(o,'pop',-9 if i+j*1.2<2.5 else 19.2+.045*(i+j),.28)
anim(ladder((.15,.62,0),0,1.75,g),'pop',-9,.3,19.85); bk_=empty((.95,.55,.03),0,g); cyl(.14,.26,(0,0,0),STEEL,parent=bk_,r2=.17); cyl(.155,.02,(0,0,.235),PNT,parent=bk_); toolbox((1.5,.3,.03),.4,g)
w1=person((.62,.72,0),R2,YEL,hat=HAT,vest=True,parent=g,s=.88); alive(w1['root'],-1,18.75); work(w1,'roll',-1,17.25); walk(w1,[(17.35,.62,.72),(18.7,3.1,-1.6)])
FUNCS.append(lambda t: t<W(17.34) and setattr(w1['root'],'rotation_euler',(0,0,R2)))
pz=empty((0,0,0),0,g); [cyl(.03,1.0,(x,-1.35,0),DARK,parent=pz) for x in(-1.9,0,1.9)]; [box((.25,.02,.12),(-1.78+.255*k,-1.35,.82),(SEAL,WHITE)[k%2],parent=pz,bev=0) for k in range(15)]; box((1.3,.05,.42),(0,-1.4,.42),SEAL,parent=pz,origin='b'); text('STOPPED',(0,-1.44,.63),.22,WHITE,parent=pz,ext=.006); anim(pz,'pop',17.75,.35,18.75)
w2=person((-2,-2,0),0,BLUE,hat=HATW,vest=True,skin=1,parent=g,s=.88); anim(w2['root'],'pop',18.6,.25); walk(w2,[(18.6,-2.3,-1.75),(19.5,-.6,.45)]); work(w2,'roll',19.65,99)
FUNCS.append(lambda t: t>W(19.52) and setattr(w2['root'],'rotation_euler',(0,0,R2)))
w3=person((-2,-2,0),0,MINT,hat=HATW,vest=True,skin=2,parent=g,s=.88); anim(w3['root'],'pop',18.75,.25); walk(w3,[(18.75,2.4,-1.85),(19.7,1.55,-.35)]); work(w3,'wave',19.9,99)
lp_=empty((0,0,0),0,g); box((3.7,.03,.04),(0,1.12,2.2),LED,parent=lp_,bev=0); text('Riwaq Café',(.2,1.13,1.62),.4,INK,parent=lp_,ext=.02); anim(lp_,'pop',20.0,.35)
marks(3,2.45,.55,2.35)
compile_anim()
# ---------- camera: one flowing move, island to island ----------
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); S.camera=co; cam.clip_end=300; cam.sensor_width=36
def near(i,s): # s 0..1: slow orbit over an island; the subject fills the right half, text boxes and the table the left half
    x=XS[i]; return (x-3.6+1.1*s,-11.7+.4*s,4.3-.25*s),(x-2.85+.25*s,.0,.85)
C=[(0,(-12,-15,6.2),(9,0,-.4),30),(6.6,(-8.5,-13.6,5.4),(5,0,.1),30)]
for i,(a,b) in enumerate(((8.9,30.0),(32.2,48.6),(50.8,65.4),(67.6,82.4))): C+=[(a,)+near(i,0)+(29,),(b,)+near(i,1)+(30,)]
C+=[(85.4,(57,-17,7.5),(33,0,-.5),30),(93,(55.5,-16.5,7.0),(33,0,-.5),30)]
def camset(t):
    i=max([j for j in range(len(C)-1) if C[j][0]<=t]+[0]); a,b=C[i],C[i+1]; h=b[0]-a[0]; x=clamp((t-a[0])/h); V=Vector
    def tan(j,c):
        if j in(0,len(C)-1): return V((0,0,0))
        u,v=(V(C[j][c])-V(C[j-1][c]))/(C[j][0]-C[j-1][0]),(V(C[j+1][c])-V(C[j][c]))/(C[j+1][0]-C[j][0]); return V([0 if p*q<=0 else 2*p*q/(p+q) for p,q in zip(u,v)]) # never overshoots
    H=lambda c:(2*x**3-3*x*x+1)*V(a[c])+(x**3-2*x*x+x)*h*tan(i,c)+(3*x*x-2*x**3)*V(b[c])+(x**3-x*x)*h*tan(i+1,c)
    p,q=H(1),H(2); co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); cam.lens=a[3]+(b[3]-a[3])*ease(x)
# ---------- light ----------
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=srgb('#12295a'); bg.inputs[1].default_value=.55
def light(kind,loc,e,col,size,rot=(0,0,0)):
    l=bpy.data.lights.new(kind,kind); l.energy=e; l.color=srgb(col)[:3]; o=bpy.data.objects.new(kind,l); COL.objects.link(o); o.location=loc; o.rotation_euler=rot
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    o.visible_glossy=False; return o
light('SUN',(0,0,9),1.5,'#ffe9cf',.14,(.72,.32,-.5)); KEYL=[]
for i,x in enumerate(XS): KEYL.append((light('AREA',(x-1.5,-4.2,5.2),0,'#ffd9a6',2.6,(.62,-.25,0)),light('AREA',(x,-2.5,3.6),0,'#ff4a3a',2.5,(.5,0,0)),light('AREA',(x+3.5,4,4),130,'#5f8dff',3,(-.7,.7,0))))
def lights(t):
    for i,(k,r,b) in enumerate(KEYL):
        bad=ease((t-W(RISK[i])-.3)/.8)*(1-ease((t-W(FIX[i]))/.7)); here=ease((t-W(RISK[i])+.5)/.8); fin=ease((t-W(LAST))/1.2)
        k.data.energy=(210+230*max(here*(1-bad*.75),fin)); r.data.energy=130*bad*(.8+.2*math.sin(t*4))
FUNCS.append(lights)
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.75
S.render.engine='CYCLES'; S.render.use_persistent_data=True; c=S.cycles
c.use_adaptive_sampling=False; c.use_light_tree=False; c.use_fast_gi=True; c.ao_bounces=1; c.ao_bounces_render=1; w.light_settings.distance=1.5; w.light_settings.ao_factor=.6; c.use_denoising=True; c.denoising_quality='FAST'; c.denoising_prefilter='FAST'
c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=12
OUT,W_,SP=AV[0],int(AV[1]),int(AV[2]); S.render.resolution_x=W_; S.render.resolution_y=W_*9//16; c.samples=SP; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95; os.makedirs(OUT,exist_ok=True)
fr=[round(float(x)*24) for x in AV[4:]] if AV[3]=='still' else (list(range(0,85*24,2))+list(range(1,85*24,2)))[int(AV[3])::int(AV[4])]
for f in fr:
    p=os.path.join(OUT,'%05d.jpg'%f)
    if AV[3]!='still' and os.path.exists(p): continue
    s=time.time(); apply(f/24); camset(f/24); c.seed=f%7; S.render.filepath=p; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-s,2),flush=True)
