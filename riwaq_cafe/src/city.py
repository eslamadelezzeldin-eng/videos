"""Closing scene "city at night": the camera leaves the café door, rises over the mall and settles over the water while the city lights up around it.
city.py OUT WIDTH SAMPLES k n        frames k::n of 350, 24 fps (second 0 = closing scene)   |   city.py OUT WIDTH SAMPLES still f f f
each frame writes 00000.jpg and m00000.png (green = something solid, blue = water)            |   city.py CAM.json cam   |   city.py LOGO.png logo"""
import sys,os,json,time
AV=sys.argv[1:]; sys.argv=['x']; from scene import *
NOTE=[.52,.895,1.27,1.645]; HIT=8.0; WZ=-1.25; QY=-13.0; CX=5.0
KEYS=[(0,(5,-7.6,1.75),(5,0,2.35),25),(1.0,(5,-11,5.0),(5,2,2.6),25),(2.3,(4,-22,19),(5,22,5),24),(3.5,(4.5,-44,17),(5,70,17),24),(4.7,(5,-60,8.0),(5,100,18),25),(14.7,(5,-68,6.6),(5,100,20),25)]
def cams(t):
    i=max([j for j in range(len(KEYS)-1) if KEYS[j][0]<=t]); a,b=KEYS[i],KEYS[i+1]; h=b[0]-a[0]; x=(t-a[0])/h
    def tan(j,c): return Vector((0,0,0)) if j==0 else (Vector(KEYS[j][c])-Vector(KEYS[j-1][c]))*0+(Vector(KEYS[-1][c])-Vector(KEYS[-2][c]))/(KEYS[-1][0]-KEYS[-2][0]) if j>=len(KEYS)-2 else (Vector(KEYS[j+1][c])-Vector(KEYS[j-1][c]))/(KEYS[j+1][0]-KEYS[j-1][0])*.9
    H=lambda c:(2*x**3-3*x*x+1)*Vector(a[c])+(x**3-2*x*x+x)*h*tan(i,c)+(3*x*x-2*x**3)*Vector(b[c])+(x**3-x*x)*h*tan(i+1,c)
    p,q=H(1),H(2); co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); cam.lens=a[3]+(b[3]-a[3])*ease(x); cam.dof.use_dof=False; cam.clip_end=2000
if AV[1]=='cam':
    S.render.resolution_x,S.render.resolution_y=1920,1080; o={}; dg=bpy.context.evaluated_depsgraph_get()
    for f in range(350): cams(f/24); bpy.context.view_layer.update(); o[f]=[list(r) for r in co.calc_matrix_camera(dg,x=1920,y=1080)@co.matrix_world.inverted()]
    json.dump(o,open(AV[0],'w')); sys.exit()
if AV[1]=='logo': # flat front view of the logo, one flat colour per part
    [COL.objects.unlink(o) for o in list(COL.objects) if o is not co]; F_=lambda n,c:mat(n,c,emit=1.); g=empty((0,0,0),0,None)
    book_logo((0,0,2.0),1.5,F_('l1','#0000ff'),F_('l2','#ff0000'),g,.01); text('Riwaq Café',(0,0,1.35),1.0,F_('l3','#ffffff'),parent=g,ext=.002)
    for x,s in((-1.75,'Study.'),(0,'Work.'),(1.75,'Connect.')): text(s,(x,0,.38),.42,F_('l4','#00ff00'),parent=g,ext=.002)
    cam.type='ORTHO'; cam.ortho_scale=6.4; cam.dof.use_dof=False; co.location=(0,-20,1.9); co.rotation_euler=(P/2,0,0); bg.inputs[1].default_value=0; S.view_settings.view_transform='Raw'; S.view_settings.look='None'; S.view_settings.exposure=0; S.render.resolution_x=2560; S.render.resolution_y=1600; S.cycles.samples=16; S.cycles.use_denoising=False; S.render.filepath=AV[0]; S.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); sys.exit()
# ---------- materials driven by one clock ----------
CLK=[]
def nodes(m): n=m.node_tree; return n,n.links.new
def graph(m):
    n,lk_=nodes(m)
    def M(op,a,b=None,c=None):
        q=n.nodes.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: lk_(v,q.inputs[i])
        return q.outputs[0]
    def V_(name): q=n.nodes.new('ShaderNodeValue'); CLK.append((name,q.outputs[0])); return q.outputs[0]
    return n,lk_,M,V_
def haze(m,far=300.,top=.78): # the air between the camera and the far quarters
    n,L,M,V_=graph(m); ou=next(x for x in n.nodes if x.type=='OUTPUT_MATERIAL'); old=ou.inputs[0].links[0].from_socket; cd=n.nodes.new('ShaderNodeCameraData'); f=M('MULTIPLY',M('SUBTRACT',1,M('EXPONENT',M('DIVIDE',M('MAXIMUM',0,M('SUBTRACT',cd.outputs[2],70)),-far))),top)
    g=n.nodes.new('ShaderNodeNewGeometry'); s=n.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); rp=n.nodes.new('ShaderNodeValToRGB'); L(M('DIVIDE',s.outputs[2],70),rp.inputs[0]); rp.color_ramp.elements[0].color=srgb('#b0705c'); rp.color_ramp.elements[1].color=srgb('#2a2f66'); q=rp.color_ramp.elements.new(.35); q.color=srgb('#5b4672')
    e=n.nodes.new('ShaderNodeEmission'); L(rp.outputs[0],e.inputs[0]); L(V_('hz'),e.inputs[1]); mx=n.nodes.new('ShaderNodeMixShader'); L(f,mx.inputs[0]); L(old,mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],ou.inputs[0]); m.cycles.emission_sampling='NONE'
def city_mat():
    """facades: uvp = (metres round the building, kind, height of the roof); kinds: 0 flats, 1 offices with ribbon windows, 2 glass tower with fins of light, 3 lattice of the tall tower"""
    m=mat('citywin','#39415e',.45); n,L,M,V_=graph(m); b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED')
    def at_(name): a=n.nodes.new('ShaderNodeAttribute'); a.attribute_name=name; s=n.nodes.new('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'],s.inputs[0]); return s.outputs
    rnd,ton,wd=at_('bd'); u,kind,zt=at_('uvp'); g=n.nodes.new('ShaderNodeNewGeometry'); s=n.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); z=s.outputs[2]
    q=n.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],q.inputs[0]); side=M('LESS_THAN',M('ABSOLUTE',q.outputs[2]),.6)
    is_=lambda k:M('COMPARE',kind,k,.4); T,PW,DEN=V_('t'),V_('pw'),V_('den'); uu=M('DIVIDE',u,wd); zz=M('DIVIDE',z,M('MULTIPLY',wd,1.5)); fu,fz=M('FRACT',uu),M('FRACT',zz)
    def noise_(a,b_): c=n.nodes.new('ShaderNodeCombineXYZ'); L(a,c.inputs[0]); L(b_,c.inputs[1]); L(M('MULTIPLY',rnd,977),c.inputs[2]); w=n.nodes.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions='3D'; L(c.outputs[0],w.inputs['Vector']); k=n.nodes.new('ShaderNodeSeparateColor'); L(w.outputs['Color'],k.inputs[0]); return k.outputs
    def band(x,a,b_): return M('MULTIPLY',M('GREATER_THAN',x,a),M('LESS_THAN',x,b_))
    r1,r2,r3=noise_(M('FLOOR',uu),M('FLOOR',zz)); o1,o2,o3=noise_(M('FLOOR',M('DIVIDE',uu,3.7)),M('FLOOR',zz)) # single windows, whole office rooms
    on=lambda q_:M('MINIMUM',1,M('MAXIMUM',0,M('MULTIPLY',M('SUBTRACT',T,M('ADD',ton,M('MULTIPLY',q_,.38))),9)))
    ceil=M('ADD',.45,M('MULTIPLY',M('POWER',fz,2),1.5)) # light falls from the ceiling, so a window is brighter at the top
    A=M('MULTIPLY',M('MULTIPLY',band(fu,.28,.72),band(fz,.30,.74)),M('MULTIPLY',M('LESS_THAN',r1,DEN),on(r2))); A=M('MULTIPLY',A,M('MULTIPLY',ceil,M('ADD',.55,M('MULTIPLY',M('POWER',r3,3),1.7))))
    B=M('MULTIPLY',M('MULTIPLY',band(fz,.34,.76),band(fu,.05,.95)),M('MULTIPLY',M('LESS_THAN',o1,M('ADD',DEN,.12)),on(o2))); B=M('MULTIPLY',B,M('MULTIPLY',ceil,M('ADD',.4,M('MULTIPLY',o3,.75))))
    fin=M('LESS_THAN',M('FRACT',M('DIVIDE',u,3.1)),.045); hgt=M('DIVIDE',z,zt); C=M('ADD',M('MULTIPLY',M('MULTIPLY',fin,on(hgt)),M('ADD',.35,M('MULTIPLY',M('POWER',hgt,3),2.2))),M('MULTIPLY',M('MULTIPLY',band(fz,.12,.9),M('LESS_THAN',o1,M('MULTIPLY',DEN,.8))),M('MULTIPLY',on(o2),M('MULTIPLY',ceil,.34))))
    d1,d2=M('FRACT',M('ADD',M('DIVIDE',u,1.7),M('DIVIDE',z,3.4))),M('FRACT',M('SUBTRACT',M('DIVIDE',u,1.7),M('DIVIDE',z,3.4))); D=M('MULTIPLY',M('MULTIPLY',M('MAXIMUM',M('LESS_THAN',d1,.22),M('LESS_THAN',d2,.22)),on(hgt)),1.0)
    e=M('ADD',M('ADD',M('MULTIPLY',A,is_(0)),M('MULTIPLY',B,is_(1))),M('ADD',M('MULTIPLY',C,is_(2)),M('MULTIPLY',D,is_(3)))); e=M('MULTIPLY',M('MULTIPLY',e,side),M('MULTIPLY',PW,1.7))
    foot=M('MULTIPLY',M('MULTIPLY',M('EXPONENT',M('DIVIDE',z,-3.0)),.13),M('MULTIPLY',PW,on(0))); e=M('ADD',e,M('MULTIPLY',foot,side)) # street light on the lowest floors
    mx=n.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; ip=[i for i in mx.inputs if i.enabled]; L(M('MULTIPLY',M('GREATER_THAN',r2,.86),is_(0)),ip[0]); ip[1].default_value=srgb('#ffb566'); ip[2].default_value=srgb('#b9d2ff'); L([o for o in mx.outputs if o.enabled][0],b.inputs['Emission Color']); L(e,b.inputs['Emission Strength'])
    wl=n.nodes.new('ShaderNodeValToRGB'); L(rnd,wl.inputs[0]); wl.color_ramp.elements[0].color=srgb('#2c3558'); wl.color_ramp.elements[1].color=srgb('#6a5560'); wq=wl.color_ramp.elements.new(.5); wq.color=srgb('#4a4d6e'); L(wl.outputs[0],b.inputs['Base Color']); L(M('SUBTRACT',.55,M('MULTIPLY',is_(2),.42)),b.inputs['Roughness']); haze(m); return m
def lamp_mat(name,col,k):
    m=mat(name,col,.5); n,L,M,V_=graph(m); b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value=srgb(col); a=n.nodes.new('ShaderNodeAttribute'); a.attribute_name='bd'; at=n.nodes.new('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'],at.inputs[0]); T,PW=V_('t'),V_('pw')
    on=M('MINIMUM',1,M('MAXIMUM',0,M('MULTIPLY',M('SUBTRACT',T,at.outputs[1]),16))); L(M('MULTIPLY',M('MULTIPLY',on,PW),k),b.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'; return m
def outline(kind,w,d): # footprints
    if kind=='box': return [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    if kind=='cut': c=min(w,d)*.22; return [(-w/2+c,-d/2),(w/2-c,-d/2),(w/2,-d/2+c),(w/2,d/2-c),(w/2-c,d/2),(-w/2+c,d/2),(-w/2,d/2-c),(-w/2,-d/2+c)]
    if kind=='rnd': 
        c=min(w,d)*.36; return [(sx*(w/2-c)+c*math.cos(a),sy*(d/2-c)+c*math.sin(a)) for sx,sy,a0 in((1,-1,-P/2),(1,1,0),(-1,1,P/2),(-1,-1,P)) for a in[a0+P/2*k/6 for k in range(7)]]
    return [(w/2*math.cos(a),w/2*math.sin(a)) for a in[2*P*k/28 for k in range(28)]]
class Boxes: # many blocks in one mesh, every wall with (random, switch-on second, window size) and (metres round, kind, roof height)
    def __init__(s): s.v=[]; s.f=[]; s.a=[]; s.u=[]
    def add(s,x,y,w,d,z0,h,at,tp=1.,form='box',kind=0,slant=0.,zt=None):
        p=outline(form,w,d); n=len(p); per=0.; zt=zt or z0+h; top=[(x+a*tp,y+b*tp,z0+h+slant*(a/w)) for a,b in p]
        for i in range(n):
            a,b=p[i],p[(i+1)%n]; l=math.hypot(b[0]-a[0],b[1]-a[1]); k=len(s.v); s.v+=[(x+a[0],y+a[1],z0),(x+b[0],y+b[1],z0),top[(i+1)%n],top[i]]; s.f.append((k,k+1,k+2,k+3)); s.a+=[at]*4; s.u+=[(per,kind,zt),(per+l,kind,zt),(per+l,kind,zt),(per,kind,zt)]; per+=l
        k=len(s.v); s.v+=top; s.f.append(tuple(range(k,k+n))); s.a+=[at]*n; s.u+=[(0,kind,zt)]*n
    def make(s,name,m):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for nm,q in(('bd',s.a),('uvp',s.u)): at=me.attributes.new(nm,'FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',[float(c) for a in q for c in a])
        me.update(); return ob(name,me,(0,0,0),(0,0,0),None,m)
r=random.Random(11)
def ton(x,y): # the light runs out from the café: one ring of the city per note, then the far skyline from left to right with the harp
    d=math.hypot(x-CX,y); 
    return NOTE[0] if d<48 else NOTE[1] if d<78 else NOTE[2] if d<108 else NOTE[3] if d<140 else 2.2+.95*max(0,min(1,(x+190)/390))
B_,LP,BL_=Boxes(),Boxes(),Boxes()
MX,MY=60,27
def tower(x,y,w,d,h,far):
    if abs(x-MX)<17+w/2 and y<MY+17: return # the mosque stands free
    t=ton(x,y)+r.uniform(0,.12); ws=(1.25 if y<60 else 1.75)*r.uniform(.85,1.2); a=(r.random(),t,ws); k=r.random(); f=r.choices(('box','cut','rnd','cyl'),(5,2,3,1.6))[0]; kd=r.choices((0,1,2),(5,3,2) if h<24 else (2.4,3,4.5))[0]
    if f=='cyl': w=d=min(w,d)*1.05
    if h>24 and k<.40: # setbacks
        for q,(s_,z0,z1) in enumerate(((1,0,.55),(.78,.55,.82),(.52,.82,1.))): B_.add(x,y,w*s_,d*s_,z0*h-.3,(z1-z0)*h+.3,a,form=f,kind=kd,zt=h); LP.add(x,y,w*s_*1.015,d*s_*1.015,z1*h-.25,.22,(0,t+.2+.1*q,1),form=f) if kd==2 else 0
        w*=.52; d*=.52
    elif h>24 and k<.62: B_.add(x,y,w*.9,d*.9,-.3,h-3,a,form=f,kind=kd,slant=r.choice((-1,1))*r.uniform(4,8),zt=h) # slanted crown
    elif h>30 and k<.78: B_.add(x,y,w,d,-.3,h,a,.68,f,kd)
    else:
        B_.add(x,y,w,d,-.3,h,a,form=f,kind=kd); B_.add(x+r.uniform(-.15,.15)*w,y,w*.4,d*.4,h-.1,r.uniform(1,2.4),(a[0],99,ws)) # plant room
        if r.random()<.28: LP.add(x,y,w*1.02,d*1.02,h-.3,.22,(0,t+.25,1),form=f)
    if h>34 and r.random()<.6 and not .40<k<.62: LP.add(x,y,.3,.3,h-.3,r.uniform(4,9),(0,t+.3,1),.3); BL_.add(x,y,.7,.7,h+5,.7,(0,t+.5,1))
for row,(y,h0,h1) in enumerate(((36,8,15),(56,10,21),(80,12,27),(106,14,34),(134,16,42),(165,18,52),(200,20,60))):
    x=-235+7*(row%3)
    while x<245:
        w=r.uniform(9,17); dx=abs(x+w/2-CX); side=max(0,min(1,(dx-62-.18*y)/60)); lim=6.5+.058*(y+60); h=min(r.uniform(h0,h1),lim) if side==0 else min(r.uniform(h0,h1)*(1+.7*side),lim+38*side)
        if not(y<30 or (y<40 and -30<x<40)): tower(x+w/2,y+r.uniform(-5,5),w,r.uniform(10,15),h,row>3)
        x+=w+r.uniform(1.5,7)
for y,h0,h1 in((4,6,11),(20,8,17)): # the quarter beside the mall
    for s in(-1,1):
        x=(-31 if s<0 else 42)
        while abs(x)<235: w=r.uniform(9,15); tower(x+s*w/2,y+r.uniform(-1,2),w,10,r.uniform(h0,h1),False); x+=s*(w+r.uniform(1.5,6))
GOLDL=lamp_mat('lampg','#ffb45a',3.2); haze(GOLDL,420.,.6)
# tall tower with a flower head on the left bank, seen beside the logo
tx,ty=-92,118; tt=2.35; TW=Boxes()
for z0,z1,r0,r1 in((0,8,4.6,3.6),(8,58,3.6,2.5)): TW.add(tx,ty,2*r0,2*r0,z0,z1-z0,(.5,tt,1.7),r1/r0,'cyl',3,zt=80)
TW.add(tx,ty,5,5,58,7.5,(.5,tt+.2,1.7),2.05,'cyl',3,zt=80); TW.add(tx,ty,10.2,10.2,65.5,1.1,(.2,99,1.7),.96,'cyl'); TW.add(tx,ty,6.4,6.4,66.6,3.2,(.2,tt+.3,1.2),.9,'cyl',1,zt=80); TW.add(tx,ty,1.5,1.5,69.8,14,(.2,99,1.),.1,'cyl')
[LP.add(tx,ty,d_,d_,z_,.3,(0,tt+.8+.1*i,1),form='cyl') for i,(z_,d_) in enumerate(((58,5.1),(65.4,10.4),(69.8,6)))]; BL_.add(tx,ty,.9,.9,84,.9,(0,tt+1,1))
def mosque(x,y,s): # dome and two minarets, washed in warm light
    a=(.8,ton(x,y),1.4); M_G.append(box((15*s,12*s,8*s),(x,y,0),STN,origin='b')); ball(5.2*s,(x,y,9.6*s),STN,seg=40); cyl(5.1*s,2.4*s,(x,y,7.8*s),STN,seg=32); cyl(.12,2.4*s,(x,y,14.6*s),GLD_,seg=8)
    for q in(-1,1):
        X=x+q*10*s; box((3*s,3*s,12*s),(X,y,0),STN,origin='b'); cyl(1.2*s,9*s,(X,y,12*s),STN,seg=12); cyl(2.0*s,.7*s,(X,y,20.6*s),STN,seg=12); cyl(.8*s,4.4*s,(X,y,21.2*s),STN,seg=12); cyl(1.0*s,3.2*s,(X,y,25.4*s),STN,r2=.05,seg=12); LP.add(X,y,4.2*s,4.2*s,20.4*s,.22,(0,a[1]+.3,1),form='cyl'); LP.add(X,y,3.2*s,3.2*s,11.9*s,.2,(0,a[1]+.2,1))
    for q in(-1,0,1): l=light('AREA',(x+q*9*s,y-11*s,1),0,'#ffbf78',5*s,rot=(2.1,0,0)); l.visible_camera=False; l.visible_glossy=False; MSQ.append((l.data,a[1]))
M_G=[]; MSQ=[]; STN=mat('mosq','#e3cfa8',.8); GLD_=mat('msqg','#ffd27a',.3,emit=2); mosque(MX,MY,.95)
# date palms on the promenade, lit from below
def palm(seed):
    q=random.Random(seed); v=[]; f=[]; H=q.uniform(4.6,6.0); lean=q.uniform(-.5,.5)
    for i in range(9):
        for k in range(8): c=2*P*k/8; rr=(.21-.008*i)*(1.12 if i%2 else .95); v.append((lean*(i/8)**2+rr*math.cos(c),rr*math.sin(c),H*i/8))
    f+=[(8*i+k,8*i+(k+1)%8,8*i+8+(k+1)%8,8*i+8+k) for i in range(8) for k in range(8)]; nt_=len(f)
    for j in range(26):
        az=2*P*j/26*2.618+q.uniform(-.2,.2); up=q.uniform(-.25,1.15); L_=q.uniform(2.0,2.7); p=Vector((lean,0,H)); d=Vector((math.cos(az)*math.cos(up),math.sin(az)*math.cos(up),math.sin(up)))
        for k in range(12):
            d.z-=.135; d.normalize(); p2=p+d*L_/12; sd=Vector((-math.sin(az),math.cos(az),0)); w=.62*math.sin(P*(k+1.2)/13.5)**.8
            for s_ in(-1,1): n0=len(v); v+=[tuple(p),tuple(p.lerp(p2,.55)),tuple(p2+sd*s_*w+d*.2-Vector((0,0,.16)))]; f.append((n0,n0+1,n0+2))
            p=p2
    me=bpy.data.meshes.new('palm'); me.from_pydata(v,[],f); me.materials.append(mat('trunk','#7a5b40',.9)); me.materials.append(mat('frond','#4f8a4a',.6)); me.polygons.foreach_set('material_index',[0]*nt_+[1]*(len(f)-nt_)); me.update(); return me
PM_=[palm(i) for i in range(4)]; PLL=[]
for i,x in enumerate((-55,-47,-39,-31,-24.5,-17,-9.5,19.5,27,34.5,41.5,49.5,57.5,65.5)):
    o_=ob('palm',PM_[i%4],(x,QY+1.9,-.2),(0,0,i*2.1),None,None); l=light('SPOT',(x+.5,QY+1.0,.05),0,'#ffc988',.3); l.rotation_euler=(P-.12,0,0); l.data.spot_size=1.5; l.visible_camera=False; l.visible_glossy=False; PLL.append((l.data,.30+.02*abs(x-CX)))
SAILS=[]
PR=light('AREA',(CX,QY+1.6,5),0,'#ffc27a',6); PR.data.shape='RECTANGLE'; PR.data.size=150; PR.data.size_y=1.5; PR.rotation_euler=(0,0,0); PR.visible_camera=False; PR.visible_glossy=False; PLL.append((PR.data,.35))
def felucca(x,y,s,d):
    e=empty((x,y,WZ),0); e.scale=(s*d,s,s); v=[];f=[]
    for i in range(13):
        u=i/12; X=-3.2+6.8*u; w=.95*math.sin(P*min(1,u*.93+.07))**.7; zt=.62+.55*(2*u-1)**2; v+=[(X,-w,zt),(X,0,-.12),(X,w,zt)]
        if i: b=3*i; f+=[(b-3,b,b+1,b-2),(b-2,b+1,b+2,b-1)]
    me=bpy.data.meshes.new('hull'); me.from_pydata(v,[],f); ob('hull',me,parent=e,m=mat('hull','#e9e2d2',.5)); cyl(.07,5.4,(.9,0,.3),mat('mast','#6b4a30',.7),parent=e,seg=8); v=[];f=[]; N=14
    for i in range(N+1):
        for k in range(N+1): a,b=i/N,k/N; A=Vector((1.9,0,1.1)); B=Vector((-2.5,0,1.35)); C=Vector((-1.5,0,9.2)); p=(A.lerp(B,a)).lerp(A.lerp(C,a),b); p.y=-.9*math.sin(P*a)*math.sin(P*(.15+.7*b)); v.append(tuple(p))
    f=[(i*(N+1)+k,(i+1)*(N+1)+k,(i+1)*(N+1)+k+1,i*(N+1)+k+1) for i in range(N) for k in range(N)]; me=bpy.data.meshes.new('sail'); me.from_pydata(v,[],f); [setattr(p_,'use_smooth',True) for p_ in me.polygons]; ob('sail',me,parent=e,m=mat('sail','#f4e6cc',.8,emit=.16)); ball(.13,(-2.9,0,1.5),GLD_,e,seg=10); SAILS.append((e,x,d))
felucca(-13,-29,.52,1); felucca(24,-25,.50,-1)
# mall front: dark glass behind bronze fins, washed from below; it covers the plain windows of the upper floors
FG=mat('finglass','#141b30',.12); FN=mat('fin','#c08a4e',.45,emit=.3); FN_=next(x for x in FN.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); g_=FN.node_tree.nodes.new('ShaderNodeNewGeometry'); s_=FN.node_tree.nodes.new('ShaderNodeSeparateXYZ'); c_=FN.node_tree.nodes.new('ShaderNodeValToRGB'); c_.color_ramp.elements[0].position=.52; c_.color_ramp.elements[1].position=1; c_.color_ramp.elements[0].color=srgb('#ffb060'); c_.color_ramp.elements[1].color=srgb('#3a1d10'); m_=FN.node_tree.nodes.new('ShaderNodeMath'); m_.operation='DIVIDE'; m_.inputs[1].default_value=8.4; [FN.node_tree.links.new(a,b) for a,b in((g_.outputs['Position'],s_.inputs[0]),(s_.outputs[2],m_.inputs[0]),(m_.outputs[0],c_.inputs[0]),(c_.outputs[0],FN_.inputs['Emission Color']))]; box((55.6,.06,4.0),(5,12.62,4.4),FG,origin='b',bev=0)
[box((.12,.34,4.0),(5-27.6+.8*i,12.45,4.4),FN,origin='b',bev=0) for i in range(70)]
def warm(name,a,b_): # shop light: brighter and darker patches instead of one flat colour
    m=bpy.data.materials[name]; n=m.node_tree; b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED'); g=n.nodes.new('ShaderNodeNewGeometry'); z=n.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1.1; z.inputs['Detail'].default_value=3; c=n.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position=.36; c.color_ramp.elements[1].position=.66; c.color_ramp.elements[0].color=srgb(a); c.color_ramp.elements[1].color=srgb(b_); n.links.new(g.outputs['Position'],z.inputs['Vector']); n.links.new(z.outputs[0],c.inputs[0]); n.links.new(c.outputs[0],b.inputs['Emission Color'])
# promenade: a lamp every six metres on the water edge, switched on outwards from the café
for i in range(-34,35):
    x=CX+6*i+3; a=(0,.30+.055*abs(i+.5),1); LP.add(x,QY+.5,.36,.36,2.6,.36,a,form='cyl'); LP.add(x,QY+.5,.07,.07,-.1,2.7,(0,99,1))
for i in range(-60,61): LP.add(CX+3.4*i,QY-.25,3.0,.05,-.45,.07,(0,.35+.03*abs(i),1)) # line of light on the quay
LP.add(5,12.55,56.4,.12,8.5,.2,(0,NOTE[0],1)); [LP.add(x,12.8,.16,.12,.3,8.3,(0,NOTE[0]+.02*abs(x-5)/3,1)) for x in(-22.9,32.9)]
for x in(14.45,20.75): LP.add(x,.1,.1,.1,.1,7.2,(0,NOTE[0],1))
LP.add(17.6,.1,6.3,.1,7.2,.12,(0,NOTE[0]+.1,1)); CM=city_mat(); B_.make('city',CM); TW.make('tower',CM); LP.make('lamps',GOLDL); BL_.make('beacons',lamp_mat('beac','#ff3b30',7))
# ground, quay, water
for o in list(site.children): 
    if o.type=='MESH' and max(o.dimensions[:2])>59 and o.active_material and o.active_material.name=='ground': COL.objects.unlink(o)
NG=mat('nground','#2b2f3d',.85); NR=mat('nroad','#1b1d26',.55); box((560,420,.3),(CX,QY+210,-.42),NG,bev=0); box((560,.5,1.6),(CX,QY+.05,-.95),mat('quay','#4a4d58',.8),bev=0); box((560,3.4,.05),(CX,-4.75,-.262),NR,bev=0); box((560,4.6,.1),(CX,QY+2.6,-.25),mat('prom','#5a5c66',.8),bev=0)
WAT=mat('water','#020a16',.045); n_,L_n,M_,V__=graph(WAT); b_=next(x for x in n_.nodes if x.type=='BSDF_PRINCIPLED'); ge=n_.nodes.new('ShaderNodeNewGeometry'); mp=n_.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.16,.42,1); L_n(ge.outputs['Position'],mp.inputs[0]); nz=n_.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=1.; nz.inputs['Detail'].default_value=3; L_n(mp.outputs[0],nz.inputs['Vector']); L_n(M_('MULTIPLY',V__('t'),.45),nz.inputs['W']); bu=n_.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.34; bu.inputs['Distance'].default_value=.5; L_n(nz.outputs[0],bu.inputs['Height']); L_n(bu.outputs[0],b_.inputs['Normal'])
wa=box((900,400,.02),(CX,QY-200,WZ),WAT,bev=0); WIN_CAR=[mat('carw','#fff1d6',emit=14),mat('carr','#ff3a2a',emit=8)]; CARS=[]
MALL=[]
for n_m,e_m,c_m in(('mwin',.85,'#ffb35c'),('fin',.75,None),('mglass',.22,'#5b86c0'),('mled',3,None),('mgold',2.6,None),('mwhite',1.4,None)):
    b_m=next(x for x in bpy.data.materials[n_m].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); MALL.append((b_m.inputs['Emission Strength'],e_m))
    if n_m=='mwin': warm(n_m,'#e09a4a','#ffd9a0'); b_m.inputs['Base Color'].default_value=srgb('#0c0f18')
    elif c_m: b_m.inputs['Emission Color'].default_value=srgb(c_m); b_m.inputs['Base Color'].default_value=srgb('#0c0f18')
for i in range(34):
    d=1 if i%2 else -1; e=empty((0,-4.75-.85*d,.18),0); [box((.12,.28,.16),(d*1.6*(1 if j==0 else -1),q,0),WIN_CAR[j],parent=e,bev=0) for j in(0,1) for q in(-.55,.55)]; box((3.4,1.5,1.0),(0,0,.0),mat('carb','#20242e',.35),parent=e,bev=.15); CARS.append((e,d,r.uniform(-150,150),r.uniform(9,14)))
# ---------- sky and lights ----------
nt=S.world.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sx.outputs[2],rp.inputs[0]); cr=rp.color_ramp; cr.elements[0].position=0; cr.elements[0].color=srgb('#e08a5c'); cr.elements[1].position=1; cr.elements[1].color=srgb('#050917')
for p_,c_ in((.055,'#a8607a'),(.13,'#57467e'),(.24,'#26306a'),(.42,'#111a45'),(.65,'#0a1030')): q_=cr.elements.new(p_); q_.color=srgb(c_)
nt.links.new(rp.outputs[0],bg.inputs[0])
fwl=light('POINT',(CX,95,85),0,'#ffd08a',8); fwb=light('POINT',(CX+70,60,70),0,'#6fa6ff',8); fwf=light('POINT',(CX,-40,60),0,'#ffd9a8',6)
ups=[light('AREA',(x,10.6,5.2),0,'#ffbe78',5,rot=(1.75,0,0)) for x in(-15,-4,5,14,25)]+[light('AREA',(x,-3.2,.1),0,'#ffd2a0',4,rot=(1.9,0,0)) for x in(-13,-4,17.6,27)]
for l in[fwl,fwb,fwf]+ups: l.visible_glossy=False; l.visible_camera=False
MASK=os.environ.get('MASK')
POSED=[]
def pose(f):
    t=f/24; MASK or t>3.7 and POSED or apply(152.2+min(t,3.6)*.9); POSED.append(1); cams(t); x=t-HIT; dark=1-.985*ease((t-7.05)/.75) if x<0 else 1
    pw=dark if x<0 else 1.12+.9*math.exp(-1.3*x); den=.34 if x<0 else .34+.12*min(1,x/.25)
    hz=.62*(.45+.55*dark)*(1 if x<0 else 1+.5*math.exp(-2*x)); den=.40 if x<0 else .40+.16*min(1,x/.25)
    for k,o in CLK: o.default_value={'t':t,'pw':pw,'den':den,'hz':hz}[k]
    bg.inputs[1].default_value=.80*(.55+.45*dark)+(.5*math.exp(-2*x) if x>=0 else 0); sun.data.energy=.10; sun.data.color=srgb('#8fa8ff')[:3]
    front.data.energy=260*(1-ease((t-2)/2)*.4); [setattr(l.data,'energy',85) for l in inn]
    for i_,e_ in MALL: i_.default_value=e_*(.25+.75*ease((t-NOTE[0])/.2))*(.02+.98*dark) # only the café keeps its light before the last chord
    ig=sum(math.exp(-2.6*(t-s)) for s in(4.6,5.73,6.83) if t>=s); lg=.35*ease((t-2.6)/1.4)
    G_=(lg+.8*ig)*dark if x<0 else .5+2.8*math.exp(-1.3*x)+.35*abs(math.sin(x*5))*math.exp(-.15*x)
    fwl.data.energy=1.1e5*G_; fwb.data.energy=(.5e5*G_) if x>=0 else .2e5*ig; fwf.data.energy=(4e4*math.exp(-1.5*x)+4e3) if x>=0 else 5e3*ig
    [setattr(l.data,'energy',(260 if i<5 else 110)*ease((t-NOTE[0])/.25)*dark) for i,l in enumerate(ups)]
    for d_,s_ in MSQ: d_.energy=2600*ease((t-s_)/.3)*(.1+.9*dark)
    for d_,s_ in PLL: d_.energy=(9000 if d_ is PR.data else 420)*ease((t-s_)/.3)*(.1+.9*dark)
    for e,x0,d in SAILS: e.location.x=x0+.35*d*t; e.rotation_euler=(.03*math.sin(t*1.3+x0),.02*math.sin(t*1.7+x0),0)
    for e,d,x0,v in CARS: e.location.x=(x0+d*v*t+150)%300-150
OV=bpy.data.materials.new('mask'); OV.use_nodes=True; no=OV.node_tree; [no.nodes.remove(q) for q in list(no.nodes)]; g=no.nodes.new('ShaderNodeNewGeometry'); s=no.nodes.new('ShaderNodeSeparateXYZ'); no.links.new(g.outputs['Position'],s.inputs[0]); lt=no.nodes.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=WZ+.03; no.links.new(s.outputs[2],lt.inputs[0]); cc=no.nodes.new('ShaderNodeCombineColor'); cc.inputs[1].default_value=1; no.links.new(lt.outputs[0],cc.inputs[2]); em=no.nodes.new('ShaderNodeEmission'); no.links.new(cc.outputs[0],em.inputs[0]); mo=no.nodes.new('ShaderNodeOutputMaterial'); no.links.new(em.outputs[0],mo.inputs[0])
VL=bpy.context.view_layer; OUT,W_,SP=AV[0],int(AV[1]),int(AV[2]); os.makedirs(OUT,exist_ok=True); S.render.resolution_x=W_; S.render.resolution_y=W_*9//16; vs=S.view_settings; keepv=(vs.view_transform,vs.look,vs.exposure); S.render.image_settings.quality=95; S.cycles.caustics_reflective=False; S.cycles.sample_clamp_indirect=4; S.cycles.ao_bounces_render=1
if MASK: [COL.objects.unlink(o) for o in tree(site)+[c_ for e in CARS for c_ in tree(e[0])] if o.name in COL.objects]; box((56,12,8.6),(5,19,0),NG,origin='b',bev=0)
for f in ([int(x) for x in AV[4:]] if AV[3]=='still' else range(int(AV[3]),350,int(AV[4]))):
    p=os.path.join(OUT,('m%05d.png' if MASK else '%05d.jpg')%f)
    if AV[3]!='still' and os.path.exists(p): continue
    s_=time.time(); pose(f)
    if os.environ.get('PATCH'): # PATCH=dir of finished frames: only the signs are rendered again
        import cv2; from patch import lay,area; S.cycles.samples=SP; S.cycles.seed=f%7; im=lay(S,cv2.imread(os.environ['PATCH']+'/%05d.jpg'%f),area(S,co,((WALLBOOK,.16,6.8),(msign.BOOK,.26,-.75))),p[:-4]); cv2.imwrite(p,im,[cv2.IMWRITE_JPEG_QUALITY,96]); print('F',f,round(time.time()-s_,1),flush=True); continue
    S.cycles.seed=f%7; S.render.filepath=p
    if MASK: VL.material_override=OV; vs.view_transform='Raw'; vs.look='None'; vs.exposure=0; bg.inputs[1].default_value=0; S.cycles.samples=3; S.cycles.use_denoising=False; S.render.image_settings.file_format='PNG'
    else: S.cycles.samples=SP; S.render.image_settings.file_format='JPEG'
    bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-s_,1),flush=True)
