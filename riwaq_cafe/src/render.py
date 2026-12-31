import sys,os,time
from scene import *
OUT=sys.argv[1]; W=int(sys.argv[2]); SP=int(sys.argv[3]); FPS=24
S.render.resolution_x=W; S.render.resolution_y=W*9//16; S.cycles.samples=SP
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
os.makedirs(OUT,exist_ok=True)
if sys.argv[4]=='stills': fr=[int(round(float(x)*FPS)) for x in sys.argv[5:]]
elif sys.argv[4]=='range': fr=list(range(int(float(sys.argv[5])*FPS),int(float(sys.argv[6])*FPS)))[int(sys.argv[8])::int(sys.argv[7])]
elif sys.argv[4]=='logo':  # logo k of n: the closing scene alone, the building is unlinked so frames are quick
    keep=set(tree(logo))|{co}|set(lk); [COL.objects.unlink(o) for o in list(COL.objects) if o not in keep]
    fr=list(range(int(167*FPS),int(181.6*FPS)))[int(sys.argv[5])::int(sys.argv[6])]
elif sys.argv[4]=='final':  # final: worker k of n over every 3D segment
    st,k=int(sys.argv[5]),int(sys.argv[6])
    fr=[f for a,b in ((0,10.2),(35.8,48.2),(56.8,100.2),(105.8,164.9),(167,177.5)) for f in range(int(a*FPS),int(b*FPS))][k::st]
elif sys.argv[4]=='patch': # patch FRAMES OUT k n | patch FRAMES OUT list f f plan_E4 ..: only the picture area around the two logos is rendered and laid into finished frames
    import cv2
    SRC_,mode=sys.argv[5],sys.argv[6]
    todo=sys.argv[7:] if mode=='list' else [f for a,b in((82,100.2),(105.8,164.9)) for f in range(int(a*FPS),int(b*FPS))][int(mode)::int(sys.argv[7])]
    from patch import lay,area as ar_; area=lambda:ar_(S,co,((WALLBOOK,.16,6.8),(msign.BOOK,.26,-.75)))
    os.makedirs(OUT,exist_ok=True)
    for f in todo:
        nm=str(f) if str(f).startswith('plan') else '%05d'%int(f); src=os.path.join(SRC_,nm+'.jpg'); dst=os.path.join(OUT,nm+'.jpg')
        if os.path.exists(dst) or not os.path.exists(src): continue
        s=time.time(); S.cycles.samples=SP
        if nm.startswith('plan'): n=nm[5:]; apply(PLAN[n][0]); [setattr(q,'hide_render',True) for q in tree(fac)+tree(tr)] if n=='B5' else 0; plancam(n,.5)
        else:
            t=int(f)/FPS
            if not camset(t): continue
            apply(t); S.cycles.seed=int(f)%7
        A_=area()
        if not A_: continue
        im=lay(S,cv2.imread(src),A_,os.path.join(OUT,'_%s'%nm))
        cv2.imwrite(dst,im,[cv2.IMWRITE_JPEG_QUALITY,96]); print('F',nm,round(time.time()-s,2),[tuple(round(v,2) for v in q) for q in A_],flush=True)
    print('PATCHED'); sys.exit()
SFXF=os.path.join(OUT,'..','sfx.json'); import json; json.dump(sorted([list(x) for x in SFX]),open(SFXF,'w'))
if sys.argv[4]=='plan': # plan CODE...: one clean wide still per inserted plan shot (the push-in is done by assemble), and where each box lands
    from bpy_extras.object_utils import world_to_camera_view as wv
    S.cycles.samples=SP; LF=os.path.join(OUT,'..','land.json')
    for n in sys.argv[5:]:
        T0,W3=PLAN[n]; apply(T0); [setattr(q,'hide_render',True) for q in tree(fac)+tree(tr)] if n=='B5' else 0; plancam(n,.5); S.render.filepath=os.path.join(OUT,'plan_%s.jpg'%n); bpy.ops.render.render(write_still=True)
        c=wv(S,co,Vector(W3)); print('P',n,round(c.x*1920),round((1-c.y)*1080),flush=True)
    sys.exit()
for f in fr:
    p=os.path.join(OUT,'%05d.jpg'%f)
    if sys.argv[4]!='stills' and os.path.exists(p): continue
    t=f/FPS
    S.cycles.samples=SP*3 if (t<11 or t>=167) else SP
    if not camset(t): continue
    s=time.time(); apply(t); S.render.filepath=p; S.cycles.seed=f%7
    bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-s,2),flush=True)
