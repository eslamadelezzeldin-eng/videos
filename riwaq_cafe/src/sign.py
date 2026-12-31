"""Modern main sign: ribbed dark fascia, floating light letters with a halo on the ribs, offset logo cube, one continuous light line"""
from lib import *
from props import book_logo
import numpy as np
X0,XW,ZH=-.12,10.24,2.3          # area covered by the halo map (x from X0, height from the fascia base)
BOOK=[]; POWER=[]                         # (socket, day strength) driven by power()
def lit(name,c,e):
    m=mat(name,c,.4,emit=e); POWER.append((next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'],e)); return m
def raster(objs,root,z0,R=100):
    """silhouette of the glowing parts in the x-z plane"""
    bpy.context.view_layer.update(); H,L=int(ZH*R),int(XW*R); a=np.zeros((H,L),np.float32); inv=root.matrix_world.inverted()
    for o in objs:
        M=inv@o.matrix_world; o.data.calc_loop_triangles(); v=[M@x.co for x in o.data.vertices]
        for t in o.data.loop_triangles:
            p=[((v[i].x-X0)*R,(v[i].z-z0)*R) for i in t.vertices]; (ax,ay),(bx,by),(cx,cy)=p; d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            if abs(d)<1e-6: continue
            x0,x1=max(0,int(min(q[0] for q in p))),min(L-1,int(max(q[0] for q in p))+1); y0,y1=max(0,int(min(q[1] for q in p))),min(H-1,int(max(q[1] for q in p))+1)
            if x1<x0 or y1<y0: continue
            Y,X=np.mgrid[y0:y1+1,x0:x1+1]; u=((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/d; w=((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/d
            a[y0:y1+1,x0:x1+1][(u>=-.02)&(w>=-.02)&(u+w<=1.02)]=1
    return a
def blur(a,s):
    H,L=a.shape; p=np.pad(a,((H//2,H//2),(200,200))); fy=np.fft.fftfreq(p.shape[0])[:,None]; fx=np.fft.rfftfreq(p.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(p)*np.exp(-2*(math.pi*s)**2*(fx**2+fy**2)),s=p.shape)[H//2:H//2+H,200:200+L].clip(0)
def halo_mat(name,base,img,root,z0,e):
    m=mat(name,base,.42); nt=m.node_tree; N=nt.nodes; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    tc=N.new('ShaderNodeTexCoord'); tc.object=root; mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(-math.pi/2,0,0); mp.inputs['Scale'].default_value=(1/XW,1/ZH,1/ZH)
    sx=N.new('ShaderNodeSeparateXYZ'); cx=N.new('ShaderNodeCombineXYZ'); fx=N.new('ShaderNodeMapRange'); fz=N.new('ShaderNodeMapRange'); N.remove(mp)
    for f,a,l in((fx,X0,XW),(fz,z0,ZH)): f.inputs['From Min'].default_value=a; f.inputs['From Max'].default_value=a+l
    ti=N.new('ShaderNodeTexImage'); ti.image=img; ti.extension='EXTEND'; K=nt.links.new
    K(tc.outputs['Object'],sx.inputs[0]); K(sx.outputs['X'],fx.inputs['Value']); K(sx.outputs['Z'],fz.inputs['Value']); K(fx.outputs['Result'],cx.inputs[0]); K(fz.outputs['Result'],cx.inputs[1]); K(cx.outputs[0],ti.inputs['Vector']); K(ti.outputs['Color'],b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=e; POWER.append((b.inputs['Emission Strength'],e)); return m
def build(g,W):
    z0=W+.06; H=1.86; LET=lit('sgl','#fff6e6',2.6); AMB=lit('sga','#ffb23e',2.6); BLU=lit('sgb2','#7fb4ff',2.4); LINE=lit('sgn','#ffc873',5)
    D=mat('sgd','#0c1018',.5); C0,C1=.45,2.75; CH=2.12
    glow=[text('Riwaq Café',(6.42,-.50,z0+1.17),1.34,LET,parent=g,ext=.045)]
    SLO=lit('sgs','#ffb84a',1.9)
    for s,x in(('Study.',4.50),('Work.',6.13),('Connect.',8.10)): text(s,(x,-.47,z0+.29),.42,SLO,parent=g,ext=.02)
    _,pg=book_logo(((C0+C1)/2,-.70,z0+.66),.82,lit('sgp','#174fb4',.62),lit('sge','#ffd48a',3.0),g,.07); BOOK.extend(pg)
    def rgb(a,near,far,k): return sum(k_*blur(a,s)[...,None]*np.array(srgb(c)[:3]) for s,c,k_ in((5,near,k),(14,near,k*.9),(34,far,k*.9)))
    im=rgb(raster(glow,g,z0),'#fff0d2','#ff9a2e',.75)+rgb(raster(pg,g,z0),'#ffdca0','#ff9428',.62); im=np.clip(im,0,1)
    I=bpy.data.images.new('halo',im.shape[1],im.shape[0],float_buffer=True); px=np.ones(im.shape[:2]+(4,),np.float32); px[...,:3]=im; I.colorspace_settings.name='Linear Rec.709'; I.pixels.foreach_set(px.ravel()); I.update(); I.pack()
    RIB=halo_mat('sgrib','#1a2230',I,g,z0,1.5); CUB=halo_mat('sgcub','#0f1c3a',I,g,z0,1.5)
    box((10.7,.14,H),(5,-.26,z0),D,parent=g,origin='b',bev=.01)
    n=70
    for i in range(n): 
        x=-.28+(10.56)*(i+.5)/n; box((.092,.07,H-.04),(x,-.35,z0+.02),RIB,parent=g,origin='b',bev=.012)
    # logo cube, taller than the fascia and standing forward
    box((C1-C0,.42,CH),((C0+C1)/2,-.42,z0-.06),CUB,parent=g,origin='b',bev=.02)
    for x in(C0+.05,C1-.05): box((.03,.03,CH-.1),(x,-.645,z0-.01),BLU,parent=g,origin='b',bev=0)
    for z in(z0-.01,z0+CH-.11): box((C1-C0-.1,.03,.03),((C0+C1)/2,-.645,z+.015),BLU,parent=g,bev=0)
    # one light line: out of the cube, under the name, up the end of the fascia and back over it
    box((10.28-C1,.04,.04),((C1+10.28)/2,-.41,z0+.04),LINE,parent=g,bev=0); box((.04,.04,H-.04),(10.28,-.41,z0+.02),LINE,parent=g,origin='b',bev=0); box((2.6,.04,.04),(9.0,-.41,z0+H-.02),LINE,parent=g,bev=0)
def power(t,on,off):
    """day: softly lit; evening: dark until the opening moment, then it strikes on"""
    if t<off: u=.8
    elif t<on: u=.05
    else: s=t-on; u=.75 if s<.07 else .1 if s<.16 else 1.05 if s<.24 else .25 if s<.36 else 1.15
    for k,e in POWER: k.default_value=e*u
