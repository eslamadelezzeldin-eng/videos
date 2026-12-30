"""Points on the real building (and its colours) plus the camera of the light teaser.  cloud.py OUT.npz CAM.json"""
import sys,json; A_=sys.argv[1:]; sys.argv=['x']; from scene import *
import numpy as np
apply(153.5); bpy.context.view_layer.update(); r=np.random.default_rng(2); PT=[];CL=[];KD=[]
dg=bpy.context.evaluated_depsgraph_get(); L=[]
for o in tree(site):
    if o.type!='MESH' or o.hide_render: continue
    me=o.evaluated_get(dg).to_mesh(); n=len(me.vertices)
    if not n or not len(me.loop_triangles): me.calc_loop_triangles()
    if not n: continue
    v=np.empty(n*3); me.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    if v[:,0].max()<-9 or v[:,0].min()>19 or v[:,1].min()>12 or v[:,1].max()<-9: continue
    t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); e=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
    m=o.active_material; nm=m.name if m else ''; b=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None) if m and m.node_tree else None; c=np.array((b.inputs['Base Color'].default_value if b else m.diffuse_color if m else (.6,.6,.6,1))[:3]); em=b.inputs['Emission Strength'].default_value if b else 0
    x0,y0=v[:,:2].min(0); x1,y1=v[:,:2].max(0); inside=x0>-.8 and x1<10.8 and y0>-3 and y1<7.8
    ar=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)/2; el=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1); L.append((v,t,e,ar,el,c,em,inside)); 
SA=sum(min(a[3].sum(),60)*(1 if a[7] else .12) for a in L); SE=sum(min(a[4].sum(),60)*(1 if a[7] else .3) for a in L); NA,NE=230000,250000
for v,t,e,ar,el,c,em,ins in L:
    k=int(NA*min(ar.sum(),60)*(1 if ins else .12)/SA+r.random())
    if k and ar.sum()>0: j=r.choice(len(t),k,p=ar/ar.sum()); a,b=r.random((2,k)); s=a+b>1; a[s],b[s]=1-a[s],1-b[s]; PT.append(v[t[j,0]]+a[:,None]*(v[t[j,1]]-v[t[j,0]])+b[:,None]*(v[t[j,2]]-v[t[j,0]])); CL.append(np.tile(c,(k,1))); KD.append(np.full(k,1.*ins+4*(em>1)))
    k=int(NE*min(el.sum(),60)*(1 if ins else .3)/SE+r.random())
    if k and el.sum()>0: j=r.choice(len(e),k,p=el/el.sum()); a=r.random(k); PT.append(v[e[j,0]]+a[:,None]*(v[e[j,1]]-v[e[j,0]])); CL.append(np.tile(c,(k,1))); KD.append(np.full(k,2.+1.*ins-1+4*(em>1)))
p,c,k=np.concatenate(PT),np.concatenate(CL),np.concatenate(KD); np.savez(A_[0],p=p.astype('f4'),c=c.astype('f4'),k=k.astype('f4')); print('pts',len(p),p.min(0),p.max(0))
S.render.resolution_x,S.render.resolution_y=1920,1080
def real(t): camset(151.2+(t-8.125)); return co.location.copy(),(co.matrix_world.to_3x3()@Vector((0,0,-1))) if False else (co.rotation_euler.to_matrix()@Vector((0,0,-1))),cam.lens
P1,D1,L1=real(8.125); dist=(Vector((5,0,2.2))-P1).length
KEYS=[(0,(5,-9,27),(5,3,0),24),(2.6,(-9.5,-13,13),(5,2.5,1.0),25),(5.2,(15.5,-13.5,6.0),(5,2.0,1.6),26),(7.6,tuple(P1),tuple(P1+D1*dist),L1),(8.125,tuple(P1),tuple(P1+D1*dist),L1)]
o={}
for f in range(240):
    t=f/24
    if t>=7.6: q,d,l=real(t); g=q+d
    else:
        i=max(j for j in range(len(KEYS)-1) if KEYS[j][0]<=t); a,b=KEYS[i],KEYS[i+1]; h=b[0]-a[0]; x=(t-a[0])/h
        tan=lambda j,c: Vector((0,0,0)) if j in(0,3) else (Vector(KEYS[j+1][c])-Vector(KEYS[j-1][c]))/(KEYS[j+1][0]-KEYS[j-1][0])*.9
        H=lambda c:(2*x**3-3*x*x+1)*Vector(a[c])+(x**3-2*x*x+x)*h*tan(i,c)+(3*x*x-2*x**3)*Vector(b[c])+(x**3-x*x)*h*tan(i+1,c); q,g=H(1),H(2); l=a[3]+(b[3]-a[3])*ease(x)
    co.location=q; co.rotation_euler=(g-q).to_track_quat('-Z','Y').to_euler(); cam.lens=l; bpy.context.view_layer.update(); o[f]=[list(r_) for r_ in co.calc_matrix_camera(dg,x=1920,y=1080)@co.matrix_world.inverted()]
json.dump(o,open(A_[1],'w')); print('cloud ok')
