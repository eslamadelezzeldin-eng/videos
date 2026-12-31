from lib import *
P=math.pi
WOOD=mat('wood','#d8b07e',.45,noise='#bf9160',kind='wood',scale=3); WOODD=mat('woodd','#a87a50',.5,noise='#8a5f3c',kind='wood',scale=3)
NAVY=mat('navy','#1f4a94',.75); YEL=mat('yel','#f4b41f',.7); DARK=mat('dark','#252b38',.45); BLACK=mat('black','#15171c',.35)
WHITE=mat('white','#f3efe8',.6); CREAM=mat('cream','#efe6d8',.75); POT=mat('pot','#f5f3ef',.35); SOIL=mat('soil','#3b2a1e',.95)
LEAF=mat('leaf','#3f9a3a',.5); LEAF2=mat('leaf2','#2c7a34',.5); STEEL=mat('steel','#c3c9d0',.28,metal=.9); GALV=mat('galv','#cfd6dc',.38,metal=.55)
GLASS=mat('glass','#eaf6fa',kind='glass'); LED=mat('led','#ffc66b',emit=9); LEDW=mat('ledw','#ffe2b0',emit=5); MARBLE=mat('marble','#f4f1ec',.2,noise='#9aa0a8',kind='marble',scale=2.5)
COPPER=mat('copper','#c8703a',.3,metal=.9); ORG=mat('org','#ff8a1c',.5,emit=.5); BLUE=mat('blue','#1f86ff',.4,emit=.35); RED=mat('red','#ef3b32',.4,emit=.35); GREY=mat('grey','#8f959c',.6)
SKIN=[mat('skin%d'%i,c,.65) for i,c in enumerate(['#e0a87e','#c98a60','#eebd95','#a86f4a'])]; HAIR=[mat('hair%d'%i,c,.8) for i,c in enumerate(['#231a16','#4a2d1c','#171518','#6e4526'])]
HIVIS=mat('hivis','#ff7a1a',.7); LIME=mat('lime','#d4ec2f',.6,emit=.25); HAT=mat('hat','#ffc917',.35); HATW=mat('hatw','#f7f7f5',.35); JEAN=mat('jean','#38507c',.85); SHOE=mat('shoe','#2a2320',.8)
CARD=mat('card','#c79a64',.85); TAPE=mat('tape','#e8d3a8',.6); COFFEE=mat('coffee','#3a2115',.3); PASTRY=mat('pastry','#e09a3e',.6)
SCREEN=mat('screen','#3b7de0',emit=1.6); GOLD=mat('gold','#e2a63c',.22,metal=1)

def plant(loc,s=1,parent=None,seed=1,h=.42):
    r=random.Random(seed); g=empty(loc,r.random()*6,parent); g.scale=(s,)*3
    cyl(.13,.32,(0,0,0),POT,parent=g,r2=.185); cyl(.165,.01,(0,0,.315),SOIL,parent=g)
    for i in range(17):
        a=i*2.4; tilt=.18+.75*(i/17); L=h*(1.25-.35*i/17)
        k=('leaf',round(L,3),round(tilt,3))
        if k not in __import__('lib')._mesh:
            v=[];f=[]
            for j in range(6):
                u=j/5; w=.055*math.sin(P*min(1,u*.93+.07))**.8*(1.0); bend=tilt+u*.8*tilt
                x=L*u*math.sin(bend); z=L*u*math.cos(bend)
                v+=[(x,-w,z+.012),(x,0,z),(x,w,z+.012)]
                if j: b=3*j; f+=[(b-3,b-2,b+1,b),(b-2,b-1,b+2,b+1)]
            me=bpy.data.meshes.new('leaf'); me.from_pydata(v,[],f); [setattr(p,'use_smooth',True) for p in me.polygons]; __import__('lib')._mesh[k]=me
            me.materials.append(LEAF if i%2 else LEAF2)
        o=ob('leaf',__import__('lib')._mesh[k],(0,0,.31),(0,0,a),g)
    return g
def tubchair(loc,rot,m,parent=None):
    g=empty(loc,rot,parent)
    k=('tub',m.name); M=__import__('lib')._mesh
    if k not in M:
        bm=bmesh.new(); N=22; ring=[]
        for i in range(N+1):
            a=-P*.78+ (P*1.56)*i/N; hh=.30+.16*(0.5+.5*math.cos(a)); # back high, arms low
            ca,sa=math.cos(a),math.sin(a)
            pts=[(.22,.05),(.30,.14),(.315,hh),(.285,hh+.025),(.25,hh),(.235,.16)]
            ring.append([bm.verts.new((-r*ca,r*sa,z+.27)) for r,z in pts])
        for i in range(N):
            for j in range(6):
                bm.faces.new((ring[i][j],ring[i+1][j],ring[i+1][(j+1)%6],ring[i][(j+1)%6]))
        bm.faces.new(ring[0]);bm.faces.new(ring[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        me=bpy.data.meshes.new('tub'); bm.to_mesh(me);bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(m); M[k]=me
    ob('tub',M[k],(0,0,0),parent=g); cyl(.26,.13,(0,0,.32),m,parent=g,r2=.25)
    for x,y in((.17,.17),(.17,-.17),(-.17,.17),(-.17,-.17)):
        cyl(.012,.35,(x*1.25,y*1.25,0),WOOD,(( y)*.45,(-x)*.45,0),g,r2=.02,seg=8)
    return g   # faces +x
def officechair(loc,rot,parent=None):
    g=empty(loc,rot,parent); box((.46,.46,.08),(0,0,.46),BLACK,parent=g,bev=.035); box((.07,.42,.52),(-.23,0,.82),BLACK,(0,-.12,0),g,bev=.034)
    cyl(.025,.3,(0,0,.14),STEEL,parent=g,seg=10)
    for i in range(5):
        a=i*P*.4; box((.27,.035,.03),(.13*math.cos(a),.13*math.sin(a),.09),BLACK,a,g); ball(.032,(.25*math.cos(a),.25*math.sin(a),.035),BLACK,g,seg=10)
    for y in(-.25,.25): box((.24,.04,.03),(-.02,y,.66),BLACK,parent=g); box((.03,.03,.2),(-.02,y,.56),BLACK,parent=g)
    return g
def laptop(loc,rot,parent=None):
    g=empty(loc,rot,parent); box((.24,.34,.015),(0,0,.01),STEEL,parent=g,bev=.004); box((.012,.34,.23),(-.15,0,.12),DARK,(0,-.28,0),g,bev=.004); box((.006,.31,.2),(-.141,0,.12),SCREEN,(0,-.28,0),g,bev=0); box((.13,.29,.004),(.01,0,.02),BLACK,parent=g,bev=0)
    return g
def cup(loc,parent=None,m=None,s=1):
    g=empty(loc,0,parent); g.scale=(s,)*3; cyl(.03,.065,(0,0,0),m or WHITE,parent=g,r2=.042,seg=14); cyl(.036,.003,(0,0,.063),COFFEE,parent=g,seg=14); cyl(.065,.008,(0,0,-.004),m or WHITE,parent=g,seg=16); return g
def booth(loc,parent=None):
    g=empty(loc,0,parent)  # along left wall, desk faces -x
    box((.75,1.0,.04),(.42,0,.74),WOOD,parent=g); 
    # curved divider
    k='divider'; M=__import__('lib')._mesh
    if k not in M:
        bm=bmesh.new(); pr=[(0,0),(.95,0),(.95,.95)]+[(.95-.45*(1-math.cos(a)),.95+.45*math.sin(a)) for a in [i*P/16 for i in range(1,9)]]+[(0,1.4)]
        a=[bm.verts.new((x,-.02,z)) for x,z in pr]; b=[bm.verts.new((x,.02,z)) for x,z in pr]
        bm.faces.new(a); bm.faces.new(b[::-1])
        for i in range(len(pr)): bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(k); bm.to_mesh(me); bm.free(); me.materials.append(WOOD); M[k]=me
    ob('div',M[k],(0.02,.5,0),parent=g)
    box((.2,.9,.03),(.12,0,1.15),WOOD,parent=g); box((.02,.86,.015),(.2,0,1.13),LED,parent=g,bev=0)
    laptop((.42,0,.76),0,g); plant((.13,-.3,1.165),.42,g,3); box((.02,.12,.07),(.03,.3,.9),WHITE,parent=g)
    return g
def roundtable(loc,r=.55,h=.72,parent=None):
    g=empty(loc,0,parent); cyl(r,.045,(0,0,h),WOOD,parent=g,seg=40); cyl(.04,h,(0,0,0),BLACK,parent=g); cyl(.26,.03,(0,0,0),BLACK,parent=g,seg=28); return g
def longtable(loc,L,W,parent=None,rot=0):
    g=empty(loc,rot,parent); box((L,W,.06),(0,0,.73),WOOD,parent=g)
    for x in(-L/2+.12,L/2-.12):
        for y in(-W/2+.1,W/2-.1): box((.06,.06,.7),(x,y,0),WOODD,parent=g,origin='b')
    return g
def simplechair(loc,rot,m,parent=None):
    g=empty(loc,rot,parent); g.scale=(.86,)*3; tubchair((0,0,0),0,m,g); return g
def sofa(loc,rot,parent=None):
    g=empty(loc,rot,parent); w=2.6
    box((w,.85,.22),(0,0,.24),NAVY,parent=g,bev=.06); box((w,.24,.55),(0,.36,.5),NAVY,parent=g,bev=.09)
    for s in(-1,1): box((.22,.88,.45),(s*(w/2-.08),0,.4),NAVY,parent=g,bev=.08)
    for i in range(3): box((.72,.62,.16),(-.74+.74*i,-.06,.42),NAVY,parent=g,bev=.06)
    for i,(x,m) in enumerate([(-.95,NAVY),(-.62,YEL),(.25,WHITE),(.72,YEL),(.98,NAVY)]): box((.4,.13,.38),(x,.14,.68),m,(-.3,.12*(-1)**i,0),g,bev=.06)
    return g
PS=[.86]
def person(loc,rot=0,shirt=NAVY,pants=JEAN,skin=0,hair=0,hat=None,vest=False,apron=None,sit=False,longhair=False,parent=None,s=None):
    """friendly stylised figure; faces +x. returns dict of joints"""
    s=s or PS[0]; g=empty(loc,rot,parent); g.scale=(s,)*3; hip=empty((0,0,.50 if sit else .84),0,g)
    J={'root':g,'hip':hip}; b=empty((0,0,0),0,hip); J['body']=b
    k=ball(.17,(0,0,.30),shirt,b,(.82,1.08,1.75)); ball(.16,(0,0,.03),pants,hip,(.9,1.08,.75))
    if vest:
        ball(.178,(0,0,.31),HIVIS,b,(.84,1.09,1.6)); 
        for z in(.22,.36): cyl(.176,.035,(0,0,z),LIME,parent=b,seg=24).scale=(.86,1.12,1)
    if apron: box((.03,.27,.42),(.135,0,.14),apron,parent=b)
    cyl(.05,.1,(0,0,.56),SKIN[skin],parent=b,seg=12); h=empty((0,0,.76),0,b); J['head']=h
    ball(.155,(0,0,0),SKIN[skin],h,(.95,.95,1.08)); ball(.022,(.152,0,-.02),SKIN[skin],h)
    for y in(-.055,.055): ball(.017,(.138,y,.03),BLACK,h,seg=8)
    if hat: ball(.175,(0,0,.035),hat,h,half=True); cyl(.2,.018,(.03,0,.04),hat,parent=h,seg=24)
    else: ball(.166,(-.018,0,.025),HAIR[hair],h,(1,1,1.05),half=True).rotation_euler=(0,-.42,0)
    if not hat: ball(.152,(-.038,0,.005),HAIR[hair],h,(.95,1.03,.95))
    if longhair and not hat: ball(.14,(-.07,0,-.09),HAIR[hair],h,(.8,1.05,1.3))
    for side,y in(('L',.2),('R',-.2)):
        sh=empty((0,y,.48),0,b); capsule(.052,.23,(0,0,0),HIVIS if vest and False else shirt,parent=sh); el=empty((0,0,-.25),0,sh); capsule(.043,.2,(0,0,0),SKIN[skin],parent=el); ball(.053,(0,0,-.24),SKIN[skin],el,seg=12)
        J['a'+side]=sh;J['e'+side]=el; sh.rotation_euler=((.12 if y>0 else -.12),0,0)
        th=empty((0,y*.45,0),0,hip); capsule(.075,.36,(0,0,0),pants,parent=th); kn=empty((0,0,-.4),0,th); capsule(.06,.32,(0,0,0),pants,parent=kn); box((.24,.1,.08),(.05,0,-.4),SHOE,parent=kn,bev=.035)
        J['l'+side]=th;J['k'+side]=kn
        if sit: th.rotation_euler=(0,-1.5,0); kn.rotation_euler=(0,1.5,0)
    if sit:
        for s_ in 'LR': J['a'+s_].rotation_euler.y=-.55; J['e'+s_].rotation_euler.y=-.95
    return J
def work(J,kind,t0,t1,ph=0,sp=7):
    def f(t):
        if t<t0-.1 or t>t1+.1: return
        s=math.sin((t+ph)*sp); c=math.sin((t+ph)*sp*.5)
        y=lambda k,v: setattr(J[k],'rotation_euler',(J[k].rotation_euler[0],v,J[k].rotation_euler[2]))
        if kind=='up': y('aR',-2.6+.12*s); y('eR',-.3+.15*s); y('aL',-2.4); y('eL',-.4); y('head',-.35)
        if kind=='front': y('aR',-1.3+.12*s); y('eR',-.4+.15*s); y('aL',-1.1); y('eL',-.6)
        if kind=='roll': y('aR',-1.75+.6*c); y('eR',-.2); y('aL',-1.55+.6*c); y('eL',-.35)
        if kind=='down': y('body',.75+.08*c); y('aR',-.9+.25*s); y('aL',-.7-.2*s); y('eR',-.3); y('eL',-.3)
        if kind=='talk': y('aR',-.6+.35*c); y('eR',-1.1+.3*s*.4); y('eL',-.2); y('head',.06*c)
        if kind=='type': y('aR',-.6+.03*s); y('aL',-.6-.03*s); y('head',.18+.03*c)
        if kind=='wave': y('aR',-2.7); J['aR'].rotation_euler.x=-.15+.3*s; y('eR',-.2)
        if kind=='clip': y('aL',-.6); y('eL',-1.2); y('aR',-.7+.05*s); y('eR',-1.0+.08*s); y('head',.25)
        if kind=='clap': y('aR',-.95); y('aL',-.95); y('eR',-1.0); y('eL',-1.0); J['aR'].rotation_euler.x=.12+.18*s; J['aL'].rotation_euler.x=-.12-.18*s
        if kind=='sip': k=clamp(.5+.9*math.sin((t+ph)*1.1)); y('aR',-.6-.5*k); y('eR',-1.0-1.0*k)
    FUNCS.append(f)
def walk(J,pts,z=0):
    """pts [(t,x,y)]"""
    def f(t):
        p=path(pts,t); q=path(pts,t+.05); d=q-p; v=d.length/.05; J['root'].location=(p.x,p.y,(z if p.y>-.3 else -.09)+abs(math.sin(t*7))*.025*min(1,v))
        if v>.05: J['root'].rotation_euler.z=math.atan2(d.y,d.x)
        if t>pts[-1][0]+.3: return
        a=.6*min(1,v)*math.sin(t*7)
        for k,sg in(('lL',1),('lR',-1),('aL',-1),('aR',1)): J[k].rotation_euler.y=sg*a
        J['kL'].rotation_euler.y=max(0,a)*.9; J['kR'].rotation_euler.y=max(0,-a)*.9
    FUNCS.append(f)
def ladder(loc,rot,h=2,parent=None):
    g=empty(loc,rot,parent)
    for sx in(-1,1):
        for y in(-.22,.22): box((.04,.03,h),(sx*.38,y,0),YEL,(0,-sx*.19,0),g,origin='b')
        for i in range(1,7):
            z=h*i/7; box((.05,.44,.025),(sx*(.38-z*.19),0,z*.98),STEEL,parent=g)
    box((.2,.46,.05),(0,0,h*.985),STEEL,parent=g); return g
def carton(loc,s,rot=0,parent=None):
    g=empty(loc,rot,parent); box((s,s*.8,s*.7),(0,0,0),CARD,parent=g,origin='b'); box((s*1.005,.07,s*.705),(0,0,0),TAPE,parent=g,origin='b',bev=.002); return g
def truck(loc,parent=None):
    g=empty(loc,0,parent); box((3.4,1.7,1.75),(-.6,0,.55),WHITE,parent=g,origin='b',bev=.05); box((1.2,1.6,1.25),(1.8,0,.45),NAVY,parent=g,origin='b',bev=.16)
    box((.1,1.4,.5),(2.36,0,1.12),BLACK,parent=g,bev=.04); box((.5,1.63,.42),(1.95,0,1.14),BLACK,parent=g,bev=.05); box((4.6,1.4,.16),(0,0,.42),DARK,parent=g)
    for x in(-1.6,-.7,1.7):
        for y in(-.8,.8): cyl(.32,.2,(x,y+.1,.32),BLACK,(P/2,0,0),g,seg=24); cyl(.16,.21,(x,y+.105,.32),STEEL,(P/2,0,0),g)
    text('FURNITURE',(-.6,-.86,1.5),.36,NAVY,parent=g,ext=.004); return g
def book_logo(loc,s,m1,m2,parent=None,ext=.03):
    """the brand book of the reference picture (logo2d.py), in the xz plane facing -y: pages in m1, a line of light on every page edge in m2; returns the pages, front one first, left and right"""
    from logo2d import PG,curve
    g=empty(loc,0,parent); g.scale=(s,)*3; parts=[]; k=1.86/565
    for lay in range(4):
        a,b=PG[3-lay]; A,B=curve(a,8),curve(b,8); y=-.022*(3-lay)
        for sd in(-1,1):
            f=lambda q:[(sd*(x-796)*k,(352-z)*k) for x,z in q]; pa,pb=f(A),f(B); out=pa+pb; n=len(out); th=max(.012,ext/s*.5)
            v=[(x,y,z) for x,z in out]+[(x,y+th,z) for x,z in out]; fc=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; mi=[0]*len(fc)
            def line(p,w):
                p=[Vector((x,0,z)) for x,z in p]; n0=len(v)
                for i,q in enumerate(p):
                    d=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized(); c=Vector((-d.z,0,d.x))*w/2
                    for e in(c,-c): v.append((q.x+e.x,y-.010,q.z+e.z))
                for i in range(len(p)-1): fc.append((n0+2*i,n0+2*i+1,n0+2*i+3,n0+2*i+2)); mi.append(1)
            line(pa,8.5*k); line([pa[-1]]+pb,3.4*k)
            me=bpy.data.meshes.new('pg'); me.from_pydata(v,[],fc); me.materials.append(m1); me.materials.append(m2); me.polygons.foreach_set('material_index',mi); me.update(); parts.append(ob('pg',me,(0,0,0),parent=g))
    return g,parts
