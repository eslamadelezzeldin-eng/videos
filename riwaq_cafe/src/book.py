"""Opening scene: a closed Riwaq book on a dark table opens, light comes out of its pages and the real café rises from it.
book.py OUT WIDTH SAMPLES k n        frames k::n of 240, 24 fps      |   book.py OUT WIDTH SAMPLES still f f f      |   book.py CAM.json cam"""
import sys,os,json
AV=sys.argv[1:]; sys.argv=['x']; from scene import *
from mathutils import Matrix
T0=153.5; ON=8.125; CX,CY=5.0,3.1; BW,BD=9.6,12.8; TAB=-1.72; TOP=-.14
def prof(t): return 151.0 if t<ON else 151.2+(t-ON)*1.6+.35    # story time of the building: the sign strikes on at ON
apply(T0); bpy.context.view_layer.update()
def bb(o): b=[o.matrix_world@Vector(v) for v in o.bound_box]; return [f(v[i] for v in b) for i in(0,1) for f in(min,max)]
keep=[]
for o in tree(site):
    if o.type not in('MESH','CURVE','FONT'): continue
    x0,x1,y0,y1=bb(o); m=o.active_material.name if o.active_material else ''
    if x0>-.6 and x1<10.6 and y0>-1.25 and y1<7.6 and not m.startswith('cf'): keep.append(o)
ks=set(keep)
for o in list(keep):
    p=o.parent
    while p: ks.add(p); p=p.parent
ks|=set(inn)|{co,front}; [COL.objects.unlink(o) for o in list(COL.objects) if o not in ks]
ANIM[:]=[a for a in ANIM if a[0] in ks]
if hasattr(lib,'ANIM') and lib.ANIM is not ANIM: lib.ANIM[:]=[a for a in lib.ANIM if a[0] in ks]
# ---------- the book ----------
def paper():
    m=mat('paperx','#efe5d2',.85); n=m.node_tree; b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED'); g=n.nodes.new('ShaderNodeNewGeometry'); s=n.nodes.new('ShaderNodeSeparateXYZ'); w_=n.nodes.new('ShaderNodeMath'); w_.operation='SINE'; k=n.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=95
    n.links.new(g.outputs['Position'],s.inputs[0]); n.links.new(s.outputs['Z'],k.inputs[0]); n.links.new(k.outputs[0],w_.inputs[0]); r=n.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=-1; r.inputs[2].default_value=1; r.inputs[3].default_value=.68; r.inputs[4].default_value=1; n.links.new(w_.outputs[0],r.inputs[0])
    z=n.nodes.new('ShaderNodeSeparateXYZ'); n.links.new(g.outputs['Normal'],z.inputs[0]); a=n.nodes.new('ShaderNodeMath'); a.operation='GREATER_THAN'; a.inputs[1].default_value=.35; n.links.new(z.outputs['Z'],a.inputs[0]); mx=n.nodes.new('ShaderNodeMath'); mx.operation='MAXIMUM'; n.links.new(a.outputs[0],mx.inputs[0]); n.links.new(r.outputs[0],mx.inputs[1])
    c=n.nodes.new('ShaderNodeMixRGB'); c.blend_type='MULTIPLY'; c.inputs[0].default_value=1; c.inputs[1].default_value=srgb('#efe5d2'); n.links.new(mx.outputs[0],c.inputs[2]); n.links.new(c.outputs[0],b.inputs['Base Color']); return m
PAP=paper(); CLO=mat('cloth','#14306a',.55,noise='#102757',scale=30); FOIL=mat('foil','#ffb845',.3,.75,emit=.42); FOB=mat('foilb','#4f95ff',.3,.7,emit=.35); WHT=mat('foilw','#fff3dc',.35,.4,emit=.35); INK=mat('ink','#1c3566',.7); INKL=mat('inkl','#8f97a8',.8); GLOW=mat('gutter','#ffc25e',emit=30); TBL=mat('tbl','#2a1a10',.32,noise='#1d120b',scale=.12)
glb=next(x for x in GLOW.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
bk=empty((CX,CY,0),0,None,'book'); box((160,160,1),(0,20,TAB-.5),TBL,parent=bk,bev=0)
def mesh(name,v,f,m,parent,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=ob(name,me,(0,0,0),(0,0,0),parent,m); [setattr(p,'use_smooth',smooth) for p in me.polygons]; return o
NX=28; xs=[BW*(i/NX)**1.35 for i in range(NX+1)]; zt=lambda x:1-.42*math.exp(-x/.55)-.02*(x/BW)**3
def block(s):
    v=[]; 
    for y in(-BD/2,BD/2): v+=[(s*x,y,zt(x)) for x in xs]+[(s*x,y,0) for x in xs]
    n=NX+1; f=[]
    for i in range(NX): f.append((i,i+1,2*n+i+1,2*n+i)); f.append((i,n+i,n+i+1,i+1)); f.append((2*n+i,2*n+i+1,3*n+i+1,3*n+i))
    f.append((NX,n+NX,3*n+NX,2*n+NX)); o=mesh('block',v,f,PAP,bk,False); bm=o.data; import bmesh as B; q=B.new(); q.from_mesh(bm); B.ops.recalc_face_normals(q,faces=q.faces); q.to_mesh(bm); q.free(); return o
BL,BR=block(-1),block(1); BASE=TAB+.14; HB=TOP-BASE
BL.location=BR.location=(0,0,BASE)
box((BW+.35,BD+.5,.13),(-.02,0,TAB+.005),CLO,parent=bk,origin='l',bev=.05); sp=box((.5,BD+.5,.13),(0,0,TAB+.07),CLO,parent=bk,bev=.05)
cv=empty((0,0,0),0,bk); box((BW+.35,BD+.5,.13),(0,0,0),CLO,parent=cv,origin='l',bev=.05)
face=empty((BW/2+.15,.0,.135),(-P/2,0,0),cv); book_logo((0,.0,1.2),2.35,FOB,FOIL,face,.035)
for s,sz,y,m in(('Riwaq Café',1.45,-1.55,FOIL),('From an idea to a real place',.47,-2.55,WHT)): text(s,(BW/2+.15,y,.14),sz,m,(0,0,0),ext=.02,parent=cv)
for a,b,w_ in((BW-.5,.03,0),(BW-.8,.015,.15)): # gold frame
    for s in(-1,1): box((a,b,.012),(BW/2+.15,s*(BD/2-.3-w_),.13),FOIL,parent=cv,bev=0); box((b,BD-.6-2*w_,.012),(BW/2+.15+s*a/2,0,.13),FOIL,parent=cv,bev=0)
# print on the open pages, in front of the building
pr=empty((0,0,TOP+.012),0,bk); text('An idea.',(-5.3,-5.15,0),1.0,INK,(0,0,0),ext=.002,parent=pr); text('A real place.',(5.3,-5.15,0),1.0,INK,(0,0,0),ext=.002,parent=pr)
rl_=random.Random(3)
for s in(-1,1):
    for i in range(12):
        for y0,a,b in((4.75,1.0,8.6),): box(((b-a)*(.62+.38*rl_.random()),.07,.004),(s*a if s>0 else -b,y0+.0+(i-6)*.0+.24*i-.6,0),INKL,parent=pr,origin='l',bev=0) if i<6 else None
# turning sheets
NS=9; SH=[]; ns=22
for j in range(NS):
    v=[(0,0,0)]*(2*(ns+1)); f=[(i,i+1,ns+1+i+1,ns+1+i) for i in range(ns)]; SH.append(mesh('sheet',[(BW*i/ns,y,0) for y in(-BD/2+.05,BD/2-.05) for i in range(ns+1)],f,PAP,bk))
gl=box((.35,BD-1,.02),(0,0,TOP-.3),GLOW,parent=bk,bev=0); gl.visible_camera=True
gL=light('AREA',(CX,CY,.2),0,'#ffbe62',3,rot=(P,0,0)); gL.data.shape='RECTANGLE'; gL.data.size=2.2; gL.data.size_y=11; pL=light('POINT',(CX,CY,1.6),0,'#ffbe62',1.2)
key=light('AREA',(-6,-9,13),0,'#ffd7a0',5); rim=light('AREA',(20,17,9),0,'#4f8cff',9); top=light('AREA',(5,0,17),0,'#ffe6c4',7); glint=light('AREA',(5,8,7),0,'#fff0d0',2.2)
def look(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
look(key,(6,3,0)); look(rim,(5,3,0)); look(top,(5,3,0))
BOK=[mat('bok%d'%i,c,emit=e) for i,(c,e) in enumerate((('#ffb347',9),('#ffd9a0',7),('#5b95ff',7)))]; r_=random.Random(12)
for i in range(46): ball(r_.uniform(.16,.42),(CX+r_.uniform(-46,46),r_.uniform(32,60),r_.uniform(-1,17)),BOK[i%3],None,seg=10)
KEYS=[(0,(7.2,-3.6,6.2),(9.9,3.6,1.0),36),(1.7,(9.2,-7.2,9.6),(9.9,3.0,.9),35),(3.3,(6.6,-12.8,12.6),(6.4,2.7,.4),30),(4.8,(5.2,-15.2,10.4),(5.0,2.4,.2),30),(7.9,(1.6,-17.0,5.6),(5.0,1.2,1.35),32),(10.1,(4.0,-16.4,5.0),(5.0,1.0,1.4),33)]
def cams(t):
    i=max(j for j in range(len(KEYS)-1) if KEYS[j][0]<=t); a,b=KEYS[i],KEYS[i+1]; h=b[0]-a[0]; x=(t-a[0])/h
    def tan(j,c): return Vector((0,0,0)) if j in(0,len(KEYS)-1) else (Vector(KEYS[j+1][c])-Vector(KEYS[j-1][c]))/(KEYS[j+1][0]-KEYS[j-1][0])*.85
    H=lambda c:(2*x**3-3*x*x+1)*Vector(a[c])+(x**3-2*x*x+x)*h*tan(i,c)+(3*x*x-2*x**3)*Vector(b[c])+(x**3-x*x)*h*tan(i+1,c)
    p,q=H(1),H(2); co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); cam.lens=a[3]+(b[3]-a[3])*ease(x); cam.dof.use_dof=True; cam.dof.focus_distance=(q-p).length*.93; cam.dof.aperture_fstop=.55 if t<4 else .8
RISE=(4.75,7.1); MOV={x for a in ANIM for x in a[8]}
def pose(t):
    apply(prof(t)); cams(t); th=P*ease((t-1.75)/2.0); fl=[ease((t-2.35-.17*j)/1.15) for j in range(NS)]; done=sum(fl)/NS
    hR=HB*(2-done)*.995; hL=HB*max(.02,done); BR.scale=(1,1,hR); BL.scale=(1,1,hL); BL.hide_render=th<2.6
    zc=BASE+hR+.02 if th<P/2 else BASE+hR*(1-ease((th-P/2)/(P/2)))+(TAB+.14-BASE)*ease((th-P/2)/(P/2)); cv.location=(0,0,zc+.10*math.sin(th)); cv.rotation_euler=(0,-th,0)
    for j,o in enumerate(SH):
        u=fl[j]; o.hide_render=not .001<u<.999
        if o.hide_render: continue
        z0=BASE+hR*.62; pts=[]; x=z=0.; a0=P*u; bend=1.5*math.sin(P*u)*(1 if True else 0)
        for i in range(ns+1):
            pts.append((x,z)); s=i/ns; a=a0-bend*(s-.35)*1.1; a=max(.0,min(P,a)); x+=BW/ns*math.cos(a); z+=BW/ns*math.sin(a)
        co_=[c for y in(-BD/2+.05,BD/2-.05) for x,z in pts for c in(x,y,z0+z+.02)]; o.data.vertices.foreach_set('co',co_); o.data.update()
    r=(t-RISE[0])/(RISE[1]-RISE[0]); k=0 if r<=0 else back(min(1,r)) if r<1 else 1; site.location.z=-5.2*(1-min(k,1.03)); up=t>RISE[0]
    for o in keep:
        if not up: o.hide_render=True
        elif o not in MOV: o.hide_render=False
    pr.location.z=TOP+.012 if done>.9995 else -3; [setattr(o,'hide_render',done<.9995) for o in tree(pr)]
    g=ease((t-1.9)/.9)*(1-.86*ease((t-6.4)/1.6)); gl.hide_render=t<1.85 or t>7.0; glb.default_value=26*g; gL.data.energy=2600*g*(1-ease((t-5.4)/1.2)); pL.data.energy=1500*g*(1-ease((t-4.9)/.8))
    pw=ease((t-ON)/.12); sun.data.energy=0; bg.inputs[0].default_value=srgb('#0b1430'); bg.inputs[1].default_value=.16; key.data.energy=900*(.55+.45*ease(t/1.2)); rim.data.energy=1500; top.data.energy=380*ease((t-5)/2)
    x=ease((t-.1)/2.1); glint.location=(1+15*x,9.5,6.2); look(glint,(6+7*x,3.4,1)); glint.data.energy=700*(1-ease((t-2.2)/.8)); front.data.energy=120+260*pw
    for l in inn: l.data.energy=(20 if up else 0)+75*pw
for l in(key,rim,top,glint): l.visible_glossy=l is not top
if __name__=='__main__':
    if AV[1]=='cam':
        S.render.resolution_x,S.render.resolution_y=1920,1080; o={}; dg=bpy.context.evaluated_depsgraph_get()
        for f in range(240): cams(f/24); bpy.context.view_layer.update(); o[f]=[list(r) for r in co.calc_matrix_camera(dg,x=1920,y=1080)@co.matrix_world.inverted()]
        json.dump(o,open(AV[0],'w')); sys.exit()
    OUT,W_=AV[0],int(AV[1]); os.makedirs(OUT,exist_ok=True); S.render.resolution_x=W_; S.render.resolution_y=W_*9//16; S.cycles.samples=int(AV[2]); S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
    fr=[int(x) for x in AV[4:]] if AV[3]=='still' else range(int(AV[3]),240,int(AV[4])); import time
    for f in fr:
        p=os.path.join(OUT,'%05d.jpg'%f)
        if AV[3]!='still' and os.path.exists(p): continue
        s=time.time(); pose(f/24); S.cycles.seed=f%7; S.render.filepath=p; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-s,1),flush=True)
