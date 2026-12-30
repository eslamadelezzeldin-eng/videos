from props import *
import props, lib
Z=.10  # finished floor level
R2=P/2
# ================= timeline (seconds) =================
T=dict(idea=0,mind=10,bmc=18,wbs=28,rent=36,par=48,mech=57,elec=66,plumb=74,fin=82,mkt=100,furn=106,equip=120,stock=129,soft=137,launch=146,hero=155,logo=167,end=177)
t_=T
RAW=mat('raw','#b9aa9a',.95,noise='#a08e7d',kind='brick'); CONC=mat('conc','#9b9893',.9,noise='#85827e',scale=1.6); CONC2=mat('conc2','#aaa7a2',.9,noise='#93908b',scale=2)
PAINT=mat('paint','#f1ebe1',.7); GYP=mat('gyp','#dfe3e2',.85); CAP=mat('cap','#262b36',.5)
TILE=[mat('tile%d'%i,c,.22,noise=d,scale=1.5) for i,(c,d) in enumerate([('#d9c9b2','#cdbba2'),('#dccdb8','#d0bfa8'),('#d5c4ac','#c9b69c')])]
RUG=mat('rug','#5a6785',.95,noise='#a7a5a8',scale=5); PAVE=mat('pave','#b3b2b5',.85,noise='#a5a4a8',scale=1); ROAD=mat('road','#55585f',.9); GROUND=mat('ground','#a9a9b8',.95)
GRASS=mat('grass','#7fae5a',.95,noise='#6a9a4a',scale=3); TRUNK=mat('trunk','#6b4a32',.9)
FACW=mat('facw','#ece5da',.7)
LOGOB=mat('logob','#2358a8',.4,emit=.4); LOGON=mat('logon','#1c3566',.4,emit=.12); NEON=mat('neon','#fff0cf',emit=7); 

A=t_['rent']; END=t_['logo']
site=empty((0,0,0),0,None,'site')
alive(site,A-.3,END)
# ---------- zones: furniture is scaled inside its own zone so the aisles stay generous ----------
ZN={'silent':((.05,6.65),.77),'relax':((.05,.05),.77),'shared':((4.5,5.5),.76),'bench':((4.55,6.9),.85),'r1':((3.75+.10/.24,2.75+.2/.24),.76),'r2':((5.95+.15/.24,2.75+.2/.24),.76),'meet':((7.7,5.5),.8),'cafe':((9.92,3.9),.8)}
ZR={n:empty((c[0]*(1-k),c[1]*(1-k),Z*(1-k)),0,site) for n,(c,k) in ZN.items()}
for n,(c,k) in ZN.items(): ZR[n].scale=(k,)*3
ZR["none"]=empty((0,0,0),0,site)
def zone(x,y):
    if math.hypot(x-3.75,y-2.75)<.95: return 'r1'
    if math.hypot(x-5.95,y-2.75)<.95: return 'r2'
    if x<1.6 and 2.4<y<6.4: return 'silent'
    if x<3.9 and 0<y<2.35: return 'relax'
    if 3<x<6.3 and 3.9<y<6.3: return 'shared'
    if 3<x<6 and 6.5<y<6.7: return 'bench'
    if 6.8<x<8.8 and 4.3<y<6: return 'meet'
    if x>6.85 and 0<y<3.95: return 'cafe'
def zput(o):
    n=zone(o.location.x,o.location.y)
    if n: o.parent=ZR[n]
    return o
def zmap(n,p):
    (cx,cy),k=ZN[n]; return (cx+k*(p[0]-cx),cy+k*(p[1]-cy),Z+k*(p[2]-Z))
def add(o,mode,t,d=.55,out=None,sfx=None,gain=.4): return anim(o,mode,t,d,out,sfx,gain)
# ---------- ground / street ----------
box((60,60,.2),(5,5,-.36),GROUND,parent=site,bev=0); box((15,10.6,.2),(5,2.6,-.19),PAVE,parent=site,bev=.03); box((60,3.4,.06),(5,-4.75,-.27),ROAD,parent=site,bev=0)
for i in range(16): box((1.2,.1,.01),(-14+2.6*i,-4.75,-.235),WHITE,parent=site,bev=0)
import mall; mall_g=mall.build(site)
for x in(-1.7,11.7):
    for y in(-1.9,2.2,6.2):
        if (x<0 and y>0) or (x>0 and y<0): continue   # the bookstore and the mall totem stand there
        g=empty((x,y,-.09),x+y,site); box((.9,.9,.12),(0,0,.05),CONC2,parent=g); cyl(.07,1.1,(0,0,.05),TRUNK,parent=g,r2=.05,seg=10)
        for i,(a,b,c,r) in enumerate([(0,0,1.55,.5),(.3,.1,1.35,.36),(-.25,.2,1.4,.36),(0,-.3,1.4,.34),(.05,.05,1.95,.34)]): ball(r,(a,b,c),LEAF if i%2 else LEAF2,g,seg=12)
# ---------- raw shell ----------
box((10.4,7.4,.2),(5,3.5,-.1),CONC,parent=site,bev=.01)
W=2.8
box((10.4,.2,W),(5,7.1,0),RAW,parent=site,origin='b',bev=0); box((.2,7,W),(-.1,3.5,0),RAW,parent=site,origin='b',bev=0); box((.2,7,W),(10.1,3.5,0),RAW,parent=site,origin='b',bev=0)
CUT=.42
for x0,x1 in((0,3.9),(6.1,10)): box((x1-x0+.4 if 0 else x1-x0,.2,CUT),((x0+x1)/2,-.1,0),CONC2,parent=site,origin='b',bev=.01)
SGB=mat('sgb','#101d38',.35); SGG=mat('sgg','#d9a441',.28,metal=.85); SGL=mat('sgl','#fff3da',.4,emit=2.4); SGO=mat('sgo','#ffbf4d',.4,emit=2.0); SGH=mat('sgh','#ffcf86',emit=5)
def shopsign(g):
    """main fascia sign: tall navy board, gold frame, light line, raised gold-edged letters, logo and slogan"""
    z0,h,w=W+.02,1.72,7.0; zc=z0+h/2
    box((w+.16,.10,h+.16),(5,-.30,zc),SGG,parent=g,bev=.04); box((w,.12,h),(5,-.33,zc),SGB,parent=g,bev=.03)
    iw,ih=w-.26,h-.24
    for s in(-1,1): box((iw,.02,.028),(5,-.40,zc+s*ih/2),SGH,parent=g,bev=0); box((.028,.02,ih),(5+s*iw/2,-.40,zc),SGH,parent=g,bev=0)
    tx,tz=6.0,zc+.19
    text('Riwaq Café',(tx,-.43,tz),1.2,SGG,parent=g,ext=.05); text('Riwaq Café',(tx,-.50,tz),1.2,SGL,parent=g,ext=.012)
    text('Study.  Work.  Connect.',(tx,-.42,zc-.52),.33,SGO,parent=g,ext=.012)
    book_logo((2.72,-.44,zc-.45),.8,SGL,SGO,g,.06)
    for x in(2.3,5,7.7): # brass picture lamps over the board
        cyl(.022,.42,(x,-.34,z0+h+.04),SGG,(1.15,0,0),g,seg=8); cyl(.05,.95,(x-.475,-.74,z0+h+.2),SGG,(0,R2,0),g,seg=12); box((.86,.05,.02),(x,-.74,z0+h+.145),SGH,parent=g,bev=0)
def top(finished):
    g=empty((0,0,0),0,site)
    m=FACW if finished else CONC2
    for x,w in((0,.4),(3.9,.4),(6.1,.4),(10,.4)): box((w,.24,W-CUT),(x,-.1,CUT),(WOOD if finished and x in(3.9,6.1) else m),parent=g,origin='b',bev=.01)
    box((10.8,1.0 if finished else .3,.12),(5,-.45 if finished else -.1,W-.12),(DARK if finished else m),parent=g,origin='b')
    box((10.5,7.5,.22),(5,3.5,W),m,parent=g,origin='b'); 
    box((10.5,.2,.85),(5,-.12,W+.0),(DARK if finished else m),parent=g,origin='b'); box((10.5,.2,.55),(5,7.1,W+.2),m,parent=g,origin='b')
    for x in(-.12,10.12): box((.2,7.4,.55),(x,3.5,W+.2),m,parent=g,origin='b')
    if finished:
        for i in range(34): box((.05,.05,.62),(.15+.294*i,-.25,W+.12),WOOD,parent=g,origin='b',bev=0)
        shopsign(g)
        box((10.3,.04,.03),(5,-.93,W-.1),LED,parent=g,bev=0)
        for x in(1,2.9,5,7.1,9): cyl(.05,.03,(x,-.5,W-.15),LEDW,parent=g)
        for x0,x1 in((.2,3.7),(6.3,9.8)):
            box((x1-x0,.02,W-1.15),((x0+x1)/2,-.1,1.03),GLASS,parent=g,origin='b',bev=0)
            for x in(x0+.03,(x0+x1)/2,x1-.03): box((.05,.07,W-1.1),(x,-.1,1.0),CAP,parent=g,origin='b',bev=0)
        box((1.8,.02,.5),(5,-.1,2.22),GLASS,parent=g,origin='b',bev=0); box((1.8,.08,.07),(5,-.1,2.15),CAP,parent=g,origin='b')
        text('Study. Work. Connect.',(2,-.13,1.75),.2,WHITE,font='pop5i',ext=.002,parent=g); text('OPEN',(8,-.13,1.75),.3,NEON,ext=.004,parent=g)
    else:
        for x0,x1 in((.2,3.7),(6.3,9.8)):
            pass
        for i in range(12): box((1.8,.03,.17),(5,-.02,.05+.185*i),GREY,parent=g,origin='b',bev=.01)
        s=empty((8,-.24,1.65),0,g); picture(2.0,1.15,(0,0,0),img_mat('rentsign','rent.png',.25),parent=s); box((2.06,.03,1.21),(0,.02,0),YEL,parent=s)
    return g
# raw top lifts away -> "cut" to one floor
def lift(o,t0,t1,h=7,a=None,b=None):
    """a..b alive; lifts between t0,t1"""
    L=o.location.copy()
    def f(t): o.location=L+Vector((0,0,h*ease((t-t0)/(t1-t0))**1.4))
    FUNCS.append(f)
r0=top(False); alive(r0,A-.3,A+8.2); lift(r0,A+6.2,A+8.2); SFX.append((A+6.2,'whoosh',.8))
F=t_['fin']
fac=top(True); topL=fac.location.copy(); alive(fac,F+13.6,END)
def facf(t):
    down=[(F+13.6,7.),(F+15.2,0.),(t_['furn']+4.0,0.),(t_['furn']+5.8,8.),(t_['launch']-.02,8),(t_['launch']-.01,0),(t_['hero']+1.2,0),(t_['hero']+3.4,9.)]
    p=path([(a,0,0,b) for a,b in down],t); fac.location=p; h=p.z>7.8
    for k in fac_k: 
        if k.hide_render!=h and t>=F+13.6: k.hide_render=h; lib._state[k]=h
SFX+= [(F+13.8,'whoosh',.7),(F+15.1,'thud',.9),(t_['furn']+4.2,'whoosh',.7),(t_['hero']+1.3,'whoosh',.8)]
fac_k=[]
# steel beams carrying MEP
beams=empty((0,0,0),0,site); alive(beams,A+8.2,F+11.4)
for y in(1.2,3.5,5.8): box((10.2,.1,.14),(5,y,W-.16),GREY,parent=beams)
# debris in the empty place
deb=empty((0,0,0),0,site); alive(deb,A-.3,t_['mech'])
rr=random.Random(4)
for i in range(26): x,y=rr.uniform(.4,9.6),rr.uniform(.5,6.6); box((rr.uniform(.08,.28),rr.uniform(.06,.14),rr.uniform(.05,.1)),(x,y,.04),[CONC2,RAW,TRUNK][i%3],rr.random()*3,deb)
box((1.6,.18,.03),(2,5.8,.03),TRUNK,.4,deb); box((1.4,.18,.03),(2.2,5.6,.06),TRUNK,-.3,deb); cyl(.25,.6,(8.8,6,0),mat('barrel','#4a6fa0',.5),parent=deb)

def crew(loc,rot,kind,t0,t1,ph=0,**k):
    hat=k.pop('hat',HAT); J=person(loc,rot,hat=hat,vest=k.pop('vest',True),**k); J['root'].parent=site; add(J['root'],'pop',t0,.45,t1); 
    if kind: work(J,kind,t0,t1,ph)
    return J
# ================= A1 rent =================
SUIT=mat('suit','#2b3246',.8); TAN=mat('tan','#b98b5a',.8); GRN=mat('grn','#2f6b57',.8); PNK=mat('pnk','#c8566b',.8); BEI=mat('bei','#d8c7a8',.85)
pm=person((0,0,0),0,NAVY,SUIT,0,0,longhair=False); pm['root'].parent=site; alive(pm['root'],A,t_['par'])
walk(pm,[(A,.6,-2.4),(A+3.2,4.6,-1.5),(A+7.6,4.6,-1.5),(A+10,4.3,2.5)],0); work(pm,'talk',A+3.4,A+7.2)
ll=person((0,0,0),0,BEI,JEAN,3,2); ll['root'].parent=site; alive(ll['root'],A,t_['par']); walk(ll,[(A,5.7,-1.5),(A+7.6,5.7,-1.5),(A+10.2,5.9,2.7)],0); work(ll,'talk',A+3.0,A+7.0,1.5)
def face(t):
    if A<=t<A+7.4: ll['root'].rotation_euler.z=P
    if A+3.2<t<A+7.4: pm['root'].rotation_euler.z=0
    if t>A+10: pm['root'].rotation_euler.z=-1.1+.5*math.sin(t); ll['root'].rotation_euler.z=-2
FUNCS.append(face)
con=empty((5.15,-1.55,1.0),0,site); picture(.3,.4,(0,0,0),img_mat('contract','contract.png',.2),(1.2,0,0),con); add(con,'pop',A+4.2,.5,A+7.0,'ding',.5)
# measuring lines (survey)
SURV=mat('surv','#ffc93a',emit=3)
for a,b,tt in(((.1,.35,.06),(9.9,.35,.06),A+8.8),((.35,.1,.06),(.35,6.9,.06),A+9.6)): pipe([a,b],.018,SURV,tt,tt+1,t_['par'],site); SFX.append((tt,'tick',.6))
o=text('10.0 m',(5,.75,.05),.5,SURV,(0,0,0),parent=site,ext=.004); add(o,'pop',A+9.6,.4,t_['par'],'pop'); o=text('7.0 m',(.85,3.5,.05),.5,SURV,(0,0,R2),parent=site,ext=.004); add(o,'pop',A+10.3,.4,t_['par'],'pop')
o=text('70 m²',(5,4.7,.05),1.1,SURV,(0,0,0),parent=site,ext=.01); add(o,'pop',A+10.7,.5,t_['par'],'ding')
# ================= B1 mechanical =================
B=t_['mech']; dend=F+11.6
from equip import *
add(toolbox((2.6,.75,0),.4,site),'drop',B+.5,.5,F+11,'clank',.3); add(drill((3.3,.7,0),-.6,site),'pop',B+.7,.4,F+11)
for i in range(7): add(duct_main((1.0+1.14*i,3.5,2.32),site,label=i in(1,4)),'drop',B+1.0+.33*i,.55,dend,'clank',.35)
add(ahu((9.05,3.5,2.32),site),'drop',B+.7,.6,dend,'thud',.5)
for i,(x,sg) in enumerate([(2.2,1),(5.0,1),(7.6,1),(2.2,-1),(5.0,-1),(7.6,-1)]):
    add(duct_branch((x,3.5+sg*.25,2.32),sg,site),'drop',B+3.7+.25*i,.55,dend,'clank',.3); add(diffuser((x,3.5+sg*1.93,2.17),site),'pop',B+5.0+.12*i,.4,dend,'pop',.3)
# condensers outside & insulated refrigerant pairs
for i,y in enumerate((4.2,5.4)):
    g,f=condenser((10.85,y,-.08),site); add(g,'drop',B+2.2+.4*i,.6,None,'thud',.5); FUNCS.append(lambda t,f=f: setattr(f,'rotation_euler',(t*9,0,0)) if t>B+6.4 else None)
    for q,r_,m_ in((0,.036,FOAM),(.09,.016,COPPER)): pipe([(10.6,y-.5,.3+q),(10.27,y-.5,.3+q),(10.27,y-.5+q,2.95),(9.6-q,y-.5+q,2.95),(9.6-q,3.6,2.95),(9.6-q,3.6,2.5)],r_,m_,B+5.4+.3*i+q,B+7.0+.3*i+q,dend,site)
    for z in(.8,1.5,2.2): o=box((.03,.2,.035),(10.24,y-.455,z),STEEL,parent=site); add(o,'pop',B+6.2+.1*z,.25,dend)
sc=empty((3.6,2.0,0),0,site); add(sc,'drop',B+.2,.6,B+8.8,'thud',.6)
for x in(-.8,.8):
    for y in(-.4,.4): cyl(.025,1.9,(x,y,0),YEL,parent=sc,seg=8)
box((1.7,.9,.06),(0,0,.95),WOOD,parent=sc)
for z in(.4,1.75):
    for y in(-.4,.4): cyl(.018,1.6,(-.8,y,z),YEL,(0,R2,0),sc,seg=8)
crew((3.3,2.05,.98),1.6,'up',B+.7,B+8.8); crew((6.3,2.6,0),1.2,'up',B+.9,B+8.8,1.2,skin=1); crew((9.0,4.6,0),0,'front',B+1.1,B+8.8,.5,skin=3); crew((5.0,.9,0),1.7,'clip',B+.4,B+8.8,hat=HATW,vest=False,shirt=NAVY,pants=SUIT)
ld=ladder((7.2,2.9,0),0,1.7,site); add(ld,'drop',B+.5,.5,B+8.8,'clank',.4)
for i in range(3): o=cyl(.09,1.4,(1.2,1.0+.21*i,.1),GALV,(0,R2,0),site,seg=16); add(o,'pop',B+.4+.1*i,.4,B+8.8)
# ================= B2 electrical =================
E_=t_['elec']; eend=F+9
DBO=dboard((9.985,3.1,1.42),site); add(DBO,'pop',E_+.25,.5,F+3.4,'clank',.6)
for i,(x,y,r) in enumerate([(9.76,3.0+1.2*k,R2) for k in range(3)]+[(9.0-1.2*k,6.72,0) for k in range(8)]): add(tray((x,y,2.66),r,site),'drop',E_+.9+.2*i,.45,dend,'clank',.22)
runs=[[(9.95,3.45,2.0),(9.95,3.45,2.6),(9.95,6.96,2.6),(6.5,6.96,2.6),(2.5,6.96,2.6),(.05,6.96,2.6),(.05,4.4,2.6),(.05,.5,2.6)],
      [(9.95,2.75,2.0),(9.95,2.75,2.5),(9.95,.4,2.5)],[(9.8,2.9,.05),(6.4,2.9,.05),(4.6,5.1,.05)],[(9.8,3.2,.05),(7.6,3.2,.05),(7.6,5.6,.05)],[(4.6,5.1,.05),(1.0,5.1,.05)],[(6.4,2.9,.05),(3.7,2.9,.05),(1.2,1.4,.05)]]
for i,r in enumerate(runs):
    a=E_+1.2+.35*i; pipe(r,.022,ORG,a,a+2.6,eend,site); SFX.append((a,'zip',.35))
drops=[(.05,y,2.6) for y in(2.75,3.75,4.75,5.75)]+[(x,6.96,2.6) for x in(3,4.6,6,7.6)]
for i,p in enumerate(drops):
    a=E_+3.0+.17*i; pipe([p,(p[0],p[1],1.0)],.018,ORG,a,a+.7,eend,site,False)
    lf=p[0]<1; add(socket((p[0]+(.012 if lf else 0),p[1]-(0 if lf else .012),.95),P if lf else R2,site),'pop',a+.6,.3,None,'tick',.4)
    for z in(1.35,1.95): add(box((.03,.09,.02) if lf else (.09,.03,.02),(p[0]+(.012 if lf else 0),p[1]-(0 if lf else .012),z),STEEL,parent=site,bev=0),'pop',a+.5,.2,eend)
for i,(x,y,z,r) in enumerate([(9.95,3.45,2.6,0),(9.95,6.6,2.6,0),(6.5,6.94,2.6,R2),(2.5,6.94,2.6,R2),(.06,4.4,2.6,P),(9.95,2.75,2.5,0)]): add(jbox((x,y,z),r,site),'pop',E_+1.6+.3*i,.3,eend,'tick',.3)
bulb=mat('bulb','#ffdf9a',emit=14)
for i,(x,y) in enumerate([(2.2,1.2),(5,1.2),(8,1.2),(1.6,5.8),(4.6,5.8),(7.6,5.8)]):
    g=empty((x,y,W-.2),0,site); cyl(.008,.5,(0,0,-.5),BLACK,parent=g,seg=6); cyl(.035,.07,(0,0,-.55),BLACK,parent=g,seg=10); ball(.075,(0,0,-.62),bulb,g); add(g,'pop',E_+5.6+.18*i,.35,F+11.4,'switch',.45)
SPARK=mat('spark','#fff2a8',emit=30)
for i,r in enumerate(runs[:2]): 
    o=ball(.06,(0,0,0),SPARK,site,seg=8); alive(o,E_+4.2,E_+8)
    def sp(t,o=o,r=r): 
        L=[(Vector(b)-Vector(a)).length for a,b in zip(r,r[1:])]; d=((t-E_)*4.5)%sum(L)
        for a,b,l in zip(r,r[1:],L):
            if d<=l: o.location=Vector(a).lerp(Vector(b),d/l); break
            d-=l
    FUNCS.append(sp)
crew((9.3,3.95,0),-.75,'front',E_+.3,E_+7.9,skin=2); crew((4.6,6.4,0),R2,'up',E_+.4,E_+7.9,.8); crew((1.0,3.8,0),P,'front',E_+.5,E_+7.9,.3,skin=1); crew((6.2,3.6,0),2.2,'down',E_+.6,E_+7.9,.3,skin=3)
g=empty((6.9,1.6,0),.5,site); cyl(.3,.05,(0,0,0),WOOD,parent=g,seg=24); cyl(.14,.3,(0,0,.05),ORG,parent=g); cyl(.3,.05,(0,0,.35),WOOD,parent=g,seg=24); add(g,'drop',E_+.3,.5,E_+7.9,'thud',.4)
ld=ladder((3.9,6.0,0),0,1.6,site); add(ld,'pop',E_+.2,.4,E_+7.9)
# ================= B3 plumbing =================
Q=t_['plumb']; pend=F+8.6
add(heater((9.72,6.3,1.75),site),'drop',Q+.8,.6,None,'thud',.6)
PV=mat('pvc','#d9dde0',.35)
pp=[([(10.0,6.75,.06),(9.0,6.75,.06),(9.0,4.0,.06),(9.2,2.9,.06),(7.4,2.9,.06)],PXB,.035,.0),([(9.72,6.3,1.38),(9.72,6.3,.06),(9.15,6.3,.06),(9.15,4.0,.06),(9.35,2.7,.06),(7.6,2.7,.06)],PXR,.03,.7),
    ([(7.6,2.45,.05),(9.55,2.45,.05),(9.55,6.9,.05)],PVCG,.055,1.4),([(9.0,5.0,.06),(9.9,5.0,.06),(9.9,5.0,.85)],PXB,.028,2.4),([(9.15,5.2,.06),(9.93,5.2,.06),(9.93,5.2,.85)],PXR,.026,2.7),([(7.4,2.9,.06),(7.4,2.6,.06),(7.4,2.6,.7)],PXB,.028,3.0),([(7.6,2.7,.06),(7.6,2.6,.7)],PXR,.026,3.2),([(9.0,6.4,.06),(9.6,6.95,.06),(9.6,6.95,.5)],PXB,.026,3.0)]
for r,m,w,d in pp: pipe(r,w,m,Q+1.2+d,Q+1.2+d+1.9,pend,site); SFX.append((Q+1.2+d,'water' if m is PXB else 'clank',.35))
for r,m,w,d in pp:
    for k,q in enumerate(r[1:-1]): add(union(q,site,w*1.45) if m is not PVCG else ball(w*1.5,q,PVCG,site,seg=14),'pop',Q+1.4+d+.35*k,.25,pend,'tick',.2)
add(wc((9.5,6.58,0),site),'drop',Q+4.6,.6,None,'thud',.6); add(basin((9.96,5.1,.86),site),'drop',Q+4.9,.55,None,'thud',.5); add(floordrain((9.3,5.4,.012),site),'pop',Q+4.3,.3,pend)
add(manifold((9.97,4.45,.72),site),'pop',Q+2.2,.45,F+3.4,'clank',.5)
for i,(x,y,a,m) in enumerate([(9.0,4.6,R2,PXB),(9.15,4.9,R2,PXR),(8.2,2.9,0,PXB),(8.5,2.7,0,PXR)]): add(valve((x,y,.065),a,m,site),'pop',Q+3.2+.2*i,.35,pend,'clank',.3)
for i,(x,y,a) in enumerate([(9.07,5.6,R2),(9.07,4.3,R2),(9.55,5.8,R2),(9.55,3.6,R2),(8.7,2.8,0),(7.9,2.8,0)]): add(saddle((x,y,.055),a,site,.3 if i<2 or i>3 else .17),'pop',Q+3.0+.15*i,.25,pend,'tick',.2)
gauge,nd=testpump((8.1,3.55,0),.12,site); add(gauge,'drop',Q+4.9,.5,Q+7.9,'thud'); hs=empty((0,0,0),0,site); hoserun(hs,(7.86,3.52,.36),(8.2,2.93,.12),RUB,.013,.1); merge(hs); add(hs,'pop',Q+5.2,.3,Q+7.9)
FUNCS.append(lambda t: setattr(nd,'rotation_euler',(0,-2.2+3.0*ease((t-Q-5.6)/1.6)+.03*math.sin(t*20),0)) if Q+4.8<t<Q+8 else None)
add(toolbox((6.6,4.5,0),.5,site),'drop',Q+.4,.45,Q+7.9,'clank',.3)
crew((8.15,6.2,0),0,'down',Q+.3,Q+7.9,skin=1); crew((7.0,3.6,0),-1.2,'down',Q+.5,Q+7.9,.9,skin=0); crew((9.1,6.0,0),.6,'up',Q+.7,Q+3.8,.3,skin=2)
for i in range(5): o=cyl(.045,1.5,(5.0,4.2+.11*i,.05),[PXB,PXR,PVCG][i%3],(0,R2,0),site,seg=14); add(o,'pop',Q+.3+.06*i,.4,Q+7.9)
# ================= A3 finishing =================
# 1 partitions 0-3.5s
def glasswall(x0,y0,x1,y1,h,t,door=None):
    d=Vector((x1-x0,y1-y0,0)); l=d.length; g=empty((x0,y0,0),math.atan2(d.y,d.x),site); n=max(1,round(l/.95))
    for i in range(n+1): box((.05,.07,h),(l*i/n,0,0),CAP,parent=g,origin='b',bev=0)
    for z in(0,h-.06): box((l,.07,.06),(0,0,z),CAP,parent=g,origin='l',bev=0)
    box((l,.015,h-.1),(0,0,.05),GLASS,parent=g,origin='l',bev=0); add(g,'growz',t,.9,None,'glass',.35)
def gyp(x0,y0,x1,y1,h,t,th=.1):
    d=Vector((x1-x0,y1-y0,0)); l=d.length; a=math.atan2(d.y,d.x); g=empty((x0,y0,0),a,site)
    for i in range(round(l/.5)+1): box((.05,th*.8,h),(min(l,i*.5),0,0),STEEL,parent=g,origin='b',bev=0)
    add(g,'growz',t,.5,F+7,'clank',.3)
    p=box((l,th,h),(x0,y0,0),PAINT,a,site,origin='l',bev=.005); add(p,'growx',t+1.0,1.1,None,'saw',.3)
    c=box((l+.1,th+.05,.05),(x0,y0,h),CAP,a,site,origin='l',bev=.005); add(c,'growx',t+2.0,.6)
gyp(8.85,5.75,9.98,5.75,2.45,F+.5); gyp(8.85,3.9,9.98,3.9,1.82,F+1.1)
GLM=mat('glm','#cfe9f7',kind='glass'); next(x for x in GLM.node_tree.nodes if x.type=='MIX_SHADER').inputs[0].default_value=.09
FROST=mat('frost','#ffffff',kind='glass'); _n=FROST.node_tree; _d=_n.nodes.new('ShaderNodeBsdfDiffuse'); _d.inputs[0].default_value=srgb('#eef6fb'); _m=next(x for x in _n.nodes if x.type=='MIX_SHADER'); _m.inputs[0].default_value=.38; _n.links.new(_d.outputs[0],_m.inputs[2])
def glassside(x0,y0,x1,y1,h,t,door=None):
    d=Vector((x1-x0,y1-y0,0)); l=d.length; g=empty((x0,y0,0),math.atan2(d.y,d.x),site); n=max(1,round(l/.95))
    for i in range(n+1): box((.06,.08,h),(l*i/n,0,0),CAP,parent=g,origin='b',bev=0)
    for z in(0,h-.08): box((l,.09,.08),(0,0,z),CAP,parent=g,origin='l',bev=0)
    box((l,.015,h-.1),(0,0,.05),GLM,parent=g,origin='l',bev=0)
    for z,q in((.42,.2),(.68,.03)): box((l,.02,q),(0,0,z),FROST,parent=g,origin='l',bev=0)
    if door is not None:
        w_=l/n; x=door*w_; box((w_-.06,.03,.05),(x+.03,.0,2.08),CAP,parent=g,origin='l',bev=0)
        for sd in(-1,1): cyl(.018,.75,(x+w_-.14,sd*.06,.72),STEEL,parent=g,seg=10); [cyl(.011,.06,(x+w_-.14,0,z),STEEL,(sd*-R2,0,0),g,seg=8) for z in(.8,1.38)]
    add(g,'growz',t,.9,None,'glass',.5)
glassside(6.55,4.1,6.55,6.98,2.45,F+1.5,0); glassside(6.55,4.1,8.85,4.1,2.45,F+2.0); glassside(8.85,4.1,8.85,6.98,2.45,F+2.4)
lid=empty((7.7,5.54,2.45),0,site); [box((.05,2.9,.06),(x,0,0),CAP,parent=lid,bev=0) for x in(-.4,.4)]; add(lid,'pop',F+2.8,.5,None,'glass',.4)
for a_ in((2.3,.03,.03,7.7,4.16),(2.3,.03,.03,7.7,6.92)): o=box(a_[:3],(a_[3],a_[4],2.36),LED,parent=site,bev=0); add(o,'pop',F+12.4,.4)
for x_ in(6.62,8.78): o=box((.03,2.75,.03),(x_,5.54,2.36),LED,parent=site,bev=0); add(o,'pop',F+12.4,.4)
o=text('Meeting Room',(7.7,4.04,2.12),.27,NEON,parent=site,ext=.012); add(o,'pop',F+12.6,.5,None,'ding',.3)
# 2 plaster & paint 3-7.5
def panel(x,y,l,h,rot,t,d): 
    p=box((l,.06,h),(x,y,0),GYP,rot,site,origin='l',bev=0); add(p,'growx',t,d); q=box((l,.075,h),(x,y,0),PAINT,rot,site,origin='l',bev=0); add(q,'growx',t+1.5,d,None,'roller',.4)
panel(10,6.97,10,W,P,F+3.0,2.4); panel(.03,7,7,W,-R2,F+3.4,2.2); panel(9.97,0,7,W,R2,F+3.2,2.2)
for (sx,sy,sz),loc in(((10.6,.32,.09),(5,7.1,W)),((.32,7.3,.09),(-.1,3.5,W)),((.32,7.3,.09),(10.1,3.5,W))): add(box((sx,sy,sz),loc,CAP,parent=site,origin='b'),'pop',F+6.6,.5,None,'thud',.3); 
J=crew((0,0,0),R2,None,F+2.8,F+8.2); walk(J,[(F+2.8,9.2,6.2),(F+7,2.2,6.2)]); 
def jr(t,J=J):
    if F+2.8<t<F+8.2: J['root'].rotation_euler.z=R2
FUNCS.append(jr); work(J,'roll',F+2.8,F+8.2)
rol=empty((.05,0,-.26),0,J['eR']); cyl(.012,.7,(0,0,0),STEEL,(P,0,0),rol,seg=6); cyl(.05,.3,(0,.15,-.72),PAINT,(R2,0,0),rol)
J=crew((0,0,0),P,None,F+3,F+8.2,skin=3); walk(J,[(F+3,.9,6.3),(F+7,.9,1.2)]); FUNCS.append(lambda t,J=J: setattr(J['root'].rotation_euler,'z',P) if F+3<t<F+8.2 else None); work(J,'roll',F+3,F+8.2,.6)
for i,(x,y) in enumerate([(3,5.3),(3.4,5.5),(1.8,4.4)]): g=empty((x,y,0),0,site); cyl(.13,.27,(0,0,0),[YEL,WHITE,NAVY][i],parent=g,r2=.15); cyl(.135,.005,(0,0,.27),PAINT,parent=g); add(g,'drop',F+2.6+.1*i,.4,F+8,'pop',.3)
# 3 tiles 7-10.5
n=0; TS=.625
for i in range(16):
    for j in range(11):
        w=TS-.007; x=(i+.5)*TS; y=(j+.5)*7/11; o=box((w,7/11-.007,.1),(x,y,0),TILE[(i*7+j*3)%3],parent=site,origin='b',bev=.004)
        add(o,'pop',F+7.4+.095*(i+j*.55)+.02*((i*j)%3),.32,None,'tile' if (i+j)%4==0 else None,.35); n+=1
crew((6.6,2.2,.05),0,'down',F+7.4,F+10.2); crew((3.2,4.6,.05),.4,'down',F+7.2,F+9.4,.5,skin=1)
alive(box((10,7,.09),(5,3.5,0),mat('grout','#a8957c',.9),parent=site,origin='b',bev=0),F+10.6,END)
# 4 feature wall, wood cladding 9.5-12
fw=empty((4.55,6.9,Z),0,site); box((3.3,.05,2.45),(0,0,0),CREAM,parent=fw,origin='b'); 
for a in((3.42,.03,.03,0,2.47),(.03,.03,2.5,-1.7,1.23),(.03,.03,2.5,1.7,1.23)): box(a[:3],(a[3],-.02,a[4]),LED,parent=fw,bev=0)
add(fw,'growz',F+9.6,.7,None,'whoosh',.3)
for s in(-1,1):
    for i in range(7): o=box((.05,.07,2.5),(4.55+s*(1.83+.11*i),6.87,Z),WOODD,parent=site,origin='b',bev=0); add(o,'growz',F+9.9+.07*i,.4,None,'tick',.25)
o,pg=book_logo((4.55,6.84,1.72),.7,LOGOB,LOGON,site,.04); add(o,'pop',F+10.2,.5,None,'ding',.4)
o=text('Riwaq Café',(4.55,6.82,1.4),.46,LOGON,parent=site); add(o,'pop',F+10.4,.5); o=text('Study · Work · Connect',(4.55,6.82,1.03),.21,LOGOB,font='pop5i',parent=site); add(o,'pop',F+10.6,.5)
# ceiling comes down, hides MEP, then is cut away for the view
ceil=empty((0,0,0),0,site); alive(ceil,F+11.0,F+13.6)
def cf(t): ceil.location=(0,0,path([(F+11.0,7,0),(F+12.1,0,0),(F+12.5,0,0),(F+13.6,8,0)],t).x)
FUNCS.append(cf); SFX.append((F+11.1,'whoosh',.4)); SFX.append((F+12.05,'thud',.7))
for i in range(4):
    box((2.46,6.9,.08),(1.27+2.49*i,3.5,W-.32),GYP,parent=ceil)
    for y in(1.2,3.5,5.8): cyl(.09,.02,(1.27+2.49*i,y,W-.38),LEDW,parent=ceil)
# facade lower: cladding, glass, door
for x0,x1 in((0,3.9),(6.1,10)):
    o=box((x1-x0+.02,.06,CUT+.02),((x0+x1)/2,-.22,0),DARK,parent=site,origin='b'); add(o,'growz',F+12.8,.5,None,'thud',.3); gl=empty((0,0,0),0,site); box((x1-x0-.4,.02,.6),((x0+x1)/2,-.1,CUT),GLASS,parent=gl,origin='b',bev=0); box((x1-x0-.3,.07,.05),((x0+x1)/2,-.1,CUT+.56),CAP,parent=gl,origin='b',bev=0); add(gl,'growz',F+13.2,.5,None,'glass',.4)
for x in(3.9,6.1): add(box((.44,.36,1.02),(x,-.1,0),WOODD,parent=site,origin='b'),'growz',F+12.9,.5); add(box((.48,.4,.05),(x,-.1,1.02),CAP,parent=site,origin='b'),'pop',F+13.3,.3)
doors=[]
for s in(-1,1):
    h=empty((5+s*.92,-.1,.02),0,site); box((.88,.02,2.05),(-s*.45,0,0),GLASS,parent=h,origin='b',bev=0)
    for x in(-.03,-.87): box((.05,.06,2.1),(s*x,0,0),CAP,parent=h,origin='b',bev=0)
    for z in(0,2.05): box((.88,.06,.06),(-s*.45,0,z),CAP,parent=h,origin='b',bev=0)
    cyl(.012,.5,(-s*.78,-.06,.85),STEEL,parent=h,seg=8); add(h,'pop',F+13.4,.5,None,'glass',.4); doors.append((h,s))
def df(t):
    o=0
    for a,b in((t_['soft']+1,t_['soft']+8),(t_['launch']+3.6,t_['hero']+30)): 
        if a-1<t<b+1: o=max(o,ease((t-a)/.8)*(1-ease((t-b)/.8)))
    for h,s in doors: h.rotation_euler=(0,0,s*1.35*-o*-1 if s>0 else -1.35*-o*-1)
FUNCS.append(df)
wd=empty((9.38,5.67,Z),-R2,site); box((.06,.85,2.05),(0,0,0),DARK,parent=wd,origin='b'); picture(.5,.5,(.05,0,1.5),img_mat('wcsign','wc.png',.8),(R2,0,R2),wd); ball(.03,(.05,-.32,1),STEEL,wd,seg=10); add(wd,'pop',F+12.4,.5)
props.PS[0]=.8
# ================= B4/B5 furniture =================
U=t_['furn']
tr=truck((0,0,-.24),site); alive(tr,U,U+5.2); FUNCS.append(lambda t: setattr(tr,'location',path([(U-.1,-13,-3.9,-.24),(U+1.6,3.6,-3.9,-.24),(U+3.4,3.6,-3.9,-.24),(U+5.2,22,-3.9,-.24)],t)) if U-.2<t<U+5.4 else None); SFX+=[(U,'truck',.6),(U+3.4,'truck',.5)]
for i,(x,y,z,s) in enumerate([(3.3,-1.7,-.09,.75),(4.1,-1.6,-.09,.6),(3.7,-1.65,.44,.55),(6.6,-1.6,-.09,.7),(7.3,-1.5,-.09,.5),(6.8,-1.6,.40,.5)]): add(carton((x,y,z),s,.2*i,site),'drop',U+1.7+.18*i,.5,U+6.4+.15*i,'thud',.35)
for i,(x,y) in enumerate([(2.4,-2.2),(5.4,-2.0),(7.9,-2.2)]): J=crew((x,y,-.09),.6*i,'front',U+1.4,U+6.2,i,skin=i)
C=U+4.4   # cascade start
def fur(o,dt,snd='thud',g=.4,mode='drop',z=None): o=zput(o) if z is None else (setattr(o,'parent',ZR[z]) or o); add(o,mode,C+dt,.5,None,snd,g)
for i in range(4): fur(booth((.08,2.75+1.0*i,Z),site),.0+.22*i); fur(officechair((1.35,2.72+1.0*i,Z),P+.25*(-1)**i,site),.3+.22*i,'pop')
def sign(w,h,loc,file,t,rot=(R2,0,0),m=DARK):
    g=empty(loc,rot,site); g=(setattr(g,'parent',ZR['relax']) or g) if file=='relax' else g; box((w,h,.05),(0,0,-.03),m,parent=g); picture(w*.98,h*.96,(0,0,.002),img_mat(file,file+'.png',1.1),(0,0,0),g); add(g,'pop',t,.45,None,'switch',.4)
gyp2=box((1.7,.08,2.3),(1.0,6.75,Z),PAINT,parent=site,origin='b')
add(gyp2,'pop',C+.1,.4); sign(1.6,.55,(1.0,6.69,1.95),'silent',C+.8)
part=box((2.3,.09,1.55),(1.35,3.08,Z),WOODD,parent=site,origin='b'); fur(part,1.0,z='relax'); sign(1.7,.62,(1.35,3.02,1.28),'relax',C+1.5,m=WOODD)
fur(box((4.5,3.1,.02),(2.3,1.6,Z),WOOD,parent=site,origin='b'),1.0,None,mode='pop',z='relax'); fur(box((3.0,2.1,.015),(2.15,1.3,Z+.02),RUG,parent=site,origin='b'),1.15,None,mode='pop',z='relax')
fur(sofa((1.95,2.55,Z+.02),0,site),1.3,'thud',.6,z='relax'); fur(sofa((3.98,1.38,Z+.02),-R2,site),1.5,'thud',.6,z='relax')
g=roundtable((2.3,1.2,Z+.02),.5,.36,site); plant((.1,.1,.4),.42,g,2); cup((-.2,-.15,.41),g); cup((.28,-.12,.41),g); box((.2,.15,.04),(.02,-.28,.4),NAVY,.3,g); fur(g,1.7,z='relax')
bb=ball(.42,(.9,.6,Z+.24),YEL,site,(1,1,.68)); fur(bb,1.85,'pop',z='relax')
bs=empty((.14,1.1,Z),0,site); box((.26,1.5,1.7),(0,0,0),WOOD,parent=bs,origin='b')
BK=[NAVY,YEL,mat('bk1','#b8453c',.7),mat('bk2','#3c8a72',.7),WHITE]
def books(par,x,y,z,n,seed,axis='y',h=.2):
    r=random.Random(seed); d=0
    for i in range(n):
        w=r.uniform(.022,.045); hh=h*r.uniform(.75,1.1); box((.13,w,hh) if axis=='y' else (w,.13,hh),(x,y+d+w/2,z) if axis=='y' else (x+d+w/2,y,z),BK[r.randrange(5)],parent=par,origin='b',bev=0); d+=w+.003
for z in(.15,.55,.95,1.35): box((.05,1.38,.33),(.12,0,z),CREAM,parent=bs,origin='b',bev=0); box((.02,1.38,.015),(.145,0,z+.32),LED,parent=bs,bev=0); books(bs,.15,-.65,z,14,int(z*20)); books(bs,.15,.15,z,10,int(z*31))
fur(bs,1.9,z='relax')
# communal table
fur(box((4.0,2.0,.015),(4.75,4.95,Z),RUG,parent=site,origin='b'),2.0,None,mode='pop'); g=longtable((4.6,4.95,Z),3.1,.85,site)
box((.34,.12,.07),(0,0,.76),BLACK,parent=g,origin='b'); [plant((x,0,.76),.4,g,i) for i,x in enumerate((-.9,-.5,.5,.9))]; [laptop((x,y,.77),r,g) for x,y,r in((-1.1,-.22,-R2),(.75,.22,R2))]; fur(g,2.1,'thud',.6)
for i in range(4): fur(simplechair((3.4+.8*i,4.22,Z),R2,[NAVY,YEL][i%2],site),2.3+.09*i,'pop',.3)
for i in range(4): fur(simplechair((3.4+.8*i,5.68,Z),-R2,[YEL,NAVY][i%2],site),2.6+.09*i,'pop',.3)
bn=empty((4.55,6.62,Z),0,site); box((3.1,.45,.38),(0,0,0),WOOD,parent=bn,origin='b'); box((3.0,.44,.1),(0,0,.38),NAVY,parent=bn,origin='b',bev=.04); box((3.0,.1,.32),(0,.18,.48),NAVY,parent=bn,origin='b',bev=.04); fur(bn,2.4)
for k,(x,y) in enumerate([(3.75,2.75),(5.95,2.75)]):
    g=roundtable((x,y,Z),parent=site); plant((.05,.08,.765),.45,g,7+k); cup((-.2,-.15,.77),g); fur(g,3.0+.2*k)
    for i in ((0,1,3) if k==0 else (1,2,3)): a=.6+R2*i; fur(tubchair((x+.82*math.cos(a),y+.82*math.sin(a),Z),a+P,[NAVY,YEL][(i+k)%2],site),3.2+.2*k+.08*i,'pop',.3)
# meeting room
g=longtable((7.7,5.3,Z),1.5,.8,site,R2); plant((0,0,.76),.45,g,9); fur(g,3.7)
for i,(x,y,r) in enumerate([(7.05,4.95,0),(7.05,5.65,0),(8.35,4.95,P),(8.35,5.65,P)]): fur(simplechair((x,y,Z),r,NAVY,site),3.9+.08*i,'pop',.3)
for i,(x,y,s) in enumerate([(2.45,6.55,1.2),(6.2,6.5,1.2),(2.85,6.35,.95),(8.45,6.6,1.15),(3.72,.42,.9),(.35,2.75,.9)]): fur(plant((x,y,Z),s,site,i),4.3+.13*i,'pop',.35,z='none')
for x in(4.35-.35,6.0): fur(plant((x,-.62,-.09),1.25,site,int(x)),5.4,'pop')
# acoustic treatment of the silent zone: felt panels on the wall + glazed screen
FELT=[mat('felt%d'%i,c,.98,noise=d,scale=60) for i,(c,d) in enumerate([('#1f4a94','#183c7a'),('#e9b23a','#d69f28'),('#c9d2df','#b7c2d2')])]
for i in range(6):
    for j in range(2): o=box((.06,.46,.36),(.08,3.78+.5*i,Z+1.62+.4*j),FELT[(i+2*j)%3],parent=site,origin='b',bev=.02); fur(o,.5+.06*i+.1*j,'pop',.25,mode='pop',z='none')
ANIM_N=len(ANIM); glassside(1.86,3.72,1.86,6.68,2.0,C+.9)
o=text('Quiet, please',(1.9,5.2,Z+1.55),.2,NAVY,(R2,0,R2),ext=.006,parent=site); fur(o,1.6,None,mode='pop',z='none')
# window bar: four extra seats in dead space
wb=empty((8.05,.3,Z),0,site); box((2.9,.36,.05),(0,0,.82),WOOD,parent=wb,origin='b'); [box((.05,.3,.82),(x,0,0),CAP,parent=wb,origin='b') for x in(-1.4,0,1.4)]; laptop((-.4,0,.87),R2,wb); cup((.35,0,.875),wb); plant((1.2,0,.87),.4,wb,41); fur(wb,3.5,'thud',.5,z='none')
for i in range(4):
    g=empty((6.95+.72*i,.72,Z),0,site); cyl(.16,.025,(0,0,0),BLACK,parent=g,seg=24); cyl(.022,.55,(0,0,0),BLACK,parent=g); cyl(.17,.09,(0,0,.54),[NAVY,YEL][i%2],parent=g,r2=.18,seg=28); fur(g,3.7+.08*i,'pop',.3,z='none')
mt=empty((5,-.75,-.085),0,site); box((1.6,.8,.02),(0,0,0),BLACK,parent=mt,origin='b'); text('Welcome',(0,0,.025),.32,GOLD,(0,0,0),'pac',.002,mt); fur(mt,5.6,'pop')
crew((6.3,4.5,Z),2.9,'clip',U+6.2,t_['equip'],hat=HATW,vest=False,shirt=NAVY,pants=SUIT)
crew((2.3,3.4,Z),-.6,'front',U+6.5,t_['equip'],skin=1); crew((6.4,1.6,Z),1.2,'front',U+6.9,t_['equip'],skin=3)
# ================= C1 equipment =================
K=t_['equip']
def eq(o,dt,s='thud',g=.5,mode='drop'): zput(o); add(o,mode,K+dt,.55,None,s,g)
ct=empty((8.25,2.05,Z),0,site); box((2.7,.62,.98),(0,0,0),WOOD,parent=ct,origin='b'); box((2.8,.72,.07),(0,0,.98),MARBLE,parent=ct,origin='b'); box((.09,.68,1.0),(-1.36,0,0),MARBLE,parent=ct,origin='b'); box((2.7,.03,.02),(0,-.33,.05),LED,parent=ct,bev=0); box((2.7,.03,.02),(0,-.335,.96),LED,parent=ct,bev=0); text('Café',(-.25,-.34,.53),.42,NEON,font='pac',parent=ct,ext=.02); cup((.55,-.36,.43),ct,NEON,1.9); eq(ct,.3,'thud',.9)
bc=empty((8.4,3.62,Z),0,site); box((2.8,.42,.9),(0,0,0),WOODD,parent=bc,origin='b'); box((2.84,.46,.05),(0,0,.9),MARBLE,parent=bc,origin='b'); eq(bc,.7)
es=espresso((8.62,3.6,Z+.95),site); eq(es,1.6,'clank',.6)
for i,x in enumerate((9.2,9.42)): eq(grinder((x,3.62,Z+.95),site,INOX if i==0 else None),2.1+.2*i,'clank',.4)
eq(barsink((7.88,3.6,Z+.955),site),1.9,'clank',.4); eq(knockbox((8.09,3.5,Z+.95),site),2.3,'tick',.4)
fr=fridge((7.35,3.62,Z),site); eq(fr,2.6,'thud',.7)
ps=possys((7.5,2.05,Z+1.05),site); eq(ps,5.05,'beep',.5)
qr=empty((7.1,1.9,Z+1.05),0,site); box((.17,.05,.22),(0,0,0),WOOD,parent=qr,origin='b'); picture(.15,.19,(0,-.03,.11),img_mat('qr','qr.png',.4),parent=qr); eq(qr,5.35,'beep',.4)
dc=empty((8.95,2.0,Z+1.05),0,site); box((1.15,.5,.04),(0,0,0),BLACK,parent=dc,origin='b'); box((1.15,.5,.45),(0,0,.03),GLASS,parent=dc,origin='b',bev=0); box((1.12,.42,.012),(0,0,.24),GLASS,parent=dc); box((1.17,.52,.03),(0,0,.47),BLACK,parent=dc,origin='b'); box((1.1,.02,.015),(0,-.2,.455),LED,parent=dc,bev=0); [box((.03,.03,.45),(x,y,.03),BLACK,parent=dc,origin='b',bev=0) for x in(-.57,0,.57) for y in(-.24,.24)]; eq(dc,4.75,'glass',.6)
sh=empty((8.7,3.82,Z+1.42),0,site); box((2.1,.1,.6),(0,0,0),CREAM,parent=sh,origin='b')
for z in(0,.56): box((2.2,.26,.05),(0,-.05,z),WOOD,parent=sh,origin='b')
for x in(-1.08,1.08): box((.05,.26,.6),(x,-.05,0),WOOD,parent=sh,origin='b')
box((2.05,.02,.015),(0,-.1,.55),LED,parent=sh,bev=0); eq(sh,1.2)
for i,x in enumerate((8.35,9.15)): g=empty((x,1.15,Z),0,site); cyl(.2,.03,(0,0,0),BLACK,parent=g,seg=24); cyl(.028,.68,(0,0,0),BLACK,parent=g); cyl(.15,.015,(0,0,.28),STEEL,parent=g,seg=24); cyl(.21,.1,(0,0,.66),YEL,parent=g,r2=.23,seg=28); o=tubchair((0,0,.44),R2,YEL,g); o.scale=(.75,.75,.75); [setattr(c,'hide_render',True) for c in o.children]; eq(g,4.2+.15*i,'pop'); box((.42,.07,.2),(0,-.19,.76),YEL,parent=g,origin='b',bev=.03)
sign(1.25,1.0,(7.7,6.88,1.62),'meeting',K+5.0); sign(1.15,1.0,(9.88,3.0,1.6),'menu',K+4.0,(R2,0,-R2))
rt=empty((2.75,6.8,2.15),0,site); box((.3,.08,.2),(0,0,0),WHITE,parent=rt,bev=.03); [cyl(.008,.22,(x,0,.08),WHITE,parent=rt,seg=6) for x in(-.11,.11)]; eq(rt,5.4,'beep',.5,'pop')
WIFI=mat('wifi','#4ad0ff',emit=6)
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=.3+.24*i,minor_radius=.014,major_segments=40,minor_segments=6); o=bpy.context.object; o.data.materials.append(WIFI); o.parent=site; o.location=(2.75,6.5,2.15+.0); o.rotation_euler=(R2,0,0); add(o,'pop',K+5.7+.25*i,.4,K+8.4)
pr=empty((9.55,4.35,Z),0,site); box((.6,.5,.7),(0,0,0),WOOD,parent=pr,origin='b'); box((.45,.38,.25),(0,0,.7),WHITE,parent=pr,origin='b',bev=.03); eq(pr,4.7)
for i,x in enumerate((7.4,8.3,9.2)): g=empty((x,2.0,2.62),0,site); cyl(.006,.5,(0,0,-.35),BLACK,parent=g,seg=6); cyl(.13,.16,(0,0,-.5),BLACK,parent=g,r2=.03); ball(.05,(0,0,-.5),bulb,g,seg=10); eq(g,4.4+.12*i,'switch',.4,'pop')
g=empty((9.72,5.05,Z),0,site); box((.45,.9,.8),(0,0,0),WOOD,parent=g,origin='b'); box((.47,.92,.04),(0,0,.8),MARBLE,parent=g,origin='b'); cyl(.1,.1,(0,0,.84),WHITE,parent=g,r2=.19,seg=28); cyl(.015,.25,(.16,0,.84),STEEL,parent=g); eq(g,3.6)
crew((9.75,2.8,Z),2.2,'front',K+1.0,K+8.9,skin=2,vest=False,shirt=GRN,hat=HATW); crew((7.98,2.95,Z),-R2,'type',K+4.7,K+8.9,.4,skin=0,hat=None,vest=False,shirt=SUIT,hair=1)
# ================= C4 stock + D4 training =================
M_=t_['stock']
def st(o,dt,s='pop',g=.35,mode='pop'): zput(o); add(o,mode,M_+dt,.4,None,s,g)
for i,(x,y,s) in enumerate([(6.9,.9,.5),(7.35,.85,.42),(7.0,.9,.36)]): add(carton((x,y,Z+(.35 if i==2 else 0)),s,.3*i,ZR['cafe']),'drop',M_+.3+.15*i,.45,M_+6.8,'thud',.4)
for i in range(4): add(coffeebag((6.95+.27*i,.42,Z),.15*(-1)**i,ZR['cafe'],[MATB,SLEEVE,KRAFT,MATB][i]),'drop',M_+.8+.12*i,.4,M_+6.8,'thud',.3)
add(milkcrate((7.95,.95,Z),.1,ZR['cafe']),'drop',M_+.6,.45,M_+6.8,'thud',.35)
for i in range(16):
    st(pastry((0,2)[i%8//4] if i<8 else (1,3)[i%8//4],site,(8.95-.48+.137*(i%8)+(.02 if i%8>3 else 0),1.98,Z+(1.095 if i<8 else 1.297))),1.4+.07*i,'tick',.3)
for i in range(6): st(cup((7.75+.13*i,3.76,Z+1.48),site,None,.9),2.4+.08*i,'tick',.3)
bk=empty((8.65,3.74,Z+1.47),0,site); books(bk,0,0,0,9,5,'x',.24); st(bk,3.0); [st(plant((9.12+.17*i,3.76,Z+1.47),.32,site,20+i),3.1+.1*i) for i in range(4)]
for i,c_ in enumerate((ORG,COFFEE,RED,LEAF)): st(syrup((9.62+.0*i,3.5+.075*i,Z+.95),site,mat('sy%d'%i,['#e08a1e','#5a2e18','#b3212d','#3f8a3c'][i],.12)),3.4+.08*i)
for i in range(3): st(cupstack((9.02+.0*i,3.5+.09*i,Z+.95) if i<0 else (7.72+.1*i,2.28,Z+1.05),site,6+i),3.5+.1*i)
g=plant((7.05,2.2,Z+1.05),.7,site,33); st(g,3.7)
AP=mat('apron','#1b335f',.8)
bar=person((8.35,2.85,Z),-R2,WHITE,SUIT,1,0,apron=AP); rec=person((7.45,2.8,Z),-R2,YEL,SUIT,2,1,longhair=True); cln=person((6.75,1.25,Z),.5,GRN,SUIT,3,2)
for q_ in (bar,rec): q_['root'].scale=(1,)*3
for i,J in enumerate((bar,rec,cln)): J['root'].parent=site if J is cln else ZR['cafe']; add(J['root'],'pop',M_+3.6+.3*i,.45,None if i<2 else t_['launch'],'pop',.5)
work(bar,'front',M_+4,t_['launch']+4,0,3.5); work(bar,'front',t_['hero'],END,0,3); work(rec,'type',M_+4,t_['launch'],.5); work(rec,'type',t_['hero'],END,.5); work(cln,'clip',M_+4,t_['soft']+9,.3,3)
trn=person((9.45,2.85,Z),P+.4,PNK,JEAN,0,3); trn['root'].scale=(1,)*3; trn['root'].parent=ZR['cafe']; add(trn['root'],'pop',M_+3.4,.4,M_+5.4); work(trn,'talk',M_+3.4,t_['soft'])
# ================= E3 soft opening: guests =================
O=t_['soft']
def guest(loc,rot,sh,t,kind='talk',out=None,z=None,**k): J=person(loc,rot,sh,s=1,**k); J['root'].parent=site; J['root'].parent=ZR[z] if z else zput(J['root']).parent; add(J['root'],'pop',t,.4,out,'pop',.25); work(J,kind,t,END,loc[0]+loc[1],2.5 if kind in('talk',) else 4); return J
sz=Z
g1=[((3.75+.72*math.cos(a),2.75+.72*math.sin(a),sz),a+P) for a in(.6,.6+R2,.6+3*R2)]; g2=[((5.95+.72*math.cos(a),2.75+.72*math.sin(a),sz),a+P) for a in(.6+R2,.6+P,.6+3*R2)]
cols=[PNK,BEI,GRN,TAN,WHITE,ORG and TAN]
for i,(l,r) in enumerate(g1+g2): guest(l,r,cols[i],O+.8+.35*i,['talk','sip','talk','talk','sip','talk'][i],sit=True,skin=i%4,hair=(i*3)%4,longhair=i%2==0)
for i in(0,1,3): guest((1.32,2.72+1.0*i,Z),P,[GRN,PNK,BEI][i%3],O+1.2+.4*i,'type',sit=True,skin=(i+1)%4,hair=i,longhair=i==1)
for i,(x,y,r) in enumerate([(3.4,4.32,R2),(5.8,5.58,-R2),(5.0,4.32,R2),(4.2,5.58,-R2)]): guest((x,y,Z),r,[TAN,WHITE,PNK,GRN][i],O+2+.3*i,'type',sit=True,skin=i,hair=3-i,longhair=i%2==1)
for i,(x,y,r) in enumerate([(7.13,4.95,0),(8.27,5.65,P),(7.13,5.65,0)]): guest((x,y,Z),r,[SUIT,BEI,WHITE][i],O+3+.3*i,'talk',sit=True,skin=i,hair=i)
guest((3.95,1.75,Z+.03),P,TAN,O+4.0,'talk',z='relax',sit=True,skin=1,hair=2)
for i_g,(x_g,c_g) in enumerate(((7.67,GRN),(9.11,PNK))): J_=person((x_g,.72,Z+.14),-R2,c_g,sit=True,skin=i_g+1,hair=i_g,longhair=i_g==1); J_['root'].parent=site; add(J_['root'],'pop',O+2.6+.4*i_g,.4,None,'pop',.25); work(J_,'type' if i_g==0 else 'sip',O+2.6,END,i_g,3)
guest((1.45,2.5,Z+.03),-R2,PNK,O+3.6,'sip',z='relax',sit=True,skin=2,hair=1,longhair=True)
w1=person((0,0,0),0,GRN,JEAN,0,1); w2=person((0,0,0),0,PNK,SUIT,2,0,longhair=True)
for i,J in enumerate((w1,w2)):
    J['root'].parent=site; alive(J['root'],O,t_['launch']); walk(J,[(O+.8+.9*i,4.6+.8*i,-3.2),(O+3.6+.9*i,5.0,.6),(O+6.2+.9*i,7.5+.6*i,1.2)],.04)
# ================= E4 launch: ribbon, crowd, confetti =================
L_=t_['launch']; crowd=[]
rb=mat('ribbon','#d8232f',.45)
rl=empty((4.0,-1.35,.95),0,site); box((1.0,.02,.11),(0,0,0),rb,parent=rl,origin='l',bev=0); rr_=empty((6.0,-1.35,.95),P,site); box((1.0,.02,.11),(0,0,0),rb,parent=rr_,origin='l',bev=0); alive(rl,L_,L_+5); alive(rr_,L_,L_+5)
bow=empty((5,-1.4,1.0),0,site); [ball(.11,(s*.12,0,.03),rb,bow,(1.2,.4,.7),seg=12) for s in(-1,1)]; ball(.05,(0,-.02,.03),rb,bow,seg=10); alive(bow,L_,L_+3.1)
for x in(4.0,6.0): g=empty((x,-1.35,-.09),0,site); cyl(.14,.03,(0,0,0),GOLD,parent=g); cyl(.025,1.1,(0,0,0),GOLD,parent=g); ball(.05,(0,0,1.13),GOLD,g,seg=12); alive(g,L_,t_['hero'])
def rib(t): a=1.5*ease((t-L_-3.0)/.6); rl.rotation_euler=(0,a,0); rr_.rotation_euler=(0,a,P)
FUNCS.append(rib); SFX+=[(L_+2.95,'snip',.9),(L_+3.05,'cheer',.9),(L_+3.1,'burst',.8),(L_+3.7,'burst',.6)]
for i,(x,y,r,sh,k) in enumerate([(5.0,-1.75,R2,NAVY,'front'),(3.3,-1.7,.5,YEL,'clap'),(6.8,-1.7,2.6,GRN,'clap'),(2.4,-1.3,.1,PNK,'wave'),(7.7,-1.35,3.0,BEI,'clap'),(1.4,-1.9,.3,TAN,'clap'),(8.7,-1.9,2.8,WHITE,'wave'),(2.0,-2.4,.7,SUIT,'clap'),(8.0,-2.5,2.4,PNK,'clap')]):
    J=person((x,y,-.09),r,sh,[SUIT,JEAN][i%2],i%4,(i*2)%4,longhair=i%3==1,apron=AP if i==1 else None); J['root'].parent=site; alive(J['root'],L_,t_['hero']+1.4); work(J,k,L_ if k=='front' else L_+3,END,i*.7,9)
    if i==0: sc_=empty((.02,0,-.28),0,J['eR']); [box((.02,.012,.22),(s*.03,0,-.1),GOLD,(0,s*.25,0),sc_) for s in(-1,1)]
rc=random.Random(8); CF=[mat('cf%d'%i,c,.5,emit=.5) for i,c in enumerate(['#f4b41f','#1f66d0','#e8384f','#ffffff','#34b36b'])]; conf=[]
for i in range(170):
    o=box((.055,.085,.006),(0,0,0),CF[i%5],parent=site,bev=0); s=-1 if i%2 else 1; conf.append((o,5+s*rc.uniform(1.5,3.2),rc.uniform(-2.4,-1.1),s,rc.uniform(-1.6,.5),rc.uniform(4.5,7.5),rc.uniform(-.7,.5),rc.random()*9,rc.choice((0,.65)))); alive(o,L_+3.05,t_['hero']+1.5)
def cnf(t):
    if not L_+3<t<t_['hero']+2: return
    for o,x,y,s,vx,vz,vy,ph,dl in conf:
        d=max(0,t-L_-3.08-dl); z=.3+vz*d-2.2*d*d if d<vz/4.4 else .3+vz*vz/8.8-1.05*(d-vz/4.4); z=max(-.07,z)
        e=1-math.exp(-1.3*d); o.location=(x-s*(-vx)*e*1.6+.15*math.sin(t*3+ph),y+vy*e,z); 
        if z>-.06:o.rotation_euler=(t*5+ph,t*4+ph*2,ph)
FUNCS.append(cnf)
BALC=[NAVY,YEL,WHITE]
for sx in(3.55,6.45):
    for i in range(9): a=i*2.4; r=.16; o=ball(.15,(sx+.2*math.cos(a),-.5+.16*math.sin(a),.2+.24*i),BALC[i%3],site,(1,1,1.12),seg=16); alive(o,L_,t_['hero']+1.2)

# ================= idea desk (separate set at x=100) =================
idea=empty((100,0,0),0,None,'idea'); alive(idea,0,t_['mind']+.3)
box((9,6,.15),(0,.6,-.08),WOODD,parent=idea); BP=mat('bp','#143a74',.8,noise='#184384',scale=3); box((4.2,3.1,.012),(0,0,.0),BP,parent=idea,bev=0)
GL=mat('gridl','#3f6fb3',.8); [box((.006,3.1,.002),(-2.1+.3*i,0,.007),GL,parent=idea,bev=0) for i in range(1,14)]; [box((4.2,.006,.002),(0,-1.55+.3*i,.007),GL,parent=idea,bev=0) for i in range(1,11)]
LN=mat('line','#d9efff',emit=2.2); LY=mat('liney','#ffcf5a',emit=3)
k=.34; pl=lambda x,y:((x-5)*k,(y-3.5)*k,.02)
def dl(a,b,t,d,m=LN,w=.012): pipe([pl(*a),pl(*b)],w,m,t,t+d,None,idea,False)
q=[((0,0),(3.9,0)),((6.1,0),(10,0)),((10,0),(10,7)),((10,7),(0,7)),((0,7),(0,0)),((6.55,4.1),(6.55,7)),((6.55,4.1),(8.85,4.1)),((8.85,3.9),(8.85,7)),((7,1.8),(9.7,1.8)),((7,2.35),(9.7,2.35)),((7,1.8),(7,2.35)),((3,4.5),(6.1,4.5)),((3,5.4),(6.1,5.4)),((3,4.5),(3,5.4)),((6.1,4.5),(6.1,5.4)),((.1,2),(1.9,2))]+[((0,3.25+i),(1,3.25+i)) for i in range(4)]
tt=2.4
for i,(a,b) in enumerate(q): l=math.dist(a,b); d=max(.12,l*.045); dl(a,b,tt,d,LN,.016 if i<5 else .01); SFX.append((tt,'pencil',.35)); tt+=d*.8
for x,y in((3.75,2.75),(5.95,2.75)):
    pts=[(x+.55*math.cos(a*P/8),y+.55*math.sin(a*P/8)) for a in range(17)]; pipe([pl(*p_) for p_ in pts],.009,LN,tt,tt+.35,None,idea,False); tt+=.25
# hologram: walls rise from the drawing
HOLO=mat('holo','#ffffff',kind='glass'); _n=HOLO.node_tree; _e=_n.nodes.new('ShaderNodeEmission'); _e.inputs[0].default_value=srgb('#3f9bff'); _e.inputs[1].default_value=1.1; _mx=next(x for x in _n.nodes if x.type=='MIX_SHADER'); _mx.inputs[0].default_value=.3; _n.links.new(_e.outputs[0],_mx.inputs[2])
EH=mat('eholo','#8fd4ff',emit=2.6)
hs=[(0,7,10,7),(0,0,0,7),(10,0,10,7),(6.55,4.1,6.55,7),(6.55,4.1,8.85,4.1),(8.85,3.9,8.85,7)]
for i,(x0,y0,x1,y1) in enumerate(hs):
    d=Vector((x1-x0,y1-y0)); a=math.atan2(d.y,d.x); o=box((d.length*k,.012,.5),pl(x0,y0),HOLO,a,idea,origin='l',bev=0); add(o,'growz',6.4+.1*i,1.2); g=empty(pl(x0,y0),a,idea); box((d.length*k,.016,.016),(0,0,.5),EH,parent=g,origin='l',bev=0)
    def hz(t,g=g,s=6.4+.1*i): g.location.z=0.02-.5*(1-ease((t-s)/1.2))
    add(g,'pop',6.4+.1*i,.2); 
    FUNCS.append(hz)
SFX.append((6.4,'rise',.6))
o=text('Riwaq Café',(0,-1.32,.03),.24,LY,(0,0,0),'pac',.004,idea); add(o,'pop',7.6,.5,None,'ding',.6)
# bulb
bl=empty((1.45,1.0,2.35),0,idea); BG=mat('bulbg','#fff6e0',kind='glass'); ball(.3,(0,0,0),BG,bl,(1,1,1.12),seg=28); cyl(.13,.18,(0,0,.27),STEEL,parent=bl,seg=20); cyl(.012,3,(0,0,.45),BLACK,parent=bl,seg=6); FIL=mat('fil','#ffd27a',emit=0.01)
for i in range(4): a=i*P/2; cyl(.012,.26,(.06*math.cos(a),.06*math.sin(a),-.1),FIL,(.25*math.sin(a),-.25*math.cos(a),0),bl,seg=8)
ball(.09,(0,0,0),FIL,bl,(1,1,1.4)); fb=next(n for n in FIL.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def flick(t): return 0 if t<1.0 else (.6 if t<1.08 else .05 if t<1.2 else .8 if t<1.28 else .1 if t<1.42 else 1)
SFX+=[(1.0,'switch',.8),(1.2,'switch',.6),(1.42,'spark',.7)]
pc=empty((0,0,0),0,idea); g=empty((0,0,0),(0,.5,.6),pc); cyl(.0,.12,(0,0,0),WOOD,parent=g,r2=.045,seg=6); cyl(.045,1.1,(0,0,.12),YEL,parent=g,seg=6); cyl(.045,.08,(0,0,1.22),PNK,parent=g,seg=12)
seg=[]; tt=2.4
for i,(a,b) in enumerate(q): d=max(.12,math.dist(a,b)*.045); seg.append((tt,tt+d*.8,a,b)); tt+=d*.8
def pcf(t):
    if t>10: return
    for a0,a1,a,b in seg:
        if t<a1: u=clamp((t-a0)/(a1-a0)); p=Vector(pl(*a)).lerp(Vector(pl(*b)),u); break
    else: p=Vector(pl(5,3.5)).lerp(Vector((3,-1.2,.1)),ease((t-tt)/.8))
    pc.location=p+Vector((0,0,.01))
FUNCS.append(pcf)
cup((-2.7,.9,0),idea,None,7); box((.9,1.25,.12),(2.75,.2,0),NAVY,.2,idea,origin='b'); box((.8,1.1,.1),(2.75,.2,.12),YEL,-.1,idea,origin='b'); plant((-3.0,-.7,0),1.3,idea,5)

# ================= logo set at x=200 =================
G=t_['logo']; logo=empty((200,0,0),0,None,'logo'); alive(logo,G,t_['end']+5)
FL=mat('lfloor','#0d1c3a',.12); box((60,60,.1),(0,10,-.05),FL,parent=logo,bev=0)
LG=mat('lg','#ffb52e',.3,emit=.55); LB=mat('lb','#2f78ee',.35,emit=.5); LWm=mat('lw','#ffffff',.35,emit=.45)
bkL,pages=book_logo((0,0,1.75),1.15,LB,LG,logo,.05)
for i,o in enumerate(pages): add(o,'pop',G+.5+.375*(i//2),.5,None)
name='Riwaq Café'; x=-2.33; wd_=[]
for i,ch in enumerate(name):
    if ch==' ': x+=.16; continue
    o=text(ch,(x,0,1.15),.82,LWm,parent=logo,ext=.07,align='LEFT'); w=max(v.co.x for v in o.data.vertices); add(o,'drop',G+2.0+.09*i,.5); x+=w+.045; wd_.append(o)
off=(x-.055-2.33)/2-0
for a in ANIM:
    if a[0] in wd_: a[5].x-= (x-2.33)/2 + 0.0
SL=[('Study.',-1.6,LG),('Work.',-.12,LG),('Connect.',1.5,LG)]
SLT=[G+3.5,G+4.25,G+5.0]
for (s,xx,m),tt in zip(SL,SLT): add(text(s,(xx,-.1,.42),.44,m,parent=logo,ext=.03),'pop',tt,.45)
ln=box((4.6,.03,.03),(-2.3,-.1,.76),LG,parent=logo,origin='l',bev=0); add(ln,'growx',G+3.0,.7)
for i in range(70):
    a=rc.random()*6.28; o=ball(rc.uniform(.008,.028),(0,0,0),LG if i%3 else LB,logo,seg=8); r_=rc.uniform(2.6,6); z=rc.uniform(.1,3.6); add(o,'pop',G+.3+rc.random()*2,.4)
    n_=len(ANIM)-1; ANIM[n_][5]=Vector((r_*math.cos(a),1.5+r_*math.sin(a)*.6,z))
    FUNCS.append(lambda t,o=o,p=ANIM[n_][5].copy(),h=a: setattr(o,'location',p+Vector((.2*math.sin(t*.7+h),0,.15*math.sin(t+h*3)))) if t>G else None)

# ================= camera =================
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); S.camera=co; cam.sensor_width=36
# (t, pos, target, lens) ; shots separated by list
def shot(a,b,*k): SHOTS.append((a,b,k))
SHOTS=[]
I=Vector((100,0,0)); V=lambda *a:Vector(a)
HERO=(V(5.05,-8.6,10.6),V(5.05,2.95,.35),34)
shot(0,10,(0,I+V(2.2,-1.5,2.25),I+V(1.42,.95,2.25),42),(1.8,I+V(2.4,-3.0,2.3),I+V(1.2,.8,2.0),40),(3.6,I+V(-.6,-3.6,3.3),I+V(0,-.05,.05),36),(6.4,I+V(-1.5,-4.6,3.3),I+V(0,0,.1),36),(10,I+V(1.0,-4.7,2.7),I+V(0,-.05,.2),36))
# every construction stage = establishing move + macro close-up (foreground objects give the parallax)
def cut(a,*segs):
    """segs: (dur, dof, key, key...) key=(local_t,pos,target,lens)"""
    for d,dof,*ks in segs:
        if isinstance(ks[0],str): n=ks.pop(0); ks=[(q[0],zmap(n,q[1]),zmap(n,q[2]),q[3]) for q in ks]
        shot(a,a+d,*[(a+k[0],V(*k[1]),V(*k[2]),k[3]) for k in ks]); DOF[len(SHOTS)-1]=dof; a+=d
DOF={}
cut(A,(3.2,0,(0,(-3.4,-9.6,1.7),(4.6,0,1.5),30),(3.2,(-1.2,-8.4,1.9),(5.0,0,1.5),31)),
      (2.8,4,(0,(3.5,-4.6,1.5),(5.6,-1.2,1.25),36),(2.8,(4.2,-4.1,1.45),(5.7,-1.2,1.3),38)),
      (6,0,(0,(3.4,-8.6,3.0),(5.1,0,1.6),30),(2.3,(4.2,-7.8,7.4),(5,2.8,.4),30),(6,(6.0,-5.6,8.0),(5,3.1,.1),30)))
cut(B,(4.4,0,(0,(9.4,-5.4,6.4),(5.2,3.0,1.1),32),(4.4,(6.6,-4.6,5.4),(4.8,3.3,1.5),33)),
      (2.5,3,(0,(.75,1.5,3.35),(3.5,3.55,2.3),27),(2.5,(1.5,1.5,3.2),(4.2,3.5,2.3),28)),
      (2.1,3,(0,(13.4,1.9,1.5),(10.6,4.9,.8),35),(2.1,(13.0,2.7,1.7),(10.5,5.0,1.0),35)))
cut(E_,(3.0,3,(0,(7.75,1.95,1.8),(9.95,3.05,1.5),29),(3.0,(8.4,2.45,1.72),(9.97,3.02,1.48),31)),
      (2.6,3,(0,(2.6,2.4,1.7),(.4,4.3,1.3),30),(2.6,(3.0,3.4,1.9),(.4,4.6,1.4),30)),
      (2.4,0,(0,(4.2,-4.6,5.6),(4.8,3.9,1.2),30),(2.4,(5.8,-5.0,5.8),(4.9,3.9,1.2),31)))
cut(Q,(3.4,2,(0,(3.9,1.95,1.95),(8.3,4.4,.5),29),(3.4,(4.9,2.2,1.85),(8.6,4.7,.6),30)),
      (2.2,3,(0,(7.5,4.4,1.7),(9.6,6.4,.75),32),(2.2,(7.9,4.5,1.6),(9.6,6.4,.8),34)),
      (2.4,3,(0,(6.6,.7,1.15),(8.2,3.4,.5),34),(2.4,(7.2,1.2,1.0),(8.3,3.5,.5),36)))
cut(F,(3.2,0,(0,(4.6,-1.8,5.2),(7.6,4.8,1.1),31),(3.2,(5.4,-1.2,4.4),(7.6,5.0,1.1),31)),
      (2.0,3,(0,(6.8,4.0,1.9),(5.7,6.8,1.5),30),(2.0,(5.6,3.7,1.8),(4.8,6.8,1.5),30)),
      (2.2,0,(0,(6.4,-5.0,6.2),(4.2,4.2,.9),31),(2.2,(5.4,-5.0,6.2),(4.2,4.0,.9),31)),
      (2.4,3,(0,(3.0,-1.7,1.9),(4.4,2.0,.1),30),(2.4,(5.4,-1.4,2.0),(6.2,2.6,.1),31)),
      (1.7,3,(0,(3.2,3.1,1.5),(4.4,6.9,1.5),30),(1.7,(4.0,2.9,1.6),(4.5,6.9,1.5),32)),
      (2.1,0,(0,(4.4,-6.8,6.6),(5,3.2,1.2),30),(2.1,(4.0,-8.0,5.6),(5,2.0,1.6),30)),
      (4.4,0,(0,(.4,-10.0,2.4),(4.9,0,2.05),29),(4.4,(3.0,-9.0,1.7),(5.1,0,2.35),30)))
cut(U,(4.2,0,(0,(-.6,-11.4,3.3),(3.9,-2.2,1.5),29),(4.2,(1.8,-10.4,3.1),(4.7,-1.6,1.5),30)),
      (2.0,0,(0,(3.0,-7.6,5.4),(4.0,1.2,.6),31),(2.0,(2.6,-3.6,4.4),(1.9,3.6,.5),32)),
      (1.6,3,'relax',(0,(4.9,.3,2.6),(2.0,1.75,.4),24),(1.6,(4.5,.25,2.35),(1.95,1.75,.45),25)),
      (1.7,3,'shared',(0,(3.0,1.3,2.6),(4.6,5.2,.7),30),(1.7,(4.6,1.0,2.5),(4.8,5.2,.7),30)),
      (4.5,0,(0,(6.4,-4.2,5.2),(5.4,3.6,.4),32),(4.5,(4.8,-6.4,7.8),(5,3.0,.2),32)))
cut(K,(2.7,2,'cafe',(0,(5.7,-1.6,2.9),(8.2,2.7,.9),32),(2.7,(6.4,-1.0,2.5),(8.4,2.8,1.0),33)),
      (2.1,4,'cafe',(0,(8.0,1.55,1.85),(8.75,3.6,1.3),30),(2.1,(8.5,1.7,1.75),(8.9,3.6,1.28),32)),
      (1.7,4,'cafe',(0,(6.5,.55,1.75),(7.9,2.1,1.2),32),(1.7,(7.0,.4,1.7),(8.4,2.1,1.2),33)),
      (2.5,2,(0,(5.0,1.2,2.6),(6.6,6.4,1.4),29),(2.5,(3.9,1.6,2.3),(3.9,6.8,1.7),29)))
cut(M_,(1.5,4,'cafe',(0,(5.7,1.35,1.35),(7.5,.7,.25),30),(1.5,(6.1,1.5,1.3),(7.55,.7,.25),31)),
      (2.0,4,'cafe',(0,(8.3,.75,1.75),(8.9,2.1,1.3),32),(2.0,(8.9,.7,1.7),(9.0,2.1,1.32),34)),
      (2.4,2,'cafe',(0,(6.9,-1.5,1.9),(8.1,2.6,1.2),33),(2.4,(6.3,-1.5,1.95),(8.0,2.6,1.15),33)),
      (2.1,0,(0,(8.66,2.9,1.72),(9.88,3.0,1.49),22),(2.1,(8.76,2.95,1.66),(9.88,3.0,1.48),22.5)))
cut(O,(3.4,0,(0,(3.4,-5.6,3.6),(4.8,1.8,.6),31),(3.4,(3.2,-3.8,3.3),(4.4,3.0,.6),32)),
      (2.3,3,(0,(2.4,-.2,1.75),(3.9,3.0,.85),32),(2.3,(3.4,-.3,1.7),(4.7,3.0,.85),32)),
      (3.3,2,(0,(4.9,3.35,1.95),(7.6,5.3,1.05),25),(3.3,(5.5,3.75,1.8),(7.75,5.5,.95),25)))
cut(L_,(2.5,3,(0,(7.9,-5.6,1.4),(5.2,-1.2,1.15),32),(2.5,(6.6,-4.5,1.35),(5.0,-1.2,1.1),35)),
      (6.5,0,(0,(5.0,-6.4,1.4),(5.0,-.6,1.5),30),(2.2,(5.0,-8.2,1.9),(5.0,0,1.75),29),(6.5,(4.0,-9.8,2.6),(5.0,0,1.8),29)))
HERO=(V(5.05,-5.3,12.4),V(5.05,3.45,.2),36.5)
a=t_['hero']; shot(a,a+12,(a,V(4.0,-9.8,2.6),V(5.0,0,1.8),29),(a+2.8,V(3.4,-7.0,6.4),V(4.6,2.2,.5),31),(a+5.6,V(7.0,-5.2,5.8),V(5.4,3.2,.3),31),(a+8.2,*HERO),(a+12,*HERO))
g_=V(200,0,0); shot(G,G+12,(G,g_+V(-1.6,-5.4,1.3),g_+V(0,0,2.0),36),(G+2.2,g_+V(-.8,-6.4,1.4),g_+V(0,0,1.75),36),(G+6,g_+V(0,-7.4,1.55),g_+V(0,0,1.45),36),(G+12,g_+V(.0,-7.0,1.5),g_+V(0,0,1.45),36))
def camset(t):
    s=next((s for s in SHOTS if s[0]<=t<s[1]),None)
    if not s: # hold the neighbouring key inside cross-fades
        s=min(SHOTS,key=lambda q:min(abs(t-q[0]),abs(t-q[1])))
        if min(abs(t-s[0]),abs(t-s[1]))>.3: return False
        t=min(max(t,s[0]),s[1]-.001)
    k=s[2]; p=k[-1]
    for i,(u,v) in enumerate(zip(k,k[1:])):
        if t<=v[0]:
            # C1 hermite through keys for flowing motion
            h=v[0]-u[0]; x=(t-u[0])/h
            def tan(j,c): 
                if j==0 or j==len(k)-1: return k[j][c]*0
                return (k[j+1][c]-k[j-1][c])/(k[j+1][0]-k[j-1][0])*.8
            H=lambda c:(2*x**3-3*x**2+1)*u[c]+(x**3-2*x**2+x)*h*tan(i,c)+(-2*x**3+3*x**2)*v[c]+(x**3-x**2)*h*tan(i+1,c)
            p=(t,H(1),H(2),u[3]+(v[3]-u[3])*ease(x)); break
    co.location=p[1]; co.rotation_euler=(p[2]-p[1]).to_track_quat('-Z','Y').to_euler(); cam.lens=p[3]
    i_=SHOTS.index(s); f_=2.2 if (t<10 or t>=G) else DOF.get(i_,0); cam.dof.use_dof=f_>0; cam.dof.focus_distance=(p[2]-p[1]).length; cam.dof.aperture_fstop={0:9,2:1.6,3:1.0,4:.7}.get(f_,2.2)
    return True

# ================= lights =================
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
def light(kind,loc,e,col,size=1,parent=None,rot=(0,0,0)):
    l=bpy.data.lights.new(kind,kind); l.energy=e; l.color=srgb(col)[:3]; o=bpy.data.objects.new(kind,l); COL.objects.link(o); o.location=loc; o.rotation_euler=rot
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    if parent:o.parent=parent
    return o
sun=light('SUN',(0,0,9),3,'#fff0dc',.12); 
inn=[light('AREA',(x,y,2.6),0,'#ffc98a',1.6) for x,y in((2.0,1.6),(4.6,3.4),(8.0,1.4),(1.6,4.8),(4.6,5.9),(7.6,5.4))]
meetL=light('AREA',(7.7,5.5,2.4),0,'#ffe3bd',1.4); inn.append(meetL)
front=light('AREA',(5,-5,4.6),0,'#ffd9a6',4,rot=(.75,0,0))
bulbL=light('POINT',(101.45,1.0,2.35),0,'#ffc879',.12); deskL=light('AREA',(98,-2,5),0,'#7ea6ff',3,rot=(.3,-.4,0))
lk=[light('AREA',(200-3.5,-4,5),0,'#ffd9a0',2.5,rot=(.7,-.5,0)),light('AREA',(204,2.5,4),0,'#4f86ff',3,rot=(-.6,.9,0)),light('AREA',(200,3.0,2.5),0,'#ffb84a',3,rot=(-1.4,0,0))]
for l in lk+inn: l.visible_glossy=False
def mix(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b))
def lights(t):
    bulbL.data.energy=0; deskL.data.energy=0
    for l in lk: l.data.energy=0
    if t<10.4:
        f=flick(t); sun.data.energy=0; bg.inputs[0].default_value=srgb('#0d1730'); bg.inputs[1].default_value=.35; bulbL.data.energy=150*f; deskL.data.energy=60; fb.inputs['Emission Strength'].default_value=.02+22*f
        for l in inn+[front]: l.data.energy=0
        return
    if t>=G:
        sun.data.energy=0; bg.inputs[0].default_value=srgb('#0a1430'); bg.inputs[1].default_value=.5; u=ease((t-G)/1.5)
        for l,e in zip(lk,(420,500,350)): l.data.energy=e*u
        for l in inn+[front]: l.data.energy=0
        return
    # evening factor
    e=0 if t<t_['soft'] else ease((t-t_['soft'])/3)*.8 if t<L_ else 1.0
    if t>=t_['hero']+1: e=1-.35*ease((t-t_['hero']-1)/4)
    furn=1 if t>U+5 else 0
    az=.7+.25*math.sin((t-A)*.22); sun.rotation_euler=(.62+.15*math.sin(t*.13),.30,az-1.0)
    sun.data.energy=3.3*(1-e)+.35*e; sun.data.color=mix(srgb('#fff1de')[:3],srgb('#8fa8ff')[:3],e)
    bg.inputs[0].default_value=mix(srgb('#c3cee6')[:3],srgb('#5b6796')[:3],e)+(1,); bg.inputs[1].default_value=.75*(1-e)+.5*e
    lit=ease((t-E_-5.6)/1.2)*(.35) if t<F+11.4 else .3
    if t>U+5: lit=.45+.55*e
    for l in inn: l.data.energy=85*lit
    front.data.energy=(260 if L_<=t<t_['hero']+3 else 0)*(1-ease((t-t_['hero']-1)/2) if t>t_['hero']+1 else 1)
FUNCS.append(lights)
compile_anim(); fac_k+=tree(fac); FUNCS.append(facf)
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.45
S.render.engine='CYCLES'; S.render.use_persistent_data=True; c=S.cycles
c.use_adaptive_sampling=False; c.use_light_tree=False; c.use_fast_gi=True; c.ao_bounces=1; c.ao_bounces_render=1; w.light_settings.distance=1.5; w.light_settings.ao_factor=.6; c.use_denoising=True; c.denoising_quality='FAST'; c.denoising_prefilter='FAST'
c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=12
S.render.threads_mode='AUTO'

# ================= plan shots: the whole site from above on the right, room for the network diagram on the left =================
from timeline import PLAN,INS
def plancam(k,u):
    e=u*u*(3-2*u); p=V(1.5-.25*e,-9.6+.5*e,13.6-.9*e); q=V(1.75,2.2,0)
    if k in('A1','E4'): p=V(-.6-.3*e,-15.2+.6*e,8.6-.4*e); q=V(1.2,.6,1.0)
    co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); cam.lens=27; cam.dof.use_dof=False
