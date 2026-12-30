"""Elite Mall around the café: neighbour units, main mall block behind, entrance, totem, forecourt. The café keeps its own one-floor unit."""
from lib import *
W=2.8
STONE=mat('mstone','#d9d2c6',.75,noise='#cdc5b7',scale=2); STONE2=mat('mstone2','#b9ac98',.75); MDARK=mat('mdark','#2a2f38',.45); MFR=mat('mframe','#3a4049',.4,metal=.4)
MGL=mat('mglass','#54708c',.12,emit=.10); MWIN=mat('mwin','#ffe0ae',.5,emit=.75); MROOF=mat('mroof','#a4a6ac',.9); MAC=mat('mac','#c9ccd1',.6); GOLD=mat('mgold','#ffcf7a',.35,emit=2.6); MW=mat('mwhite','#ffffff',.5,emit=1.4)
PAV2=mat('mpave2','#9a9aa2',.85); MLED=mat('mled','#ffe2b0',emit=3); MLEAF=mat('mleaf','#4f9a45',.8); MWOOD=mat('mwood','#9a6a40',.7)
def shopunit(g,x,w,name,c,seed):
    """one ground-floor mall shop, same parapet line as the café"""
    C=mat('mshop%d'%seed,c,.6)
    box((w-.04,7.2,W+.2),(x,3.6,0),STONE,parent=g,origin='b',bev=.01); box((w-.04,7.2,.06),(x,3.6,W+.2),MROOF,parent=g,origin='b',bev=0)
    box((w,.3,.95),(x,-.05,W-.1),STONE,parent=g,origin='b'); box((w-.8,.08,.62),(x,-.24,W+.06),C,parent=g,origin='b'); text(name,(x,-.30,W+.36),.42,MW,parent=g,ext=.02)
    for y0 in(.1,7.1): box((w,.2,.5),(x,y0,W+.2),STONE,parent=g,origin='b')
    box((w-.7,.05,W-.42),(x,-.02,.22),MWIN,parent=g,origin='b',bev=0); r=random.Random(seed)
    for i in range(9): # goods on display behind the glass
        box((r.uniform(.25,.5),.03,r.uniform(.3,1.0)),(x-w/2+.75+i*(w-1.5)/8,-.055,.3),[C,MWOOD,MDARK,STONE2][i%4],parent=g,origin='b',bev=0)
    n=4
    for i in range(n+1): box((.07,.1,W-.4),(x-(w-.7)/2+i*(w-.7)/n,-.1,.2),MFR,parent=g,origin='b',bev=0)
    box((w-.7,.1,.07),(x,-.1,2.05),MFR,parent=g,origin='b',bev=0); box((w-.7,.14,.22),(x,-.08,0),STONE2,parent=g,origin='b')
    for s in(-1,1): box((.36,.3,W),(x+s*(w/2-.18),-.05,0),STONE2,parent=g,origin='b')
    box((w-.7,.75,.07),(x,-.5,W-.16),C,parent=g,origin='b'); box((w-.8,.04,.03),(x,-.86,W-.19),MLED,parent=g,bev=0)
    for a,b in((-1.4,2.2),(1.2,4.6)): box((.9,.9,.7),(x+a,b,W+.26),MAC,parent=g,origin='b'); cyl(.32,.05,(x+a,b,W+.96),MDARK,parent=g)
def mainblock(g):
    """main mall building behind the shop row"""
    X0,X1,Y=-23,33,13.0; cx=(X0+X1)/2; L=X1-X0; H=8.6
    box((L,12,H),(cx,Y+6,0),STONE,parent=g,origin='b',bev=.02); box((L+.6,.5,.35),(cx,Y-.05,H),STONE2,parent=g,origin='b'); box((L,.12,.16),(cx,Y-.1,4.15),STONE2,parent=g)
    n=int(L/2.8)
    for i in range(n):
        x=X0+1.4+2.8*i; 
        for z in(4.7,6.7): box((2.1,.1,1.45),(x,Y-.02,z),MWIN if (i*7+int(z))%3==0 else MGL,parent=g,origin='b',bev=0); box((.06,.16,1.45),(x,Y-.04,z),MFR,parent=g,origin='b',bev=0)
    for i in range(6): x=X0+5+9*i; box((2.4,1.6,1.1),(x,Y+6,H),MAC,parent=g,origin='b')
def entrance(g,x):
    """glazed mall gate, taller than the shops"""
    box((6.2,7,7.2),(x,3.7,0),STONE,parent=g,origin='b'); box((6.24,.2,7.24),(x,.24,0),MDARK,parent=g,origin='b'); [box((.05,6.4,.05),(x-3.12,3.9,z),STONE2,parent=g,bev=0) for z in(1.6,3.2)]; box((.12,6.4,2.0),(x-3.12,3.75,4.6),MDARK,parent=g,origin='b'); text('ELITE MALL',(x-3.2,3.75,5.6),1.35,GOLD,(math.pi/2,0,-math.pi/2),parent=g,ext=.05);  # the mall name: on the gate building, past the side passage
    box((5.4,.1,5.2),(x,.16,.0),MWIN,parent=g,origin='b',bev=0)
    for i in range(7): box((.07,.12,5.2),(x-2.7+.9*i,.1,0),MFR,parent=g,origin='b',bev=0)
    for z in(2.4,3.8,5.2): box((5.4,.12,.07),(x,.1,z),MFR,parent=g,bev=0)
    box((6.2,1.6,.2),(x,-.6,2.55),MDARK,parent=g,origin='b'); box((6.0,.04,.04),(x,-1.42,2.6),MLED,parent=g,bev=0); text('ELITE MALL',(x,.02,6.2),.95,GOLD,parent=g,ext=.04)
def totem(g,x,y):
    box((1.35,.42,.25),(x,y,-.09),STONE2,parent=g,origin='b'); box((1.1,.26,3.9),(x,y,.1),MDARK,parent=g,origin='b'); box((1.14,.3,.06),(x,y,4.0),MLED,parent=g,origin='b',bev=0)
    text('ELITE',(x,y-.14,3.2),.36,GOLD,parent=g,ext=.01); text('MALL',(x,y-.14,2.82),.36,GOLD,parent=g,ext=.01)
    for i,s in enumerate(['Shops','Food','Services','Parking']): box((.86,.02,.3),(x,y-.135,2.05-.42*i),MFR,parent=g,origin='b',bev=0); text(s,(x,y-.15,2.2-.42*i),.17,MW,parent=g,ext=.004)
def forecourt(g):
    box((60,2.55,.2),(5,-1.42,-.195),mat('mpave','#bdbbbd',.85),parent=g,bev=0)
    for i in range(24):
        x=-24+2.4*i
        if not -.6<x<10.6: box((.12,2.5,.012),(x,-1.42,-.09),PAV2,parent=g,bev=0)
    for x in(-6.8,-13,21,27):
        cyl(.05,3.1,(x,-2.35,-.09),MDARK,parent=g,seg=10); ball(.17,(x,-2.35,3.1),MW,g,seg=12)
    for x in(-9.9,-3.6,18.2):
        box((1.9,.5,.42),(x,-2.2,-.09),STONE2,parent=g,origin='b'); [ball(.3,(x-.65+.43*i,-2.2,.48),MLEAF,g,(1,.8,.85),seg=10) for i in range(4)]
def build(site):
    g=empty((0,0,0),0,site,'mall')
    for i,(x,n,c) in enumerate([(-3.6,'Bookstore','#2f5d8a'),(-9.8,'Pharmacy','#2f8a5f'),(-16,'Fashion','#8a3f5c'),(23.8,'Flowers','#7a5aa0'),(30,'Optics','#b0703a')]): shopunit(g,x,6.18,n,c,i)
    mainblock(g); entrance(g,17.6); forecourt(g); totem(g,12.7,-1.75)
    # the block never darkens or tints the café interior: seen directly, in glass and in reflections only
    for o in tree(g):
        if o.type=='MESH': o.visible_shadow=False; o.visible_diffuse=False
    return g
