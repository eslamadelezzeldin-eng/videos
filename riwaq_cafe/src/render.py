import sys,os,time
from scene import *
OUT=sys.argv[1]; W=int(sys.argv[2]); SP=int(sys.argv[3]); FPS=24
S.render.resolution_x=W; S.render.resolution_y=W*9//16; S.cycles.samples=SP
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
os.makedirs(OUT,exist_ok=True)
if sys.argv[4]=='stills': fr=[int(round(float(x)*FPS)) for x in sys.argv[5:]]
else:  # final: worker k of n over every 3D segment
    st,k=int(sys.argv[5]),int(sys.argv[6])
    fr=[f for a,b in ((0,10.2),(35.8,48.2),(56.8,100.2),(105.8,164.9),(167,177.5)) for f in range(int(a*FPS),int(b*FPS))][k::st]
SFXF=os.path.join(OUT,'..','sfx.json'); import json; json.dump(sorted([list(x) for x in SFX]),open(SFXF,'w'))
for f in fr:
    p=os.path.join(OUT,'%05d.jpg'%f)
    if sys.argv[4]!='stills' and os.path.exists(p): continue
    t=f/FPS
    S.cycles.samples=SP*3 if (t<11 or t>=167) else SP
    if not camset(t): continue
    s=time.time(); apply(t); S.render.filepath=p; S.cycles.seed=f%7
    bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-s,2),flush=True)
