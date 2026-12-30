"""Detailed building services: ducts, air handler, condensers, distribution board, cable tray, sockets."""
from props import *
R2=P/2
GALV2=mat('galv2','#c9d1d8',.36,metal=.72,noise='#a3adb7',scale=20); FOIL=mat('foil','#dfe2e4',.3,metal=.6,noise='#bcc2c8',scale=34); FOAM=mat('foam','#1c1d21',.9); CANV=mat('canv','#2e3138',.95)
ENC=mat('enc','#c6cbc9',.5); PLATE=mat('plate','#e4e6e4',.45,metal=.2); BRKW=mat('brkw','#f4f4f0',.4); BRASS=mat('brass','#d6a548',.25,metal=.95); RUB=mat('rub','#222326',.9); LBL=mat('lbl','#1f63c8',.5,emit=.25)
W_=[mat('w%d'%i,c,.5) for i,c in enumerate(['#7a3f1d','#1b1b1f','#8b9096','#2467d6','#2e9e4a','#d8342b'])]; WARN=mat('warn','#ffce1a',.5,emit=.2)
LAMP=[mat('lamp%d'%i,c,emit=5) for i,c in enumerate(['#ff3a30','#ffc21c','#35ff70'])]
def merge(g):
    """join every mesh below g into one object (keeps the scene light and quick to sync)"""
    bm=bmesh.new(); mats=[]
    def rec(o,M):
        for c in list(o.children):
            m=M@Matrix.LocRotScale(c.location,c.rotation_euler,c.scale)
            if c.type=='MESH':
                k=c.material_slots[0].material
                if k not in mats: mats.append(k)
                n=len(bm.faces); bm.from_mesh(c.data); bm.faces.ensure_lookup_table(); vs=set()
                for f in bm.faces[n:]: f.material_index=mats.index(k); vs.update(f.verts)
                bmesh.ops.transform(bm,matrix=m,verts=list(vs))
            rec(c,m); bpy.data.objects.remove(c)
    rec(g,Matrix()); me=bpy.data.meshes.new('mg'); bm.to_mesh(me); bm.free()
    for k in mats: me.materials.append(k)
    o=bpy.data.objects.new('mg',me); COL.objects.link(o); o.parent=g; return g
def tor(R,r,loc,m,rot=(0,0,0),parent=None,n=32,k=6):
    v=[];f=[]
    for i in range(n):
        a=2*P*i/n
        for j in range(k): b=2*P*j/k; v.append(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b))); f.append((i*k+j,(i+1)%n*k+j,(i+1)%n*k+(j+1)%k,i*k+(j+1)%k))
    me=bpy.data.meshes.new('tor'); me.from_pydata(v,[],f); [setattr(p,'use_smooth',True) for p in me.polygons]; return ob('tor',me,loc,rot,parent,m)
def hanger(g,x,w,h,up=.62):
    box((.045,w+.22,.045),(x,0,-h/2-.03),STEEL,parent=g,bev=.004)
    for s in(-1,1): cyl(.009,up,(x,s*(w/2+.07),-h/2-.05),STEEL,parent=g,seg=8); cyl(.02,.02,(x,s*(w/2+.07),-h/2),STEEL,parent=g,seg=6)
def flange(g,x,w,h):
    for s in(-1,1): box((.03,w+.09,.035),(x,0,s*(h/2+.017)),STEEL,parent=g,bev=.003); box((.03,.035,h+.07),(x,s*(w/2+.017),0),STEEL,parent=g,bev=.003)
    for a in(-1,1):
        for b in(-1,1): cyl(.014,.05,(x-.025,a*(w/2+.02),b*(h/2+.02)),BRASS,(0,R2,0),g,seg=6)
def duct_main(loc,parent,l=1.12,w=.5,h=.3,label=False):
    g=empty(loc,0,parent); box((l,w,h),(0,0,0),GALV2,parent=g,bev=.01)
    for x in(-l/2+.018,l/2-.018): flange(g,x,w,h)
    for x in(-l/4+.02,0,l/4-.02): box((.022,w+.016,h+.016),(x,0,0),GALV2,parent=g,bev=.006)      # stiffening beads
    for s in(-1,1): box((l,.012,.014),(0,s*(w/2+.002),h/2-.05),STEEL,parent=g,bev=0)                 # lock seam
    hanger(g,.3,w,h)
    if label: text('SUPPLY AIR  >>',(0,-w/2-.012,.0),.1,LBL,(R2,0,0),ext=.001,parent=g); text('SUPPLY AIR  >>',(0,0,h/2+.012),.12,LBL,(0,0,0),ext=.001,parent=g)
    return merge(g)
def duct_branch(loc,sgn,parent,l=1.0,w=.34,h=.24):
    """insulated take-off from the main duct, damper, then flexible duct into the diffuser's plenum; runs along sgn*y"""
    g=empty(loc,0 if sgn>0 else P,parent)
    box((w+.12,.1,h+.03),(0,.05,0),GALV2,parent=g,bev=.02); box((w,l,h),(0,l/2+.05,0),FOIL,parent=g,bev=.03)
    for y in(.32,.62,.92): box((w+.008,.045,h+.008),(0,y,0),FOAM,parent=g,bev=.02)
    box((.05,.09,.02),(w/2+.03,.2,.04),RED,parent=g,bev=.003); cyl(.018,.05,(w/2,.2,.02),STEEL,(0,R2,0),g,seg=8)
    y0=l+.05; box((.3,.03,h),(0,y0,0),GALV2,parent=g,bev=.004)
    for i in range(13): cyl(.118 if i%2 else .1,.034,(0,y0+.01+.03*i,0),FOIL,(-R2,0,0),g,seg=18)
    box((.03,.05,.25),(0,y0+.2,-.0),FOAM,parent=g,bev=0) if 0 else None
    box((.56,.5,.2),(0,y0+.63,-.03),FOIL,parent=g,bev=.012); [box((.565,.03,.205),(0,y0+.63+s*.2,-.03),FOAM,parent=g,bev=0) for s in(-1,1)]
    for a in(-.22,.22): cyl(.007,.5,(a,y0+.63,.05),STEEL,parent=g,seg=6)
    hanger(g2:=empty((0,.55,0),R2,g),0,w,h,.55); return merge(g)
def diffuser(loc,parent):
    g=empty(loc,0,parent); box((.62,.62,.02),(0,0,.0),WHITE,parent=g,bev=.004)
    for j,q in enumerate((.29,.215,.14)):
        for k in range(4): a=k*R2; box((2*q-.01,.07,.008),(math.sin(a)*-q*.9,math.cos(a)*q*.9,-.03),WHITE,(.6,0,a) if 0 else Matrix.Rotation(a,3,'Z').__matmul__(Matrix.Rotation(.65,3,'X')).to_euler()[:],g,bev=0)
    box((.13,.13,.012),(0,0,-.035),WHITE,parent=g); box((.56,.56,.004),(0,0,-.012),CANV,parent=g,bev=0); return merge(g)
def ahu(loc,parent):
    g=empty(loc,0,parent); box((1.02,.86,.42),(0,0,0),ENC,parent=g,bev=.02); box((.08,.54,.34),(-.55,0,0),CANV,parent=g,bev=.01)
    for y in(-.2,.2): box((.8,.36,.012),(0,y,.215),PLATE,parent=g,bev=.004); [cyl(.012,.01,(x,y+s*.15,.22),STEEL,parent=g,seg=6) for x in(-.37,.37) for s in(-1,1)]; box((.12,.03,.03),(0,y,.235),BLACK,parent=g)
    box((.7,.012,.3),(0,-.435,0),PLATE,parent=g,bev=.004); [box((.6,.014,.012),(0,-.445,-.1+.04*i),STEEL,(.5,0,0),g,bev=0) for i in range(6)]
    box((.22,.08,.24),(.3,-.47,.02),BRKW,parent=g,bev=.01); box((.1,.01,.05),(.3,-.515,.07),SCREEN,parent=g,bev=0)
    cyl(.022,.5,(.5,.3,-.17),BRKW,(0,R2,0),g,seg=10); text('AHU-01',(0,0,.225),.13,LBL,(0,0,0),ext=.001,parent=g)
    for x in(-.42,.42):
        for y in(-.47,.47): cyl(.01,.6,(x,y,-.2),STEEL,parent=g,seg=6); cyl(.03,.05,(x,y,-.24),RUB,parent=g,seg=10)
    return merge(g)
def condenser(loc,parent):
    g=empty(loc,0,parent); box((.62,1.12,.09),(0,0,-.02),mat('pad','#a7a49f',.9),parent=g,origin='b')
    for y in(-.36,.36): box((.5,.07,.05),(0,y,.07),RUB,parent=g,origin='b')
    box((.45,.95,.85),(0,0,.12),ENC,parent=g,origin='b',bev=.025); box((.48,.98,.03),(0,0,.96),PLATE,parent=g,origin='b'); cyl(.33,.02,(.222,.06,.55),BLACK,(0,R2,0),g,seg=36)
    for r in(.08,.14,.2,.26,.32): tor(r,.006,(.262,.06,.55),STEEL,(0,R2,0),g,36,5)
    for k in range(8): box((.008,.66,.008),(.264,.06,.55),STEEL,(k*P/8,0,0),g,bev=0)
    for i in range(14): box((.34,.012,.012),(0,-.48,.24+.045*i),STEEL,(.5,0,0),g,bev=0); box((.012,.12,.02),(.23,-.39,.2+.05*i),PLATE,parent=g,bev=0) if i<4 else None
    box((.01,.16,.07),(.23,-.37,.84),LBL,parent=g,bev=0); box((.01,.08,.08),(.23,-.39,.66),WARN,parent=g,bev=0)
    for z in(.3,.4): cyl(.028,.09,(-.2,-.48,z),BRASS,(R2,0,0),g,seg=6); cyl(.018,.12,(-.2,-.5,z),COPPER,(R2,0,0),g,seg=10)
    merge(g); f=empty((.24,.06,.55),0,g); cyl(.06,.02,(0,0,0),STEEL,(0,R2,0),f,seg=16)
    for k in range(5): a=k*2*P/5; b=empty((0,0,0),(a,0,0),f); box((.012,.15,.24),(0,0,.17),mat('blade','#6d747c',.4),(0,0,.5),b,bev=.005)
    return g,f
def dboard(loc,parent):
    """main distribution board on the x+ wall, door swung open flat against the wall"""
    g=empty(loc,0,parent); w,h,d=.86,1.2,.15; X=lambda q:-q  # depth grows towards the room
    box((.012,w,h),(X(.006),0,0),PLATE,parent=g,bev=0)
    for s in(-1,1): box((d,.018,h),(X(d/2),s*(w/2),0),ENC,parent=g,bev=.003); box((d,w+.018,.018),(X(d/2),0,s*h/2),ENC,parent=g,bev=.003)
    for s in(-1,1): box((.014,.03,h),(X(d),s*(w/2-.01),0),ENC,parent=g,bev=.003); box((.014,w,.03),(X(d),0,s*(h/2-.01)),ENC,parent=g,bev=.003)
    # incomer, meter, pilot lamps
    box((.09,.2,.24),(X(.06),-.0,.42),BLACK,parent=g,bev=.008); box((.02,.17,.1),(X(.11),0,.42),mat('mccb','#3b4048',.4),parent=g,bev=.004); box((.045,.035,.07),(X(.13),0,.44),RED,parent=g,bev=.006)
    box((.05,.14,.14),(X(.05),.28,.44),BLACK,parent=g,bev=.006); box((.004,.11,.06),(X(.077),.28,.46),LAMP[2],parent=g,bev=0); text('231 V',(X(.082),.28,.46),.042,BLACK,(R2,0,-R2),ext=.001,parent=g)
    for i in range(3): cyl(.02,.03,(X(.05),-.2-.075*i,.5),LAMP[i],(0,-R2,0),g,seg=14); tor(.022,.005,(X(.055),-.2-.075*i,.5),STEEL,(0,R2,0),g,16,5)
    text('MAIN  DB-01',(X(.03),-.28,.4),.045,BLACK,(R2,0,-R2),ext=.001,parent=g)
    # copper busbars, one per phase
    for i,c in enumerate((W_[5],WARN,W_[3])):
        y=-.06+.06*i; box((.012,.03,.13),(X(.05),y,.25),COPPER,parent=g,bev=.002); box((.016,.034,.03),(X(.05),y,.27),c,parent=g,bev=0)
    # three rows of breakers on DIN rail, with slotted trunking and coloured tails between them
    for r,z in enumerate((.1,-.14,-.38)):
        box((.012,.76,.035),(X(.02),0,z),STEEL,parent=g,bev=0); box((.055,.76,.05),(X(.035),0,z+.115),ENC,parent=g,bev=.003)
        for i in range(24): box((.004,.012,.035),(X(.064),-.36+.0313*i,z+.112),BLACK,parent=g,bev=0)
        for i in range(14):
            y=-.345+.053*i; big=(i in(0,1) and r==0)
            box((.07,.049,.13),(X(.055),y,z),BRKW,parent=g,bev=.004); box((.012,.049,.05),(X(.094),y,z),BRKW,parent=g,bev=.003); box((.026,.02,.024),(X(.104),y,z+(.008 if (i*7+r)%9 else -.012)),W_[3] if big else (BLACK if (i+r)%5 else LAMP[2]),parent=g,bev=.003)
            box((.002,.034,.012),(X(.091),y,z-.043),LBL if i%3 else W_[5],parent=g,bev=0); cyl(.007,.006,(X(.09),y,z+.05),STEEL,(0,-R2,0),g,seg=6)
            c=W_[(i+r)%4]; cyl(.0075,.05,(X(.062),y-.008,z+.055),c,parent=g,seg=6); cyl(.0075,.05,(X(.062),y-.008,z-.11),W_[(i+1)%5],parent=g,seg=6)
        box((.014,.74,.012),(X(.062),0,z-.075),COPPER,parent=g,bev=0)
    # neutral and earth bars
    for z,c,q in((-.515,W_[3],.17),(-.515,W_[4],-.17)):
        box((.03,.3,.03),(X(.03),q,z),c,parent=g,bev=.003); box((.02,.28,.018),(X(.055),q,z),BRASS,parent=g,bev=0); [cyl(.006,.012,(X(.064),q-.12+.035*i,z),STEEL,(0,-R2,0),g,seg=6) for i in range(8)]; [cyl(.007,.05,(X(.05),q-.12+.035*i,z+.01),c,parent=g,seg=6) for i in range(8)]
    # glands and conduits leaving the top
    for i in range(6): y=-.3+.12*i; cyl(.03,.04,(X(.07),y,h/2),BRASS if i%2 else STEEL,parent=g,seg=8); cyl(.02,.56,(X(.07),y,h/2+.03),[ENC,ORG][i%2],parent=g,seg=12); box((.05,.075,.018),(X(.045),y,h/2+.3),STEEL,parent=g,bev=0)
    # door
    dr=empty((X(d),-w/2,0),0,g); a=empty((0,0,0),(0,0,-.22),dr); box((.02,w,h),(.0,-w/2,0),ENC,parent=a,bev=.004); [box((.02,.03,h-.1),(-.015,-w/2+s*(w/2-.05),0),ENC,parent=a,bev=.003) for s in(-1,1)]
    box((.004,.5,.62),(-.014,-w/2,.12),BRKW,parent=a,bev=0); [box((.002,.42 if i%3 else .3,.008),(-.018,-w/2,.36-.045*i),W_[1] if i else LBL,parent=a,bev=0) for i in range(12)]; box((.004,.2,.17),(-.014,-w/2,-.38),WARN,parent=a,bev=0); text('DANGER',(-.018,-w/2,-.35),.045,BLACK,(R2,0,-R2),ext=.001,parent=a); text('400 V',(-.018,-w/2,-.42),.05,BLACK,(R2,0,-R2),ext=.001,parent=a)
    for z in(-.4,.4): cyl(.014,.1,(X(d),-w/2-.005,z),STEEL,parent=g,seg=8)
    return merge(g)
def tray(loc,rot,parent,l=1.2,w=.24):
    g=empty(loc,rot,parent)
    for s in(-1,1): box((l,.016,.07),(0,s*w/2,0),GALV2,parent=g,bev=0); box((l,.03,.008),(0,s*w/2,.035),GALV2,parent=g,bev=0)
    for i in range(6): box((.03,w,.012),(-l/2+.1+.2*i,0,-.03),GALV2,parent=g,bev=0)
    for i in range(6): cyl(.013,l,(-l/2,-.085+.034*i,-.01),[ORG,W_[1],W_[2],W_[3],ORG,W_[1]][i],(0,R2,0),g,seg=8)
    for x in(-.3,.3): box((.02,.2,.012),(x,0,.008),BRKW,parent=g,bev=0)
    box((.04,w+.12,.03),(0,0,-.055),STEEL,parent=g,bev=0)
    for s in(-1,1): cyl(.007,.42,(0,s*(w/2+.04),-.06),STEEL,parent=g,seg=6)
    return merge(g)
def jbox(loc,rot,parent):
    g=empty(loc,rot,parent); box((.07,.16,.16),(0,0,0),ENC,parent=g,bev=.01); box((.012,.13,.13),(-.04,0,0),PLATE,parent=g,bev=.004); [cyl(.008,.006,(-.045,a,b),STEEL,(0,-R2,0),g,seg=6) for a in(-.05,.05) for b in(-.05,.05)]; return merge(g)
def socket(loc,rot,parent):
    """double socket facing local -x"""
    g=empty(loc,rot,parent); box((.02,.2,.13),(0,0,0),ORG,parent=g,bev=.004); box((.018,.19,.115),(-.016,0,0),BRKW,parent=g,bev=.006)
    for y in(-.045,.045): cyl(.034,.004,(-.024,y,-.005),ENC,(0,-R2,0),g,seg=20); [cyl(.006,.004,(-.028,y+s*.013,-.005),BLACK,(0,-R2,0),g,seg=8) for s in(-1,1)]; box((.004,.02,.01),(-.026,y,.043),W_[5],parent=g,bev=0)
    return merge(g)
