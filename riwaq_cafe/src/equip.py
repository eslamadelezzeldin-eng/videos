"""Detailed plumbing, café equipment, stock and tools."""
from mep import *
PXB=mat('pxb','#2a69c0',.32); PXR=mat('pxr','#c2342c',.32); PVCG=mat('pvcg','#8d949b',.4); PORC=mat('porc','#fbfaf7',.12); CHROME=mat('chrome','#dfe4e8',.12,metal=1); INOX=mat('inox','#c7ccd1',.3,metal=.85,noise='#b6bcc2',scale=3); MATB=mat('matb','#1a1b1f',.45); HOSE=mat('hose','#b9bfc6',.35,metal=.8)
CRUST=mat('crust','#c9782c',.5,noise='#e2a052',scale=26); CHOC=mat('choc','#4a2416',.25); PINK=mat('pinkg','#f08fb0',.3); PAPER=mat('paper','#f6f1e6',.85); KRAFT=mat('kraft','#b98d5e',.85,noise='#ab7f52',scale=30); SLEEVE=mat('sleeve','#1f4a94',.7); MILK=mat('milk','#fafbfd',.35); TEALX=mat('tealx','#1c8a86',.45)
def heater(loc,parent):
    g=empty(loc,0,parent); cyl(.21,.74,(0,0,-.37),PORC,parent=g,seg=40); ball(.21,(0,0,.37),PORC,g,(1,1,.32),seg=32); ball(.21,(0,0,-.37),PORC,g,(1,1,.32),seg=32)
    for z in(-.3,.3): tor(.211,.004,(0,0,z),INOX,(0,0,0),g,40,5)
    box((.05,.17,.26),(-.2,0,-.12),MATB,parent=g,bev=.02); box((.01,.1,.045),(-.227,0,-.05),LAMP[2],parent=g,bev=0); text('60°C',(-.234,0,-.05),.036,BLACK,(R2,0,-R2),ext=.001,parent=g); cyl(.03,.02,(-.225,0,-.16),INOX,(0,-R2,0),g,seg=20); box((.004,.004,.022),(-.247,0,-.15),RED,parent=g,bev=0)
    for y,m in((-.08,PXR),(.08,PXB)): cyl(.018,.1,(0,y,-.52),BRASS,parent=g,seg=10); tor(.02,.008,(0,y,-.44),m,(0,0,0),g,18,6)
    for z in(-.22,.22): box((.14,.34,.03),(.17,0,z),INOX,parent=g,bev=.004)
    cyl(.012,.13,(.04,.14,-.55),BRASS,(.4,0,0),g,seg=8); return merge(g)
def valve(loc,rot,m,parent):
    g=empty(loc,rot,parent); cyl(.034,.1,(-.05,0,0),BRASS,(0,R2,0),g,seg=8); [cyl(.04,.022,(x,0,0),BRASS,(0,R2,0),g,seg=6) for x in(-.07,.05)]; cyl(.012,.05,(0,0,.02),BRASS,parent=g,seg=10); box((.13,.025,.01),(.04,0,.075),m,parent=g,bev=.004); return merge(g)
def union(loc,parent,r=.045):
    g=empty(loc,0,parent); ball(r*1.02,(0,0,0),BRASS,g,seg=12); return merge(g)
def saddle(loc,rot,parent,w=.16):
    g=empty(loc,rot,parent); box((.03,w,.012),(0,0,.045),INOX,parent=g,bev=0); [box((.03,.012,.09),(0,s*w/2,0),INOX,parent=g,bev=0) for s in(-1,1)]; [box((.03,.04,.006),(0,s*(w/2+.02),-.045),INOX,parent=g,bev=0) for s in(-1,1)]; return merge(g)
def manifold(loc,parent):
    """hot and cold distribution manifolds on the x+ wall"""
    g=empty(loc,0,parent); box((.02,.62,.5),(.0,0,0),PLATE,parent=g,bev=.006)
    for z,m in((.13,PXR),(-.1,PXB)):
        cyl(.026,.52,(-.07,-.26,z),BRASS,(-R2,0,0),g,seg=14)
        for i in range(5): y=-.2+.1*i; cyl(.013,.07,(-.07,y,z-.09),BRASS,parent=g,seg=8); cyl(.021,.035,(-.13,y,z),m,(0,R2,0),g,seg=10); tor(.02,.005,(-.13,y,z),m,(0,R2,0),g,12,5)
        for y in(-.24,.24): box((.06,.03,.05),(-.04,y,z),INOX,parent=g,bev=.004)
    return merge(g)
def wc(loc,parent):
    g=empty(loc,0,parent); box((.4,.17,.36),(0,.2,.42),PORC,parent=g,origin='b',bev=.04); box((.42,.19,.035),(0,.2,.775),PORC,parent=g,origin='b',bev=.012); [cyl(.024,.012,(s*.027,.2,.81),CHROME,parent=g,seg=18) for s in(-1,1)]
    o=cyl(.12,.38,(0,-.05,0),PORC,parent=g,r2=.185,seg=36); o.scale=(.95,1.25,1); o=tor(.165,.028,(0,-.07,.39),PORC,(0,0,0),g,40,8); o.scale=(1,1.28,1); o=cyl(.19,.02,(0,-.07,.415),PORC,parent=g,seg=40); o.scale=(1,1.28,1); box((.3,.03,.03),(0,.12,.43),CHROME,parent=g)
    cyl(.012,.3,(.24,.24,.18),HOSE,(0,.12,0),g,seg=8); cyl(.02,.05,(.24,.28,.16),CHROME,(R2,0,0),g,seg=10); [cyl(.014,.012,(s*.1,-.02,.04),CHROME,(0,s*R2,0),g,seg=10) for s in(-1,1)]; return merge(g)
def basin(loc,parent):
    """wall basin with mixer tap, trap and angle valves, facing -x"""
    g=empty(loc,0,parent); box((.42,.52,.13),(-.21,0,0),PORC,parent=g,bev=.045); o=cyl(.15,.004,(-.23,0,.064),mat('bowl','#dfe3e6',.2),parent=g,seg=32); o.scale=(1,1.25,1); cyl(.02,.004,(-.23,0,.068),CHROME,parent=g,seg=16)
    cyl(.02,.15,(-.06,0,.06),CHROME,parent=g,seg=16); cyl(.013,.15,(-.06,0,.18),CHROME,(0,-R2-.25,0),g,seg=12); box((.07,.018,.012),(-.05,0,.225),CHROME,(0,-.3,0),g,bev=.004)
    cyl(.018,.2,(-.21,0,-.26),CHROME,parent=g,seg=12); cyl(.035,.09,(-.21,0,-.3),CHROME,parent=g,seg=16); cyl(.017,.2,(-.2,0,-.24),CHROME,(0,R2,0),g,seg=12)
    for y,m in((-.1,PXB),(.1,PXR)): cyl(.016,.05,(-.0,y,-.3),CHROME,(0,-R2,0),g,seg=10); cyl(.009,.3,(-.05,y,-.3),HOSE,(0,-.05,0),g,seg=8); cyl(.016,.012,(-.055,y,-.3),m,(0,-R2,0),g,seg=10)
    return merge(g)
def floordrain(loc,parent):
    g=empty(loc,0,parent); box((.2,.2,.012),(0,0,0),INOX,parent=g,bev=.003); [box((.15,.01,.004),(0,-.06+.024*i,.007),BLACK,parent=g,bev=0) for i in range(6)]; return merge(g)
def testpump(loc,rot,parent):
    """hand test pump with its manometer"""
    g=empty(loc,rot,parent); box((.62,.3,.2),(0,0,.0),PXR,parent=g,origin='b',bev=.02); box((.57,.25,.01),(0,0,.196),mat('watr','#5aa9d8',.05),parent=g,bev=0); cyl(.035,.34,(-.1,0,.1),INOX,parent=g,seg=18); cyl(.016,.14,(-.1,0,.44),CHROME,parent=g,seg=12)
    box((.72,.03,.03),(.18,0,.58),INOX,(0,-.12,0),g,bev=.006); cyl(.022,.16,(.44,0,.61),BLACK,(0,R2,0),g,seg=12); cyl(.02,.24,(-.24,0,.18),BRASS,parent=g,seg=10); merge(g)
    h=empty((-.24,0,.62),0,g); tor(.175,.016,(0,0,0),INOX,(R2,0,0),h,44,8); cyl(.172,.05,(0,.03,0),INOX,(R2,0,0),h,seg=44); cyl(.166,.008,(0,-.018,0),PAPER,(R2,0,0),h,seg=44)
    for i in range(21):
        a=-2.2+4.4*i/20; big=i%5==0; box((.007 if big else .004,.003,.03 if big else .016),(.142*math.sin(a),-.03,.142*math.cos(a)),BLACK if i<15 else RED,(0,a,0),h,bev=0)
        if big: text(str(i//5*4),(.102*math.sin(a),-.031,.102*math.cos(a)),.034,BLACK,(R2,0,0),ext=.001,parent=h)
    text('bar',(0,-.031,-.075),.036,BLACK,(R2,0,0),ext=.001,parent=h); merge(h)
    nd=empty((0,-.038,0),0,h); box((.009,.004,.13),(0,0,-.02),PXR,parent=nd,origin='b',bev=0); cyl(.014,.012,(0,0,0),BLACK,(R2,0,0),nd,seg=14); return g,nd
def hoserun(parent,a,b,m,r=.014,sag=.12,n=9):
    p=[Vector(a).lerp(Vector(b),i/n)-Vector((0,0,sag*math.sin(P*i/n))) for i in range(n+1)]
    for u,v in zip(p,p[1:]): cyl(r,(v-u).length*1.04,u,m,(v-u).to_track_quat('Z','Y').to_euler(),parent,seg=8)
def espresso(loc,parent):
    """two-group commercial espresso machine, facing -y"""
    g=empty(loc,0,parent); w=.84
    for x in(-.34,.34):
        for y in(-.17,.17): cyl(.022,.05,(x,y,0),BLACK,parent=g,seg=12)
    box((w,.5,.1),(0,0,.05),INOX,parent=g,origin='b',bev=.012); box((w-.08,.24,.012),(0,-.15,.152),BLACK,parent=g,bev=0); [box((w-.1,.008,.01),(0,-.255+.022*i,.16),CHROME,parent=g,bev=0) for i in range(10)]
    box((w,.27,.28),(0,.11,.15),INOX,parent=g,origin='b',bev=.012); box((w-.1,.012,.22),(0,-.03,.18),MATB,parent=g,origin='b',bev=0); box((w,.46,.15),(0,-.0,.42),MATB,parent=g,origin='b',bev=.03)
    [box((.03,.5,.5),(s*(w/2+.005),0,.06),WOODD,parent=g,origin='b',bev=.012) for s in(-1,1)]
    text('RIWAQ',(0,-.236,.525),.05,CHROME,ext=.003,parent=g)
    for s in(-1,1):
        x=s*.2; cyl(.047,.07,(x,-.13,.35),CHROME,parent=g,seg=28); cyl(.056,.025,(x,-.13,.335),CHROME,parent=g,seg=28); cyl(.04,.045,(x,-.13,.29),INOX,parent=g,seg=24)      # group head, portafilter
        cyl(.012,.06,(x,-.16,.31),CHROME,(R2,0,0),g,seg=10); cyl(.019,.15,(x,-.2,.31),BLACK,(R2+.12,0,0),g,r2=.016,seg=14); [cyl(.007,.03,(x+q*.014,-.13,.262),CHROME,parent=g,seg=8) for q in(-1,1)]
        [cyl(.0022,.05,(x+q*.014,-.13,.215),COFFEE,parent=g,seg=6) for q in(-1,1)]; cup((x,-.13,.166),g,None,.85)
        for i in range(4): cyl(.0105,.006,(x-.045+.03*i,-.232,.465),CHROME,(R2,0,0),g,seg=12); cyl(.006,.008,(x-.045+.03*i,-.232,.465),LEDW if i==1 else MATB,(R2,0,0),g,seg=10)
        xs=s*.365; cyl(.026,.05,(xs,-.23,.47),BLACK,(R2,0,0),g,seg=18); cyl(.008,.25,(xs,-.2,.42),CHROME,(P-.18,0,0),g,seg=10); ball(.012,(xs,-.243,.172),CHROME,g,seg=8)
    for i in(-1,1): cyl(.03,.012,(i*.035,-.228,.465),CHROME,(R2,0,0),g,seg=24); cyl(.025,.014,(i*.035,-.229,.465),PAPER,(R2,0,0),g,seg=24); box((.003,.004,.02),(i*.035,-.246,.472),RED,(0,.6*i,0),g,bev=0)
    box((w-.1,.01,.008),(0,-.225,.418),LEDW,parent=g,bev=0)
    for y in(-.2,.2): cyl(.006,w-.04,(-w/2+.02,y,.62),CHROME,(0,R2,0),g,seg=8)
    for x in(-.4,.4): cyl(.006,.4,(x,-.2,.62),CHROME,(-R2,0,0),g,seg=8); [cyl(.006,.05,(x,y,.57),CHROME,parent=g,seg=8) for y in(-.2,.2)]
    for i in range(6):
        for j in range(3): cyl(.028,.055,(-.31+.125*i,-.12+.12*j,.572),PORC,parent=g,r2=.038,seg=16)
    p=empty((.33,-.12,.166),0,g); cyl(.045,.1,(0,0,0),CHROME,parent=p,r2=.036,seg=20); tor(.03,.006,(.05,0,.055),CHROME,(R2,0,0),p,16,6); return merge(g)
def grinder(loc,parent,body=None):
    g=empty(loc,0,parent); b=body or MATB; box((.17,.27,.035),(0,0,0),b,parent=g,origin='b',bev=.012); box((.15,.16,.3),(0,.045,.03),b,parent=g,origin='b',bev=.03); box((.16,.2,.09),(0,.01,.3),b,parent=g,origin='b',bev=.03)
    box((.085,.006,.05),(0,-.093,.345),SCREEN,parent=g,bev=0); box((.05,.07,.05),(0,-.07,.27),CHROME,parent=g,bev=.008); [cyl(.006,.1,(s*.03,-.02,.18),CHROME,(R2,0,0),g,seg=8) for s in(-1,1)]; tor(.035,.006,(0,-.1,.18),CHROME,(0,0,0),g,20,6); cyl(.03,.02,(.082,.02,.35),CHROME,(0,R2,0),g,seg=16)
    cyl(.05,.045,(0,.01,.385),BLACK,parent=g,r2=.06,seg=24); cyl(.06,.14,(0,.01,.43),COFFEE,parent=g,r2=.082,seg=24)
    r=random.Random(5); [ball(.013,(.06*math.cos(a),.01+.06*math.sin(a),.57+r.uniform(0,.01)),COFFEE if i%2 else CHOC,g,(1,.7,.6),seg=8) for i,a in enumerate([i*.52 for i in range(12)])]; [ball(.013,(r.uniform(-.045,.045),.01+r.uniform(-.045,.045),.578),COFFEE,g,(1,.7,.6),seg=8) for _ in range(12)]
    tor(.092,.004,(0,.01,.63),BLACK,(0,0,0),g,28,5); cyl(.095,.018,(0,.01,.63),BLACK,parent=g,seg=28); cyl(.02,.02,(0,.01,.648),BLACK,parent=g,seg=14); merge(g); o=cyl(.063,.2,(0,.01,.43),GLASS,parent=g,r2=.093,seg=28); return g
def fridge(loc,parent):
    """glass-door display fridge, facing -y"""
    g=empty(loc,0,parent); w,d,h=.6,.5,1.9
    for s in(-1,1): box((.03,d,h),(s*(w/2-.015),0,0),MATB,parent=g,origin='b',bev=.006)
    box((w,.03,h),(0,d/2-.015,0),MATB,parent=g,origin='b'); box((w,d,.2),(0,0,h-.2),MATB,parent=g,origin='b',bev=.006); box((w,d,.22),(0,0,0),MATB,parent=g,origin='b',bev=.006); box((w-.06,.01,h-.44),(0,d/2-.036,.22),mat('frin','#dfeaf5',.5,emit=.45),parent=g,origin='b',bev=0)
    box((w-.05,.006,.13),(0,-d/2-.003,h-.17),SLEEVE,parent=g,origin='b',bev=0); text('COLD DRINKS',(0,-d/2-.008,h-.105),.062,LEDW,ext=.002,parent=g)
    [box((w-.1,.006,.01),(0,-d/2-.003,.05+.024*i),INOX,parent=g,bev=0) for i in range(6)]; box((.09,.006,.035),(.2,-d/2-.004,.195),BLACK,parent=g,bev=0); text('3°C',(.2,-d/2-.008,.195),.028,LAMP[2],ext=.001,parent=g)
    [box((.012,.02,h-.46),(s*(w/2-.045),-d/2+.05,.23),LEDW,parent=g,origin='b',bev=0) for s in(-1,1)]
    cols=[(mat('jo','#f59a23',.2),ORG),(mat('jg','#6fae3a',.2),LEAF),(mat('jr','#c22f3b',.2),RED),(mat('jw','#bfe2f2',.1),LBL),(MILK,LBL)]
    for k in range(4):
        z=.24+.36*k; [cyl(.004,w-.08,(-w/2+.04,-d/2+.08+.05*i,z),CHROME,(0,R2,0),g,seg=6) for i in range(7)]; box((w-.07,.012,.035),(0,-d/2+.06,z+.005),PAPER,parent=g,bev=0)
        for i in range(6):
            c,l=cols[(i//2+k)%5]; x=-.2+.08*i
            for y in(-d/2+.12,-d/2+.21): cyl(.03,.15,(x,y,z+.006),c,parent=g,seg=14); cyl(.03,.04,(x,y,z+.156),c,parent=g,r2=.012,seg=14); cyl(.014,.025,(x,y,z+.196),l,parent=g,seg=10); cyl(.0308,.06,(x,y,z+.05),PAPER,parent=g,seg=14)
    for s in(-1,1): box((.04,.03,h-.42),(s*(w/2-.02),-d/2-.02,.21),MATB,parent=g,origin='b',bev=.005); box((w,.03,.04),(0,-d/2-.02,h/2+.005+s*(h-.46)/2),MATB,parent=g,bev=.005)
    cyl(.01,.5,(-w/2+.03,-d/2-.07,.8),CHROME,parent=g,seg=10); [cyl(.007,.04,(-w/2+.03,-d/2-.03,z),CHROME,(R2,0,0),g,seg=8) for z in(.84,1.26)]
    merge(g); box((w-.08,.008,h-.46),(0,-d/2-.02,.23),GLASS,parent=g,origin='b',bev=0); return g
def possys(loc,parent):
    """till: touch terminal, card reader, receipt printer; cashier on +y, customer on -y"""
    g=empty(loc,0,parent); box((.24,.2,.02),(0,0,0),MATB,parent=g,origin='b',bev=.008); box((.05,.04,.16),(0,-.02,.02),INOX,(-.18,0,0),g,origin='b',bev=.006); box((.37,.022,.25),(0,-.01,.13),MATB,(-.28,0,0),g,origin='b',bev=.008)
    s=empty((0,-.01,.13),(-.28,0,0),g); box((.345,.003,.22),(0,.0125,.015),PAPER,parent=s,origin='b',bev=0); [box((.06,.003,.045),(-.13+.068*i,.0145,.05+.055*j),[ORG,LBL,LEAF,PXR,YEL][(i*2+j)%5],parent=s,bev=0) for i in range(4) for j in range(3)]; box((.06,.003,.16),(.14,.0145,.11),mat('gr2','#d8dde4',.6),parent=s,bev=0)
    box((.16,.012,.09),(0,-.03,.2),MATB,(-.2,0,0),g,bev=.006); box((.14,.003,.07),(0,-.038,.2),SCREEN,(-.2,0,0),g,bev=0)
    c=empty((.31,-.12,.0),(.5,0,.15),g); box((.085,.17,.03),(0,0,.03),MATB,parent=c,bev=.012); box((.065,.05,.004),(0,.045,.047),SCREEN,parent=c,bev=0); [box((.016,.014,.005),(-.022+.022*(i%3),.0-.02*(i//3),.047),[PAPER,PAPER,PAPER][i%3] if i<9 else [RED,YEL,LEAF][i%3],parent=c,bev=.002) for i in range(12)]; box((.054,.085,.002),(0,-.11,.035),SLEEVE,parent=c,bev=0)
    p=empty((.34,.12,0),0,g); box((.15,.19,.13),(0,0,0),MATB,parent=p,origin='b',bev=.015); box((.08,.002,.11),(0,.03,.12),PAPER,(.25,0,0),p,origin='b',bev=0); [box((.05 if i%2 else .065,.002,.004),(0,.026+.0015*i,.2-.014*i),BLACK,(.25,0,0),p,bev=0) for i in range(5)]
    return merge(g)
def barsink(loc,parent):
    g=empty(loc,0,parent); box((.36,.3,.012),(0,0,.0),INOX,parent=g,bev=.004); box((.3,.22,.003),(0,-.01,.007),mat('sinkd','#5b6066',.35,metal=.8),parent=g,bev=0); cyl(.02,.004,(0,-.01,.009),CHROME,parent=g,seg=16)
    cyl(.018,.05,(0,.12,.0),CHROME,parent=g,seg=16); cyl(.01,.26,(0,.12,.04),CHROME,parent=g,seg=12)
    p=[(0,.12-.08*(1-math.cos(a)),.3+.08*math.sin(a)) for a in [i*P/8 for i in range(9)]]; [cyl(.01,(Vector(b)-Vector(a)).length*1.06,a,CHROME,(Vector(b)-Vector(a)).to_track_quat('Z','Y').to_euler(),g,seg=10) for a,b in zip(p,p[1:])]; cyl(.013,.05,(0,-.04,.255),CHROME,parent=g,seg=12); box((.07,.014,.01),(.045,.12,.055),CHROME,parent=g,bev=.003)
    cyl(.028,.13,(.15,.11,0),TEALX,parent=g,seg=14); cyl(.006,.05,(.15,.11,.13),CHROME,parent=g,seg=8); return merge(g)
def knockbox(loc,parent):
    g=empty(loc,0,parent); cyl(.065,.12,(0,0,0),MATB,parent=g,r2=.075,seg=24); tor(.074,.006,(0,0,.12),RUB,(0,0,0),g,24,6); cyl(.012,.14,(-.07,0,.1),RUB,(0,R2,0),g,seg=10); cyl(.03,.02,(.13,0,0),CHROME,parent=g,seg=18); cyl(.012,.06,(.13,0,.02),WOODD,parent=g,r2=.018,seg=12); return merge(g)
def pastry(kind,parent,loc):
    g=empty(loc,0,parent)
    if kind==0: # croissant
        for i in range(9): a=-1.25+2.5*i/8; r=.017+.021*math.cos(a*1.05); o=ball(r,(.062*math.sin(a),.062*math.cos(a)-.05,r*.9),CRUST if i%2 else PASTRY,g,(.62,1.05,.95),seg=12); o.rotation_euler=(0,0,-a)
        g.scale=(.74,)*3; g.rotation_euler=(0,0,.5)
    elif kind==1: # glazed doughnut
        tor(.036,.02,(0,0,.02),CRUST,(0,0,0),g,28,10); o=tor(.036,.0195,(0,0,.026),PINK if loc[0]>9 else CHOC,(0,0,0),g,28,10); o.scale=(1,1,.8); r=random.Random(int(loc[0]*99)); [box((.009,.003,.003),(.036*math.cos(a),.036*math.sin(a),.0435),[YEL,PAPER,LBL][i%3],r.random()*3,g,bev=0) for i,a in enumerate([k*.7 for k in range(9)])]
    elif kind==2: # muffin
        cyl(.026,.045,(0,0,0),KRAFT,parent=g,r2=.037,seg=20); ball(.045,(0,0,.05),CRUST,g,(1,1,.75),seg=16); r=random.Random(3); [ball(.006,(.03*math.cos(a),.03*math.sin(a),.071),CHOC,g,seg=6) for a in [k*1.05 for k in range(6)]]; ball(.006,(0,0,.083),CHOC,g,seg=6)
    else: # slice of layered cake
        for i,m in enumerate((CHOC,PAPER,CHOC,PAPER)): box((.055,.09,.017),(0,0,.017*i),m,parent=g,origin='b',bev=.002)
        ball(.012,(0,.02,.078),RED,g,seg=10)
    return merge(g)
def coffeebag(loc,rot,parent,c=None,label='RIWAQ'):
    g=empty(loc,rot,parent); c=c or MATB; box((.2,.12,.3),(0,0,0),c,parent=g,origin='b',bev=.028); box((.19,.03,.05),(0,0,.28),c,parent=g,origin='b',bev=.004); box((.2,.036,.012),(0,0,.325),KRAFT,parent=g,bev=.002); box((.13,.004,.13),(0,-.06,.08),PAPER,parent=g,origin='b',bev=0); text(label,(0,-.064,.165),.034,NAVY,ext=.001,parent=g); text('COFFEE BEANS',(0,-.064,.125),.015,BLACK,ext=.001,parent=g); cyl(.011,.004,(0,-.06,.25),INOX,(R2,0,0),g,seg=12); return merge(g)
def milkcrate(loc,rot,parent):
    g=empty(loc,rot,parent); w,d=.42,.3
    for z in(.0,.08,.16): [box((w,.014,.035),(0,s*d/2,z),LBL,parent=g,origin='b',bev=.003) for s in(-1,1)]; [box((.014,d,.035),(s*w/2,0,z),LBL,parent=g,origin='b',bev=.003) for s in(-1,1)]
    [box((.03,.03,.2),(a*w/2,b*d/2,0),LBL,parent=g,origin='b',bev=.004) for a in(-1,1) for b in(-1,1)]; box((w,d,.012),(0,0,0),LBL,parent=g,origin='b')
    for i in range(4):
        for j in range(3): x,y=-.15+.1*i,-.09+.09*j; box((.075,.075,.2),(x,y,.014),MILK,parent=g,origin='b',bev=.006); box((.077,.077,.05),(x,y,.07),SLEEVE,parent=g,origin='b',bev=0); box((.07,.02,.035),(x,y,.21),MILK,parent=g,origin='b',bev=.004); cyl(.014,.018,(x,y-.03,.205),RED,parent=g,seg=10)
    return merge(g)
def cupstack(loc,parent,n=7):
    g=empty(loc,0,parent); [cyl(.041,.085,(0,0,.011*i),PAPER,parent=g,r2=.03,seg=18) for i in range(n)]; cyl(.0395,.045,(0,0,.02+.011*n-.011),SLEEVE,parent=g,r2=.034,seg=18); return merge(g)
def syrup(loc,parent,c):
    g=empty(loc,0,parent); cyl(.032,.18,(0,0,0),c,parent=g,seg=16); cyl(.032,.05,(0,0,.18),c,parent=g,r2=.013,seg=16); cyl(.013,.03,(0,0,.23),BLACK,parent=g,seg=10); cyl(.004,.05,(0,0,.26),BLACK,parent=g,seg=6); box((.012,.06,.01),(0,-.02,.31),BLACK,parent=g,bev=.003); cyl(.0328,.08,(0,0,.05),PAPER,parent=g,seg=16); return merge(g)
def toolbox(loc,rot,parent):
    g=empty(loc,rot,parent); box((.5,.24,.16),(0,0,0),PXR,parent=g,origin='b',bev=.012); box((.46,.2,.004),(0,0,.161),BLACK,parent=g,bev=0); [box((.02,.03,.12),(s*.24,0,.15),INOX,parent=g,origin='b',bev=.003) for s in(-1,1)]; cyl(.012,.5,(-.25,0,.27),BLACK,(0,R2,0),g,seg=10); [box((.06,.004,.04),(s*.13,-.121,.11),INOX,parent=g,bev=.003) for s in(-1,1)]
    cyl(.012,.26,(-.12,.04,.17),INOX,(0,1.2,.2),g,seg=8); cyl(.016,.1,(-.2,-.04,.17),YEL,(0,1.35,.1),g,seg=10); box((.3,.03,.012),(.05,-.05,.175),INOX,.15,g,bev=.003); return merge(g)
def drill(loc,rot,parent):
    g=empty(loc,rot,parent); cyl(.035,.17,(-.08,0,.17),TEALX,(0,R2,0),g,seg=18); cyl(.027,.05,(.09,0,.17),BLACK,(0,R2,0),g,r2=.018,seg=16); cyl(.005,.1,(.13,0,.17),INOX,(0,R2,0),g,seg=8); box((.042,.04,.13),(-.04,0,.08),MATB,(0,.15,0),g,bev=.012); box((.1,.065,.05),(-.05,0,.0),MATB,parent=g,origin='b',bev=.01); box((.015,.02,.03),(-.005,0,.125),PXR,parent=g,bev=.004); return merge(g)
