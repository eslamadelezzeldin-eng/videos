"""Render only the picture area around the logos and lay it into a finished frame (render.py patch, city.py with PATCH=dir)"""
import os,bpy,cv2,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as wv
def area(S,co,books):
    bpy.context.view_layer.update(); R_=[]
    for bk,pad,yy in books:
        if co.matrix_world.translation.y>yy: continue
        q=[o.matrix_world@Vector(c) for o in bk if not o.hide_render for c in o.bound_box]
        if not q or max((a-q[0]).length for a in q)<.05: continue
        c=[wv(S,co,p) for p in q]
        if min(p.z for p in c)<.05: continue
        x0,x1,y0,y1=min(p.x for p in c),max(p.x for p in c),1-max(p.y for p in c),1-min(p.y for p in c); m=pad*(x1-x0)*1.0; n_=m*16/9; x0,x1,y0,y1=max(0,x0-m),min(1,x1+m),max(0,y0-n_),min(1,y1+n_)
        if x1-x0>.006 and y1-y0>.006: R_.append((x0,y0,x1,y1))
    return R_
def lay(S,im,A_,tmp):
    r_=S.render; Ht,Wd=im.shape[:2]
    for i,(x0,y0,x1,y1) in enumerate(A_):
        a,b,c,d=int(x0*Wd),int(y0*Ht),min(Wd,int(x1*Wd)+1),min(Ht,int(y1*Ht)+1); r_.use_border=True; r_.use_crop_to_border=False; r_.border_min_x,r_.border_max_x,r_.border_min_y,r_.border_max_y=a/Wd,c/Wd,1-d/Ht,1-b/Ht
        r_.filepath=tmp+'_%d.png'%i; r_.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); p=cv2.imread(r_.filepath)[:,:,:3]; os.remove(r_.filepath)
        e=max(3,int(.05*(c-a))); xx=np.arange(Wd,dtype=np.float32); yy=np.arange(Ht,dtype=np.float32); up=lambda v,lo,hi,L:np.clip(np.minimum((v-lo-1)/e if lo>0 else 9,(hi-2-v)/e if hi<L else 9),0,1); m=(up(xx,a,c,Wd)[None]*up(yy,b,d,Ht)[:,None])[...,None]; im=(im*(1-m)+p*m+.5).astype(np.uint8)
    r_.use_border=False; return im
