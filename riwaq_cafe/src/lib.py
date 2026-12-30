"""Small procedural-modelling + timeline helpers on top of bpy."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import os
HERE=os.path.dirname(os.path.abspath(__file__))
ASSETS=os.environ.get('RIWAQ_ASSETS',os.path.join(HERE,'..','assets'))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; COL=S.collection
_mats={}; _mesh={}
ANIM=[]      # (obj, mode, t_in, dur, t_out, base_loc, base_rot, base_scale)
FUNCS=[]     # callables(t)
SFX=[]       # (t, name, gain)

def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(name,color='#ffffff',rough=.6,metal=0,emit=0,noise=None,bump=0,scale=8,kind=None,spec=.5):
    if name in _mats: return _mats[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED'); out=next(x for x in n if x.type=='OUTPUT_MATERIAL')
    b.inputs['Base Color'].default_value=srgb(color); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec
    if emit:
        b.inputs['Emission Color'].default_value=srgb(color); b.inputs['Emission Strength'].default_value=emit
        try: m.cycles.emission_sampling='NONE'
        except Exception: pass
    if kind=='glass':
        n.remove(b); t=n.new('ShaderNodeBsdfTransparent'); g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03
        t.inputs['Color'].default_value=srgb(color); mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.10
        nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(g.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    elif noise:
        tc=n.new('ShaderNodeTexCoord'); geo=n.new('ShaderNodeNewGeometry'); src=geo.outputs['Position']
        if kind=='brick':
            mp=n.new('ShaderNodeMapping'); tx=n.new('ShaderNodeTexBrick')
            # choose uv: x+y , z  -> works for axis aligned walls
            sep=n.new('ShaderNodeSeparateXYZ'); add=n.new('ShaderNodeMath'); cmb=n.new('ShaderNodeCombineXYZ')
            nt.links.new(src,sep.inputs[0]); nt.links.new(sep.outputs[0],add.inputs[0]); nt.links.new(sep.outputs[1],add.inputs[1])
            nt.links.new(add.outputs[0],cmb.inputs[0]); nt.links.new(sep.outputs[2],cmb.inputs[1])
            nt.links.new(cmb.outputs[0],tx.inputs['Vector'])
            tx.inputs['Color1'].default_value=srgb(color); tx.inputs['Color2'].default_value=srgb(noise); tx.inputs['Mortar'].default_value=srgb('#a9a49b')
            tx.inputs['Scale'].default_value=1; tx.inputs['Brick Width'].default_value=.32; tx.inputs['Row Height'].default_value=.14; tx.inputs['Mortar Size'].default_value=.011
            nt.links.new(tx.outputs['Color'],b.inputs['Base Color'])
        else:
            mp=n.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'] if kind in('wood','marble') else src,mp.inputs[0])
            tx=n.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value=scale; tx.inputs['Detail'].default_value=4
            if kind=='wood': mp.inputs['Scale'].default_value=(1.2,14,14)
            if kind=='marble': tx.inputs['Distortion'].default_value=2.2
            nt.links.new(mp.outputs[0],tx.inputs['Vector'])
            r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=srgb(color); r.color_ramp.elements[1].color=srgb(noise)
            r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
            if kind=='marble': r.color_ramp.elements[0].position=.47; r.color_ramp.elements[1].position=.53; e=r.color_ramp.elements.new(.58); e.color=srgb(color)
            nt.links.new(tx.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    _mats[name]=m; return m
def img_mat(name,file,emit=.0):
    if name in _mats: return _mats[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.5
    im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.join(ASSETS,file))
    nt.links.new(im.outputs[0],b.inputs['Base Color'])
    if emit:
        nt.links.new(im.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
        m.cycles.emission_sampling='NONE'
    _mats[name]=m; return m

def ob(name,mesh,loc=(0,0,0),rot=(0,0,0),parent=None,m=None):
    o=bpy.data.objects.new(name,mesh); COL.objects.link(o); o.location=loc; o.rotation_euler=rot
    if parent: o.parent=parent
    if m is not None and mesh is not None:
        if len(mesh.materials)==0: mesh.materials.append(m)
        elif mesh.materials[0]!=m:
            o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m
    return o
def empty(loc=(0,0,0),rot=0,parent=None,name='E'):
    o=bpy.data.objects.new(name,None); COL.objects.link(o); o.location=loc; o.rotation_euler=(0,0,rot) if not isinstance(rot,tuple) else rot
    if parent:o.parent=parent
    return o
def _finish(bm,key,smooth):
    me=bpy.data.meshes.new(str(key)[:50]); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:p.use_smooth=True
    _mesh[key]=me; return me
def box(size,loc,m,rot=0,parent=None,bev=.015,origin='c'):
    """origin 'c' centre; 'b' bottom-centre; 'l' min-x end, bottom, centre y"""
    sx,sy,sz=[round(v,4) for v in size]; bev=min(bev,min(sx,sy,sz)*.45); key=('b',sx,sy,sz,round(bev,4),origin,m.name)
    if key not in _mesh:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
        if bev>.002: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3 if bev>.03 else 1,affect='EDGES',profile=.5)
        if origin=='b': bmesh.ops.translate(bm,vec=(0,0,sz/2),verts=bm.verts)
        if origin=='l': bmesh.ops.translate(bm,vec=(sx/2,0,sz/2),verts=bm.verts)
        _finish(bm,key,bev>.03)
    r=rot if isinstance(rot,tuple) else (0,0,rot)
    return ob('box',_mesh[key],loc,r,parent,m)
def cyl(r,h,loc,m,rot=(0,0,0),parent=None,r2=None,seg=20,origin='b'):
    r2=r if r2 is None else r2; key=('c',round(r,4),round(h,4),round(r2,4),seg,origin,m.name)
    if key not in _mesh:
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r2,depth=h)
        if origin=='b': bmesh.ops.translate(bm,vec=(0,0,h/2),verts=bm.verts)
        me=_finish(bm,key,False)
        for p in me.polygons: p.use_smooth=len(p.vertices)==4
    return ob('cyl',_mesh[key],loc,rot,parent,m)
def ball(r,loc,m,parent=None,scale=(1,1,1),half=False,seg=20):
    key=('s',round(r,4),scale,half,seg,m.name)
    if key not in _mesh:
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r)
        if half: bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-r*.05],context='VERTS')
        bmesh.ops.scale(bm,vec=scale,verts=bm.verts); _finish(bm,key,True)
    return ob('ball',_mesh[key],loc,(0,0,0),parent,m)
def capsule(r,l,loc,m,rot=(0,0,0),parent=None):
    """hangs down from origin: joint at top centre"""
    key=('cap',round(r,4),round(l,4),m.name)
    if key not in _mesh:
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=10,radius=r)
        for v in bm.verts:
            if v.co.z<-1e-5: v.co.z-=l
        _finish(bm,key,True)
    return ob('cap',_mesh[key],loc,rot,parent,m)
def text(s,loc,size,m,rot=(math.pi/2,0,0),font='pop7',ext=.015,parent=None,align='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ext; c.align_x=align; c.align_y='CENTER'
    p=os.path.join(ASSETS,font+'.ttf'); c.font=next((f for f in bpy.data.fonts if f.filepath==p),None) or bpy.data.fonts.load(p)
    c.resolution_u=4; o=bpy.data.objects.new('t',c); COL.objects.link(o)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(m)
    return ob('text',me,loc,rot,parent)
def picture(w,h,loc,m,rot=(math.pi/2,0,0),parent=None):
    me=bpy.data.meshes.new('pic'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    uv=me.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    me.materials.append(m); return ob('pic',me,loc,rot,parent)

# ---------- timeline ----------
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return x*x*x*(x*(6*x-15)+10)
def back(x):
    x=clamp(x); c=1.35; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def bounce(x):
    x=clamp(x)
    if x<.6: return (x/.6)**2
    y=(x-.8)/.2; return 1-.07*(1-y*y)
def anim(o,mode,t,d=.55,out=None,sfx=None,gain=.5):
    ANIM.append([o,mode,t,d,out,o.location.copy(),o.rotation_euler.copy(),o.scale.copy(),None])
    if sfx: SFX.append((t+(d*.6 if mode=='drop' else 0),sfx,gain))
    return o
def alive(o,a,b): return anim(o,'cut',a,.01,b)
def tree(o):
    r=[o]
    for c in o.children: r+=tree(c)
    return r
def compile_anim():
    for a in ANIM: a[8]=[x for x in tree(a[0]) if x.type!='EMPTY']
_state={}
def apply(t):
    hidden={}
    for a in ANIM:
        o,mode,ti,d,out,L,R,Sc,kids=a
        vis = t>=ti and (out is None or t<out+(.45 if mode not in('cut','lift') else 0))
        for k in kids:
            if not vis: hidden[k]=True
            else: hidden.setdefault(k,False)
        if not vis: continue
        x=(t-ti)/d; s=1.0; o.location=L; o.rotation_euler=R; sv=Vector((1,1,1))
        if mode=='pop': s=max(.001,back(x)); sv*=s
        elif mode=='drop':
            o.location=L+Vector((0,0,1.7*(1-bounce(x)))); sv*=min(1,.25+x*3)
        elif mode=='growx': sv.x=max(.001,ease(x))
        elif mode=='growz': sv.z=max(.001,ease(x))
        elif mode=='slide': o.location=L+Vector((0,0,5*(1-ease(x))))
        if out is not None and t>out and mode!='cut': sv*=max(.001,1-ease((t-out)/.4))
        o.scale=Vector((Sc.x*sv.x,Sc.y*sv.y,Sc.z*sv.z))
    for k,h in hidden.items():
        if _state.get(k)!=h: k.hide_render=h; _state[k]=h
    for f in FUNCS: f(t)
def pipe(pts,r,m,t0,t1,out=None,parent=None,elbow=True):
    """polyline of cylinders that grows from t0 to t1"""
    L=[ (Vector(b)-Vector(a)).length for a,b in zip(pts,pts[1:])]; T=sum(L); t=t0
    for (a,b),l in zip(zip(pts,pts[1:]),L):
        a=Vector(a);b=Vector(b); d=(t1-t0)*l/T
        q=(b-a).to_track_quat('Z','Y').to_euler()
        o=cyl(r,l,a,m,q,parent,seg=10); anim(o,'growz',t,max(d,.05),out)
        if elbow: e=ball(r*1.35,a,m,parent,seg=10); anim(e,'pop',t,.2,out)
        t+=d
    if elbow: anim(ball(r*1.35,pts[-1],m,parent,seg=10),'pop',t1,.2,out)
def path(pts,t):
    """[(t,x,y,z?)...] eased interpolation"""
    if t<=pts[0][0]: return Vector(pts[0][1:])
    for a,b in zip(pts,pts[1:]):
        if t<=b[0]: return Vector(a[1:]).lerp(Vector(b[1:]),ease((t-a[0])/(b[0]-a[0])))
    return Vector(pts[-1][1:])
