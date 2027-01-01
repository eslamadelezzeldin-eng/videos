"""The risk part, second design: every risk plays on its own full-size set; camera, light and action follow the words.
riskshow.py SCENE OUT WIDTH SAMPLES FROM TO k n  |  riskshow.py SCENE OUT WIDTH SAMPLES still t t t   (seconds of the risk part, 24 fps)"""
import sys,os,time
AV=sys.argv[1:]; sys.argv=['x']
from equip import *
R2=P/2; V0=.3; SCN=int(AV[0])
INK=mat('ink','#14264d',.6); OAK=mat('oak','#c99a62',.45,noise='#b0814f',kind='wood',scale=3); SEAL=mat('seal','#e02a20',.4,emit=.3); PNT=mat('pnt','#efe4d0',.7); TERRA=mat('terra','#c9784a',.7); MINT=mat('mint','#8fd0bd',.7)
GLD=mat('gld','#ffbe45',.28,metal=.7,emit=.12); CARDB=mat('cardb','#2a78f5',.3,emit=.5); WALL=mat('wallb','#1d3a70',.7); FLOOR=mat('floorw','#b98a58',.35,noise='#a2774a',kind='wood',scale=2); STAGE=mat('stage','#0d1c3e',.25)
GRN=mat('grn','#12b36e',.45,emit=.35); REDB=mat('redb','#e5190f',.45,emit=.35)
def emis(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
GLOW=mat('glow','#3f7dff',emit=4.); SIGN=mat('signw','#fff1d2',emit=5.); BULB=mat('bulb','#ffd9a0',emit=9.)
def setglow(m,col,k): n=emis(m); n.inputs['Emission Color'].default_value=(*col,1); n.inputs['Emission Strength'].default_value=k
mixc=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b)); cBLUE,cRED,cGRN=[tuple(srgb(c)[:3]) for c in('#3f7dff','#ff2414','#1fe08c')]
def tri(t,a,b,d=.5): return ease((t-a)/d)*(1-ease((t-b)/d))
ORGB=mat('hot','#ff5a48',.5,emit=.8); COOL=mat('cool','#46dca0',.5,emit=.8); PAPR=mat('papr','#fbf7ec',.7); ASPH=mat('asph','#3b414d',.85); LINE=mat('line','#f7e9c0',.6,emit=.3); BRK=mat('brk','#a9694a',.95,noise='#8a5238',kind='brick'); GLS=mat('shopgl','#2a4f86',.12,metal=.3); SMK=mat('smk','#8d929c',1.)
def stage(fl,r=7.3,cols=14):
    box((80,60,.1),(0,10,-.45),STAGE,bev=0); cyl(r,.3,(0,0,-.34),INK,seg=96); cyl(r-.2,.06,(0,0,-.05),fl,seg=96); tor(r+.02,.05,(0,0,-.16),GLOW,(0,0,0),None,110,8)
    for i in range(cols): x=-6.5+i; box((.16,.16,2.6+1.5*abs(math.sin(i*1.9))),(x*1.25,5.2+.075*abs(x),0),GLOW,origin='b')
LP=[]
def plight(x,y,z): l=bpy.data.lights.new('p','POINT'); l.color=srgb('#ffcf93')[:3]; l.shadow_soft_size=.12; o=bpy.data.objects.new('p',l); COL.objects.link(o); o.location=(x,y,z); LP.append(l)
def moods(EV,FIX,lampmax=95):
    def mood(t):
        r=tri(t,EV+.4,FIX,.8); g=ease((t-FIX)/.7); setglow(GLOW,mixc(mixc(cBLUE,cRED,r),cGRN,g*.85),1.5+.5*g); fl=1-.9*r*(1 if t>EV+1.4 or math.sin(t*37)>-.2 else 0)
        setglow(SIGN,srgb('#fff1d2')[:3],5*fl); setglow(BULB,srgb('#ffd9a0')[:3],9*(1-.8*r)); [setattr(l,'energy',lampmax*(1-.86*r)+25*g) for l in LP]
        KL.data.energy=1000*(1-.5*r)+100*g; RL.data.energy=430*r; GL.data.energy=260*g; BK.data.energy=500
    return mood
SH=[RED,YEL,BLUE,LEAF,ORG,WHITE,NAVY,RED]
def confetti(t0,n,x0,x1,y0,y1,z=5.2,seed=3):
    r=random.Random(seed); ms=[GLD,GRN,CARDB,REDB,WHITE]
    for j in range(n):
        o=box((.1,.006,.06),(0,0,0),ms[j%5],bev=0); x,y,a,b,v=r.uniform(x0,x1),r.uniform(y0,y1),r.uniform(2,7),r.uniform(0,6),r.uniform(1.2,2.2); s=t0+r.uniform(0,.9); alive(o,s,99)
        FUNCS.append(lambda t,o=o,x=x,y=y,a=a,b=b,v=v,s=s:(setattr(o,'location',(x+.25*math.sin(t*2+b),y,max(.02,z-v*max(0,t-s)))),setattr(o,'rotation_euler',(t*a+b,b,t*a*.7) if z-v*(t-s)>.02 else (R2,0,b))) and None)
# ---------- 1 fewer customers ----------
if SCN==1:
    EV,N20,LOSE,RATE,FIX,UNI,BUD,END=[x+V0 for x in(6.16,10.74,11.3,14.5,18.05,20.78,21.6,23.3)]
    box((80,60,.1),(0,10,-.45),STAGE,bev=0); cyl(7.3,.3,(0,0,-.34),INK,seg=96); cyl(7.1,.06,(0,0,-.05),FLOOR,seg=96); tor(7.32,.05,(0,0,-.16),GLOW,(0,0,0),None,110,8)
    box((11,.2,3.9),(0,3.1,0),WALL,origin='b'); box((11,.24,1.0),(0,3.09,0),OAK,origin='b'); box((11,.04,.04),(0,2.95,1.06),BULB,bev=0)
    [box((.07,.1,3.9),(-5.2+1.04*i,2.97,0),OAK,origin='b') for i in(0,1,2,8,9,10)]
    sg=empty((0,2.9,2.3)); text('Riwaq Café',(0,0,0),.95,SIGN,parent=sg,ext=.05)
    for i in range(14): # light columns behind the wall take the colour of the moment
        x=-6.5+i; box((.16,.16,2.6+1.5*abs(math.sin(i*1.9))),(x*1.25,5.2+.25*abs(x)*.3,0),GLOW,origin='b')
    ct=empty((1.1,2.0,0)); box((3.6,.7,1.0),(0,0,0),OAK,parent=ct,origin='b'); box((3.75,.82,.07),(0,0,1.0),MARBLE,parent=ct,origin='b'); box((3.5,.03,.04),(0,-.37,.14),BULB,parent=ct,bev=0)
    espresso((.55,.02,1.07),ct); grinder((-.3,.05,1.07),ct,INOX); cupstack((-.75,0,1.07),ct); possys((-1.4,0,1.07),ct)
    ba=person((1.5,2.6,0),-R2,NAVY,apron=DARK,hair=1); work(ba,'talk',-1,EV+1.5); work(ba,'clap',FIX+2,99)
    plant((-4.7,2.2,0),1.7,None,2); plant((4.6,2.2,0),1.6,None,5); plant((-5.6,-.4,0),1.3,None,7)
    LP=[]
    for x,y in((-3,.3),(-.6,-.4),(1.9,.2),(4.0,-.9)):
        q=empty((x,y,5.55)); cyl(.012,1.7,(0,0,-1.7),DARK,parent=q); cyl(.3,.24,(0,0,-1.95),GLD,parent=q,r2=.08,seg=32); ball(.1,(0,0,-1.95),BULB,q)
        l=bpy.data.lights.new('p','POINT'); l.color=srgb('#ffcf93')[:3]; l.shadow_soft_size=.12; o=bpy.data.objects.new('p',l); COL.objects.link(o); o.location=(x,y,3.2); LP.append(l)
    SEATS=[]; TB=((-3,.3),(-.6,-.6),(1.9,.1),(4.0,-1.0))
    for j,(x,y) in enumerate(TB):
        roundtable((x,y,0),.52,.72)
        for a in(.25,P-.25): tubchair((x+.95*math.cos(a),y+.95*math.sin(a),0),a+P,(TERRA,MINT)[j%2]); SEATS.append((x+.87*math.cos(a),y+.87*math.sin(a),a+P))
        cup((x+.12,y-.14,.765)); cup((x-.18,y+.1,.765),None,YEL)
    SH=[RED,YEL,BLUE,LEAF,ORG,WHITE,NAVY,RED]
    for j,(x,y,r) in enumerate(SEATS):
        o=EV+.15+.28*j; kw=dict(hair=j%4,skin=j%4,longhair=j%2==1)
        a=person((x,y,0),r,SH[j],sit=True,s=.9,**kw); alive(a['root'],-1,o); work(a,'sip' if j%3==0 else 'talk',-1,o,j,5)
        w=person((x,y,0),r,SH[j],s=.9,**kw); alive(w['root'],o,o+3.2); s=-1 if x<.4 else 1; walk(w,[(o,x,y),(o+.5,x+.1*s,y-.9),(o+2.9,s*(8.2+.3*j),-3.2-.25*j)]) # they get up and leave
        i=FIX+1.15+.17*j; kw=dict(hair=(j+2)%4,skin=(j+1)%4,longhair=j%2==0)
        n=person((x,y,0),r,SH[(j+3)%8],s=.9,**kw); alive(n['root'],i,i+1.75); s=-1 if x<.4 else 1; walk(n,[(i,s*6.6,-3.4-.2*j),(i+1.7,x,y-.35)])
        b=person((x,y,0),r,SH[(j+3)%8],sit=True,s=.9,**kw); alive(b['root'],i+1.75,99); work(b,'wave' if j%3==1 else 'talk',i+1.75,99,j,6)
    for j,(x,y) in enumerate(((-1.9,-2.5),(-.9,-2.9),(1.0,-2.6),(2.3,-2.9))): # more members come in and cheer
        i=UNI-.15+.2*j; n=person((x,y,0),R2,SH[(j*3+1)%8],hair=j,skin=(j+1)%4,longhair=j%2==1,s=.9); alive(n['root'],i,99); walk(n,[(i,(-7,-6.6,7,6.6)[j],-4),(i+1.5,x,y)]); work(n,'clap',i+1.7,99,j,9)
    # membership cards swing in from the camera
    for j,(x,y,z) in enumerate(((-1.2,-1.6,2.12),(.55,-1.9,2.28),(2.3,-1.6,2.12))):
        c=empty((x,y,z)); q=empty((0,0,0),0,c); box((1.45,.05,.9),(0,0,0),CARDB,parent=q,bev=.024); text('MEMBER',(-.15,-.04,.2),.22,WHITE,parent=q,ext=.01); text('Riwaq Café',(-.2,-.04,-.25),.15,GLD,parent=q,ext=.01); cyl(.13,.03,(.5,-.03,.18),GLD,(R2,0,0),q,seg=32); box((1.45,.02,.07),(0,-.03,-.03),GLD,parent=q,bev=0)
        t0=18.66+V0-.25+.16*j; alive(c,t0,99); L=Vector((x,y,z))
        FUNCS.append(lambda t,c=c,t0=t0,L=L,j=j:(setattr(c,'location',Vector((L.x*1.6,-9,5.5)).lerp(L,ease((t-t0)/.7))+Vector((0,0,.07*math.sin(t*2.4+j)))),setattr(c,'rotation_euler',(0,0,4*P*(1-ease((t-t0)/1.1))+.18*math.sin(t*1.7+j)))) and None)
    # revenue bars: they fall by a fifth, turn red, and grow back green
    br=empty((3.0,-2.7,0),-.1); br.scale=(.82,)*3; box((3.3,.95,.12),(0,0,0),INK,parent=br,origin='b'); BARS=[]
    for j in range(5):
        h=.75+.33*j; x=-1.2+.6*j; B=[box((.42,.42,1),(x,0,.12),m,parent=br,origin='b',bev=.02) for m in(GLOW,REDB,GRN)]; BARS.append((h,B))
    def bars(t):
        for j,(h,B) in enumerate(BARS):
            g=ease((t-(EV-.6+.08*j))/.5); d=ease((t-(N20+.07*j))/.28); u=back(clamp((t-(FIX+1.9+.1*j))/.5)) if t>FIX+1.9+.1*j else 0
            H=h*max(.01,g)*(1-.42*d)*(1+.9*u); k=2 if t>FIX+1.9+.1*j else 1 if t>N20+.07*j+.1 else 0
            for i,b in enumerate(B): b.scale=(1,1,H if i==k else .001); b.hide_render=i!=k
    FUNCS.append(bars)
    ar=empty((3.0,-2.9,2.2),-.1); ar.scale=(.9,)*3; a2=empty((0,0,0),0,ar); text('−20%',(0,0,0),1.05,REDB,parent=a2,ext=.09); anim(a2,'drop',N20-.1,.5,FIX-.1)
    KEY=[(0,(-8.5,-14.5,7.2),(.2,.4,1.3),31),(4.6,(-3.6,-11.2,3.3),(.1,.4,1.5),32),(EV-.1,(-2.6,-10.6,2.8),(.1,.4,1.5),32),(EV+1.2,(.9,-10.3,2.3),(.1,.3,1.4),31),(9.7,(2.2,-10.0,2.1),(.6,.2,1.4),31),(N20+.15,(1.0,-10.6,2.0),(1.2,-.6,1.45),33),(13.6,(-.3,-10.6,2.5),(1.2,-.6,1.5),34),(RATE+.6,(-1.4,-11.5,3.4),(.9,0,1.3),33),(FIX-.1,(-3.0,-11.6,3.7),(.6,0,1.3),33),(FIX+1.0,(-1.0,-11.8,3.0),(.5,0,1.45),32),(END+.5,(1.5,-10.3,2.6),(.4,0,1.4),32)]
    HIT=[(N20+.25,.16),(EV+.1,.05)]
    def mood(t):
        r=tri(t,EV+.4,FIX,.8); g=ease((t-FIX)/.7); setglow(GLOW,mixc(mixc(cBLUE,cRED,r),cGRN,g*.85),1.5+.5*g); fl=1-.9*r*(1 if t>EV+2.2 or math.sin(t*37)>-.2 else 0)
        setglow(SIGN,srgb('#fff1d2')[:3],5*fl); setglow(BULB,srgb('#ffd9a0')[:3],9*(1-.8*r)); [setattr(l,'energy',95*(1-.86*r)+25*g) for l in LP]
        KL.data.energy=1000*(1-.5*r)+100*g; RL.data.energy=430*r; GL.data.energy=260*g; BK.data.energy=500
# ---------- 2 late equipment: the lorry breaks down in front of an empty café, the backup lorry brings everything ----------
if SCN==2:
    EV,CAU,EFF,M400,RATE,FIX,ORD,BKP,BUD,END=[x+V0 for x in(23.95,25.92,27.74,28.86,30.05,32.0,32.48,34.81,35.94,37.1)]; T0=23.2
    stage(mat('pave','#8b8f99',.7)); box((15.5,2.9,.04),(0,-1.35,0),ASPH,bev=0); [box((.8,.1,.01),(-6.2+1.55*i,-1.35,.025),LINE,bev=0) for i in range(9)]; box((14,.18,.12),(0,.25,0),WHITE,origin='b')
    box((11,.2,4.0),(0,3.6,0),WALL,origin='b'); box((11,2.2,.14),(0,2.6,4.0),INK,origin='b'); box((11,.1,.05),(0,1.52,3.98),BULB,bev=0); [box((.35,2.1,4.0),(x,2.55,0),OAK,origin='b') for x in(-5.3,5.3)]
    sg=empty((0,1.45,3.35)); box((6.2,.16,.95),(0,.12,0),INK,parent=sg); text('Riwaq Café',(0,0,0),.72,SIGN,parent=sg,ext=.04)
    ct=empty((.9,2.5,0)); box((4.6,.7,1.0),(0,0,0),OAK,parent=ct,origin='b'); box((4.75,.82,.07),(0,0,1.0),MARBLE,parent=ct,origin='b'); box((4.4,.03,.04),(0,-.37,.14),BULB,parent=ct,bev=0)
    plight(-2.5,2.3,2.7); plight(1.,2.3,2.7); plight(3.6,2.3,2.7)
    Q=[(espresso((.3,.02,1.07),ct),0),(grinder((1.35,.05,1.07),ct,INOX),.18),(possys((-1.3,0,1.07),ct),.36),(cupstack((-.45,0,1.07),ct),.5)]
    for o,d in Q: anim(o,'drop',BKP+.15+d,.45)
    gh=[text('?',(-1.3+1.35*i+.9,2.1,1.5),.75,ORGB,ext=.05) for i in range(3)]; [anim(o,'pop',CAU+.15+.15*i,.35,M400-.45) for i,o in enumerate(gh)]
    def lorry(y,body,cab,label,s=.95):
        q=empty((0,y,.03)); q.scale=(s,)*3; box((3.0,1.6,1.7),(-.5,0,.55),body,parent=q,origin='b',bev=.05); box((1.15,1.5,1.25),(1.65,0,.45),cab,parent=q,origin='b',bev=.16); box((.1,1.3,.5),(2.2,0,1.12),BLACK,parent=q,bev=.04); box((.5,1.53,.42),(1.8,0,1.14),BLACK,parent=q,bev=.05); box((4.2,1.3,.16),(0,0,.42),DARK,parent=q); text(label,(-.5,-.82,1.45),.4,cab,parent=q,ext=.012)
        [ball(.09,(2.22,yy,.62),BULB,q) for yy in(-.5,.5)]; wh=[]
        for x in(-1.5,-.6,1.6):
            for yy in(-.72,.72): w_=empty((x,yy,.32),0,q); cyl(.32,.2,(0,.1,0),BLACK,(R2,0,0),w_,seg=24); cyl(.16,.215,(0,.107,0),STEEL,(R2,0,0),w_,seg=6); wh.append(w_)
        return q,wh
    def drive(q,WH,pts,jolt=None):
        y=q.location.y
        def f(t):
            p=path(pts,t); v=(path(pts,t+.05).x-path(pts,t-.05).x)/.1; u=t-jolt if jolt else -1; k=math.exp(-u*3)*math.sin(u*22)*.05 if u>0 else 0
            q.location=(p.x,y+p.y,.03); [setattr(w_,'rotation_euler',(0,p.x/.3,0)) for w_ in WH]; q.rotation_euler=(0,max(-.06,min(.06,-.012*v))+k,p.z if len(p)>2 else 0)
        FUNCS.append(f)
    t1,w1=lorry(-1.0,WHITE,NAVY,'EQUIPMENT'); drive(t1,w1,[(T0-.2,-9.5,0,0),(EV+.35,-1.4,0,0)],EV+.3); hz=[ball(.085,(x,-.83,.62),ORGB,t1) for x in(-1.95,1.2)]; FUNCS.append(lambda t:[setattr(b,'scale',((1.7 if (t*2.6)%1<.5 else .6) if EV<t<FIX else .5,)*3) for b in hz] and None)
    r_=random.Random(4)
    for j in range(22): # smoke from the engine
        o=ball(.16,(0,0,0),SMK); a=EV+.35+.24*j; dx,dy,z1=r_.uniform(-.5,.5),r_.uniform(-.3,.3),r_.uniform(1.5,2.4); alive(o,a,min(a+1.7,FIX+.6)); FUNCS.append(lambda t,o=o,a=a,dx=dx,dy=dy,z1=z1:(setattr(o,'location',(.55+dx*(t-a),-1.0+dy*(t-a),1.65+z1*(t-a)*.55)),setattr(o,'scale',(.6+1.7*clamp((t-a)/.9)*(1-clamp((t-a-1.0)/.7)),)*3)) and None)
    for j in range(3): cn=empty((1.75+.1*j,-2.3+.75*j,.03)); cyl(.17,.46,(0,0,0),HIVIS,parent=cn,r2=.04); box((.4,.4,.04),(0,0,0),HIVIS,parent=cn,origin='b'); cyl(.13,.1,(0,0,.16),WHITE,parent=cn,r2=.1); anim(cn,'drop',EV+.8+.13*j,.4,FIX-.1)
    d1=person((1.1,-2.45,0),-R2,YEL,hat=NAVY,s=.95); anim(d1['root'],'pop',EV+.75,.3); work(d1,'talk',EV+.75,99,0,6)
    b1=person((-.5,.95,0),-R2,NAVY,apron=DARK,hair=1); work(b1,'talk',-1,FIX,1,6); work(b1,'wave',FIX+.5,BKP+.2); work(b1,'clap',BKP+.3,99); b2=person((3.0,1.0,0),-R2,NAVY,apron=DARK,hair=2,longhair=True,skin=1); work(b2,'talk',-1,FIX,3,6); work(b2,'clap',BKP+.3,99,1)
    # the calendar flips four weeks forward, then back
    cal=empty((4.55,-.1,0),-.16); [box((.12,.12,1.6),(x,0,0),DARK,parent=cal,origin='b') for x in(-.7,.7)]; pan=empty((0,0,2.25),0,cal); box((2.1,.16,2.0),(0,0,0),PAPR,parent=pan,bev=.05); box((2.13,.19,.5),(0,0,.98),SEAL,parent=pan,bev=.05); text('WEEK',(0,-.12,.98),.34,WHITE,parent=pan,ext=.02)
    FL=[(EFF+.15+.3*i,28+i) for i in range(4)]; FB=ORD+1.6; NUM=[(27,-9,FL[0][0],INK)]+[(n,a,(FL[i+1][0] if i<3 else FB),SEAL) for i,(a,n) in enumerate(FL)]+[(27,FB,99,mat('okt','#0f8a55',.5,emit=.15))]
    for n,a,b,m in NUM: alive(text(str(n),(0,-.11,-.12),1.15,m,parent=pan,ext=.03),a,b)
    FUNCS.append(lambda t:setattr(pan,'rotation_euler',(sum(2*P*ease((t-a+.12)/.26) for a,_ in FL)-4*P*ease((t-FB+.35)/.7),0,0)))
    lt=empty((2.2,-.3,2.72),-.06); l2=empty((0,0,0),0,lt); text('+4 WEEKS',(0,0,0),.62,REDB,parent=l2,ext=.07); anim(l2,'drop',M400-.25,.45,FIX-.1)
    t2,w2=lorry(-2.5,YEL,DARK,'BACKUP'); alive(t2,ORD+.3,99); drive(t2,w2,[(ORD+.3,-11.5,0,0),(BKP+.1,-2.5,0,0)],BKP+.05)
    confetti(BKP+.5,46,-3,4.5,-.5,1.5,4.6)
    KEY=[(T0,(-5.5,-12.5,2.6),(-1.2,0,1.6),30),(EV+.3,(-2.2,-11.6,2.3),(-.2,0,1.7),31),(CAU,(1.4,-11.0,2.0),(.5,.3,1.75),31),(EFF+.3,(1.8,-10.6,2.3),(2.0,0,1.95),32),(M400+.2,(.6,-10.9,2.4),(1.9,0,2.0),32),(FIX,(-2.0,-12.0,3.2),(.9,0,1.75),31),(BKP+.1,(-.6,-12.2,2.5),(1.1,0,1.75),30),(END+.4,(2.0,-11.3,2.7),(1.0,0,1.8),31)]
    HIT=[(EV+.3,.1),(M400+.1,.13),(BKP+.1,.09)]; mood=moods(EV,FIX)
# ---------- 3 the exchange rate: coins pile up around the machine, the contract locks the price ----------
if SCN==3:
    EV,UP,M30,M345,RATE,FIX,CON,DEP,BUD,END=[x+V0 for x in(38.0,40.3,40.86,42.06,44.5,45.3,46.36,47.26,48.27,49.6)]; T0=36.9
    stage(mat('dk','#34435f',.3)); box((11,.2,4.3),(0,3.1,0),WALL,origin='b'); [box((.07,.1,4.3),(x,2.97,0),OAK,origin='b') for x in(-5.2,-4.2,4.2,5.2)]
    sc_=empty((0,2.9,0)); box((7.2,.1,3.0),(0,0,.95),mat('scr','#0a1630',.75),parent=sc_,origin='b',bev=.05); [box((6.8,.02,.015),(0,-.06,1.3+.5*i),mat('grid','#35538f',.6,emit=.25),parent=sc_,bev=0) for i in range(6)]
    YV=[1.35,1.5,1.42,1.62,1.55,1.8,1.75,2.15,2.4,2.9,3.2,3.65]; XV=[-3.2+.58*i for i in range(12)]
    def seg(a,b,m,t0,out=None):
        a,b=Vector(a),Vector(b); o=cyl(.05,(b-a).length,a,m,(b-a).to_track_quat('Z','Y').to_euler(),sc_,seg=10); anim(o,'growz',t0,.16,out); e=ball(.085,b,m,sc_,seg=12); anim(e,'pop',t0+.12,.15,out)
    [seg((XV[i],-.12,YV[i]),(XV[i+1],-.12,YV[i+1]),REDB if i>4 else GLOW,EV-.6+.11*i if i<5 else UP-.5+.17*(i-5),CON) for i in range(11)]
    [seg((XV[i],-.12,YV[i] if i<5 else 1.72),(XV[i+1],-.12,YV[i+1] if i<4 else 1.72),GRN,CON+.15+.05*i) for i in range(11)]
    tx=text('USD / EGP',(-2.4,2.78,3.62),.34,mat('lbl','#9fc0ff',.5,emit=.9),ext=.01)
    pd=empty((1.35,-.1,0)); cyl(1.45,.5,(0,0,0),OAK,parent=pd,seg=64); cyl(1.52,.07,(0,0,.5),MARBLE,parent=pd,seg=64); tor(1.47,.03,(0,0,.1),BULB,(0,0,0),pd,64,6); tt_=empty((0,0,.57),0,pd); e=espresso((0,0,0),tt_); e.scale=(2.5,)*3; FUNCS.append(lambda t:setattr(tt_,'rotation_euler',(0,0,.28*math.sin(t*.7))))
    def stack(x,y,n0,n1,sd):
        r=random.Random(sd)
        for j in range(n1):
            o=empty((x+r.uniform(-.03,.03),y+r.uniform(-.03,.03),.1*j)); cyl(.36,.088,(0,0,0),GLD,parent=o,seg=26); cyl(.25,.096,(0,0,0),GOLD,parent=o,seg=26)
            if j>=n0: anim(o,'drop',UP-.2+.085*(j-n0)+.06*sd,.32,CON+.5+.025*(n1-j))
    [stack(x,y,a,b,s) for s,(x,y,a,b) in enumerate(((3.35,.45,3,19),(4.15,.1,2,25),(3.75,-.7,2,14),(4.9,-.5,1,18),(-1.1,.6,2,12),(4.6,-1.3,1,9)))]
    r_=random.Random(8)
    for j in range(40): # coins falling all around
        o=empty((0,0,0)); cyl(.17,.045,(0,0,-.02),GLD,parent=o,seg=18); x,y,a=r_.uniform(-3.5,5.5),r_.uniform(-2.2,2.2),UP-.35+.075*j; alive(o,a,a+1.0); k=r_.uniform(4,9); FUNCS.append(lambda t,o=o,x=x,y=y,a=a,k=k:(setattr(o,'location',(x,y,6-6*clamp((t-a)/.95)**1.7)),setattr(o,'rotation_euler',(t*k,x,t*3))) and None)
    dl=empty((-2.3,-.2,2.55)); dq=empty((0,0,0),0,dl); cyl(.78,.16,(0,.08,0),GLD,(R2,0,0),dq,seg=56); tor(.7,.05,(0,-.09,0),GOLD,(R2,0,0),dq,56,8); text('$',(0,-.1,0),1.05,INK,parent=dq,ext=.03); text('$',(0,.1,0),1.05,INK,(R2,0,P),parent=dq,ext=.03); anim(dl,'pop',EV-.1,.45,M30-.2); FUNCS.append(lambda t:(setattr(dq,'location',(0,0,-.7+1.1*ease((t-UP+.3)/2.)+.05*math.sin(t*3))),setattr(dq,'rotation_euler',(0,0,2*P*ease((t-EV+.1)/.9)+4*P*ease((t-UP+.3)/2.4)))) and None)
    pr=empty((1.95,-2.15,0),-.06); box((3.5,.22,.86),(0,0,0),INK,parent=pr,origin='b',bev=.06); box((3.3,.04,.03),(0,-.1,.83),BULB,parent=pr,bev=0)
    ST_=[(1150000,-9,UP-.1,WHITE)]+[(1150000+int(345000*(i+1)/9/5000+.5)*5000 if i<8 else 1495000,UP-.1+.17*i,UP-.1+.17*(i+1) if i<8 else CON+.1,ORGB) for i in range(9)]+[(1495000-69000*(i+1),CON+.1+.1*i,CON+.1+.1*(i+1),COOL) for i in range(4)]+[(1150000,CON+.5,99,COOL)]
    for n,a,b,m in ST_: alive(text('EGP {:,}'.format(n),(0,-.13,.41),.5,m,parent=pr,ext=.018),a,b)
    p3=empty((-2.2,-.9,2.75),.08); l3=empty((0,0,0),0,p3); text('+30%',(0,0,0),1.0,REDB,parent=l3,ext=.09); anim(l3,'drop',M30-.05,.45,FIX-.1)
    co_=empty((-1.95,-1.3,0),.16); pg=empty((0,0,1.85),(-.1,0,0),co_); box((1.9,.06,2.5),(0,0,0),PAPR,parent=pg,bev=.02); text('CONTRACT',(0,-.05,.92),.28,INK,parent=pg,ext=.01); [box((1.45 if j%3 else 1.0,.015,.055),(0 if j%3 else -.22,-.04,.55-.17*j),mat('ln','#9aa8c4',.8),parent=pg,bev=0) for j in range(6)]; text('FIXED PRICE',(0,-.05,-.62),.235,mat('okt','#0f8a55',.5,emit=.1),parent=pg,ext=.012); anim(co_,'drop',FIX+.35,.5)
    sl=empty((.55,-.08,-.98),0,pg); cyl(.28,.07,(0,0,0),SEAL,(R2,0,0),sl,seg=32); cyl(.18,.085,(0,0,0),GLD,(R2,0,0),sl,seg=32); anim(sl,'drop',CON,.3)
    lk=empty((3.55,-2.85,0),-.1); lb=empty((0,0,0),0,lk); box((.85,.34,.7),(0,0,0),GLD,parent=lb,origin='b',bev=.09); sh_=empty((0,0,.66),0,lb); tor(.27,.065,(0,0,.1),STEEL,(R2,0,0),sh_,32,8); cyl(.085,.05,(0,-.16,.36),INK,(R2,0,0),lb,seg=20); box((.05,.03,.18),(0,-.18,.24),INK,parent=lb); anim(lk,'pop',CON+.35,.4); FUNCS.append(lambda t:setattr(sh_,'location',(0,0,.66+.22*(1-ease((t-CON-.85)/.18)))))
    b1=person((-3.9,.4,0),-.9,WHITE,pants=DARK,hair=3); work(b1,'talk',-1,M30,0,6); work(b1,'up',UP,FIX); work(b1,'clap',CON+.3,99); b2=person((5.2,.9,0),-2.3,NAVY,hair=1,longhair=True,skin=2); work(b2,'talk',-1,FIX,2,6); work(b2,'clap',CON+.3,99,1)
    plight(-2,-1.5,4.2); plight(1.5,-1.5,4.4); plight(4.3,-1.,4.2)
    KEY=[(T0,(5.0,-12.6,3.8),(.2,0,1.7),31),(EV+.2,(2.6,-11.0,2.4),(.1,0,1.8),31),(UP,(-.4,-10.8,1.9),(.5,0,1.9),31),(M345,(-2.4,-11.2,2.3),(.9,0,1.9),31),(RATE,(-2.8,-11.7,3.0),(.9,0,1.8),31),(FIX,(-2.0,-11.8,2.9),(.6,0,1.8),31),(CON,(.1,-11.2,2.3),(.75,-.2,1.75),31),(END+.4,(2.0,-11.3,2.5),(.85,0,1.8),31)]
    HIT=[(M30+.2,.14),(FIX+.65,.1),(CON+.18,.1)]; mood=moods(EV+.8,FIX)
# ---------- 4 the contractor stops: the site goes dark, a standby crew finishes the café ----------
if SCN==4:
    EV,STP,LATE,M400,RATE,FIX,STG,BKP,RDY,BUD,END=[x+V0 for x in(50.63,51.4,52.54,54.65,55.78,57.2,57.76,58.79,59.6,60.51,62.9)]; T0=49.4
    SCR=mat('screed','#9a958c',.9,noise='#87827a'); stage(SCR); box((11,.2,3.9),(0,3.1,0),BRK,origin='b',bev=0); DN=RDY
    for i in range(12): # plaster boards
        o=box((11/12+.004,.05,3.84),(-5.5+11/12*i,2.96,.03),WALL,origin='l',bev=0); anim(o,'growz',-9 if i<3 else BKP+.15+.07*(i-3),.35)
    for i in range(12):
        o=box((11/12+.004,.09,1.0),(-5.5+11/12*i,2.94,0),OAK,origin='l',bev=0); anim(o,'growz',-9 if i<2 else BKP+.45+.07*(i-2),.3)
    [anim(box((.07,.1,3.9),(x,2.9,0),OAK,origin='b'),'growz',BKP+.9+.05*j,.3) for j,x in enumerate((-5.2,-4.2,-3.2,3.2,4.2,5.2))]; anim(box((11,.04,.04),(0,2.86,1.06),BULB,bev=0),'growx',BKP+1.1,.5)
    for i in range(11): # floor boards run towards the camera
        w_=1.15; x=-5.75+w_*i+w_/2; h_=2*math.sqrt(max(.2,6.9**2-x*x))-.3; o=box((w_-.015,h_ if h_<9.3 else 9.3,.03),(x,(-h_/2 if h_<9.3 else -6.4)+(h_ if h_<9.3 else 9.3)/2 if h_>=9.3 else 0,.0),FLOOR,origin='b',bev=0); anim(o,'growy' if False else 'pop',-9 if i<2 else BKP+.1+.06*(i-2),.3)
    sgb=empty((0,2.8,2.4)); text('Riwaq Café',(0,0,0),.95,SIGN,parent=sgb,ext=.05); anim(sgb,'pop',RDY+.15,.4)
    ct=empty((1.1,2.0,.03)); box((3.6,.7,1.0),(0,0,0),OAK,parent=ct,origin='b'); box((3.75,.82,.07),(0,0,1.0),MARBLE,parent=ct,origin='b'); espresso((.55,.02,1.07),ct); possys((-1.1,0,1.07),ct); cupstack((-.3,0,1.07),ct); anim(ct,'drop',RDY-.35,.45)
    for j,(x,y) in enumerate(((-3,.3),(1.9,-.2),(4.1,-.7))):
        g=empty((x,y,.03)); roundtable((0,0,0),.52,.72,g); [tubchair((.95*math.cos(a),.95*math.sin(a),0),a+P,(TERRA,MINT)[j%2],g) for a in(.25,P-.25)]; anim(g,'drop',RDY-.1+.12*j,.45)
        q=empty((x,y,5.5)); cyl(.012,1.7,(0,0,-1.7),DARK,parent=q); cyl(.3,.24,(0,0,-1.95),GLD,parent=q,r2=.08,seg=32); ball(.1,(0,0,-1.95),BULB,q); anim(q,'pop',RDY+.1+.1*j,.3); plight(x,y,3.1)
    for p_,s_,sd in(((-4.7,2.1,.03),1.6,2),((4.7,2.1,.03),1.5,5)): g=empty(p_); plant((0,0,0),s_,g,sd); anim(g,'pop',RDY+.3,.4)
    # site things
    site=empty((0,0,0)); gs=empty((-1.2,2.2,0),0,site)
    for x in(-1.6,1.6): [cyl(.035,3.2,(x,y,0),STEEL,parent=gs,seg=10) for y in(-.45,.45)]; [cyl(.025,.9,(x,-.45,z),STEEL,(-R2,0,0),gs,seg=8) for z in(.5,1.5,2.5,3.1)]
    [box((3.5,.95,.06),(0,0,z),OAK,parent=gs) for z in(1.5,)]; [cyl(.022,3.3,(-1.65,y,z),STEEL,(0,R2,0),gs,seg=8) for y in(-.45,.45) for z in(2.3,3.1)]
    ladder((2.6,1.9,0),0,2.5,site); [box((.75,.45,.16),(3.9+.06*(i%2),1.3,.16*i),PAPR,.08*(-1)**i,site,origin='b',bev=.06) for i in range(5)]; cyl(.2,.36,(.9,.9,0),STEEL,parent=site,r2=.24); toolbox((1.6,.5,0),.4,site).scale=(1.5,)*3; anim(site,'pop',-9,.1,BKP+.05)
    for j,(x,y,k,z) in enumerate(((-1.7,2.05,'roll',1.53),(-.5,2.05,'up',1.53),(2.1,1.2,'front',0),(.2,-.1,'down',0))): # the crew puts the tools down and leaves
        o=EV+.15+.16*j; kw=dict(hat=HAT,vest=True,skin=j%3); a=person((x,y,z),R2 if j<3 else .5,YEL,s=.95,**kw); alive(a['root'],-1,o); work(a,k,-1,o,j,7); w_=person((x,min(y,1.2),0),0,YEL,s=.95,**kw); alive(w_['root'],o,o+3.); walk(w_,[(o,x,min(y,1.2)),(o+.35,x+.25,min(y,1.2)-.6),(o+2.7,8.6+.3*j,-2.6-.25*j)])
    pz=empty((1.0,-1.7,0)); [cyl(.05,1.3,(x,0,0),DARK,parent=pz) for x in(-3.1,0,3.1)]; [box((.42,.03,.2),(-2.94+.42*k,0,1.1),(SEAL,WHITE)[k%2],parent=pz,bev=0) for k in range(15)]; box((2.5,.09,.8),(1.35,-.06,.35),SEAL,parent=pz,origin='b',bev=.04); text('STOPPED',(1.35,-.13,.75),.46,WHITE,parent=pz,ext=.02); anim(pz,'drop',STP+.05,.45,FIX)
    gl=empty((3.2,-.6,2.75),-.12); g2=empty((0,0,0),0,gl); text('+4 WEEKS',(0,0,0),.85,REDB,parent=g2,ext=.08); anim(g2,'drop',LATE+.45,.45,FIX-.1)
    for j,(x,y,k) in enumerate(((-2.1,1.9,'roll'),(-.6,1.0,'up'),(2.8,1.0,'roll'),(4.6,.6,'front'),(-4.2,-.9,'down'))): # the standby crew
        i=STG-.15+.14*j; n=person((x,y,.03),0,BLUE,hat=HATW,vest=True,skin=(j+1)%3,s=.95); alive(n['root'],i,99); walk(n,[(i,-8.2-.2*j,-3.0+.15*j),(i+1.15,x,y)]); work(n,k,i+1.45,RDY+.35,j,9); work(n,('clap','wave')[j%2],RDY+.45,99,j,8); FUNCS.append(lambda t,n=n,i=i,b=(-R2+.3*(j-2)):setattr(n['root'],'rotation_euler',(0,0,R2+(b-R2)*ease((t-RDY-.2)/.35))) if t>i+1.3 else None)
    confetti(RDY+.35,90,-5,6,-2.6,1.5,5.4)
    KEY=[(T0,(-5.2,-12.4,3.2),(-.2,0,1.6),31),(EV+.1,(-2.4,-11.0,2.3),(.2,.3,1.6),31),(STP+.3,(.4,-10.6,1.9),(.8,0,1.5),31),(LATE+.6,(2.2,-10.8,2.2),(1.3,0,1.65),31),(RATE,(1.0,-11.6,3.0),(1.1,0,1.55),31),(FIX,(-.9,-12.0,3.2),(.6,0,1.55),31),(BKP+.2,(-2.2,-11.3,2.4),(.4,0,1.6),31),(RDY+.5,(-.3,-11.5,2.5),(.5,0,1.6),30),(END+.6,(2.4,-11.3,2.9),(.5,0,1.6),30)]
    HIT=[(STP+.3,.12),(LATE+.72,.12)]; mood=moods(EV,FIX,95)
compile_anim()
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); S.camera=co; cam.clip_end=300; cam.sensor_width=36; cam.shift_x=-.095; cam.shift_y=(-.055,-.075,-.095,-.115)[SCN-1]
def camset(t): # smooth through the keys (monotone hermite), a knock at every hit
    i=max([j for j in range(len(KEY)-1) if KEY[j][0]<=t]+[0]); a,b=KEY[i],KEY[i+1]; h=b[0]-a[0]; x=clamp((t-a[0])/h); p0=KEY[max(0,i-1)]; p3=KEY[min(len(KEY)-1,i+2)]
    def H(k):
        A,B,A0,B3=(Vector(q[k]) for q in(a,b,p0,p3)); m=lambda P0,P1,t0,t1:(P1-P0)/max(.01,t1-t0); ma=m(A0,B,p0[0],b[0]) if i else Vector((0,0,0)); mb=m(A,B3,a[0],p3[0]) if p3 is not b else Vector((0,0,0))
        return A*(2*x**3-3*x*x+1)+ma*h*.6*(x**3-2*x*x+x)+B*(3*x*x-2*x**3)+mb*h*.6*(x**3-x*x)
    p,q=H(1),H(2); s=sum(A*math.exp(-(t-u)*7)*math.sin((t-u)*48) for u,A in HIT if 0<=t-u<1); q=q+Vector((.3*s,0,s)); co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); cam.lens=a[3]+(b[3]-a[3])*ease(x)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=srgb('#0c1d45'); bg.inputs[1].default_value=.6
def light(kind,loc,e,col,size,to=(0,0,1)):
    l=bpy.data.lights.new(kind,kind); l.energy=e; l.color=srgb(col)[:3]; o=bpy.data.objects.new(kind,l); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); l.size=size; o.visible_glossy=False; return o
KL=light('AREA',(-5,-7,7.5),900,'#ffe2bd',3.5); RL=light('AREA',(5.5,-5,6),0,'#ff3a24',4); GL=light('AREA',(5.5,-5,6),0,'#7dffc4',4); BK=light('AREA',(3,7.5,6.5),500,'#6f9bff',4)
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.55
S.render.engine='CYCLES'; S.render.use_persistent_data=True; c=S.cycles
c.use_adaptive_sampling=False; c.use_light_tree=False
for m in bpy.data.materials:
    if m.name!='glow': m.cycles.emission_sampling='NONE'
c.ao_bounces=1; c.use_fast_gi=True; c.ao_bounces=1; c.ao_bounces_render=1; w.light_settings.distance=1.5; w.light_settings.ao_factor=.5; c.use_denoising=True; c.denoising_quality='FAST'; c.denoising_prefilter='FAST'
c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=1; c.transparent_max_bounces=4; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=12
OUT,W_,SP=AV[1],int(AV[2]),int(AV[3]); S.render.resolution_x=W_; S.render.resolution_y=W_*9//16; c.samples=SP; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95; os.makedirs(OUT,exist_ok=True); STILL=AV[4]=='still'
fr=[round(float(x)*24) for x in AV[5:]] if STILL else list(range(round(float(AV[4])*24),round(float(AV[5])*24)))[int(AV[6])::int(AV[7])]
for f in fr:
    p=os.path.join(OUT,'%05d.jpg'%f)
    if not STILL and os.path.exists(p): continue
    s=time.time(); t=f/24; apply(t); mood(t); camset(t); c.seed=f%7; S.render.filepath=p; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-s,2),flush=True)
