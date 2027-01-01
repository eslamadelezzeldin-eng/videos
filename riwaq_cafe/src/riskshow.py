"""The risk part, second design: every risk plays on its own full-size set; camera, light and action follow the words.
riskshow.py SCENE OUT WIDTH SAMPLES FROM TO k n  |  riskshow.py SCENE OUT WIDTH SAMPLES still t t t   (seconds of the risk part, 24 fps)"""
import sys,os,time
AV=sys.argv[1:]; sys.argv=['x']
from equip import *
R2=P/2; V0=.3; SCN=int(AV[0])
INK=mat('ink','#14264d',.6); OAK=mat('oak','#c99a62',.45,noise='#b0814f',kind='wood',scale=3); SEAL=mat('seal','#e02a20',.4,emit=.3); PNT=mat('pnt','#efe4d0',.7); TERRA=mat('terra','#c9784a',.7); MINT=mat('mint','#8fd0bd',.7)
GLD=mat('gld','#ffbe45',.28,metal=.7,emit=.12); CARDB=mat('cardb','#2a78f5',.3,emit=.5); WALL=mat('wallb','#1d3a70',.7); FLOOR=mat('floorw','#b98a58',.35,noise='#a2774a',kind='wood',scale=2); STAGE=mat('stage','#0d1c3e',.25)
GRN=mat('grn','#12b36e',.45,emit=.35); REDB=mat('redb','#e5190f',.45,emit=.35)
def emis(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
GLOW=mat('glow','#3f7dff',emit=4.); SIGN=mat('signw','#fff1d2',emit=5.); BULB=mat('bulb','#ffd9a0',emit=9.)
def setglow(m,col,k): n=emis(m); n.inputs['Emission Color'].default_value=(*col,1); n.inputs['Emission Strength'].default_value=k
mixc=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b)); cBLUE,cRED,cGRN=[tuple(srgb(c)[:3]) for c in('#3f7dff','#ff2414','#1fe08c')]
def tri(t,a,b,d=.5): return ease((t-a)/d)*(1-ease((t-b)/d))
# ---------- 1 fewer customers ----------
if SCN==1:
    EV,N20,LOSE,RATE,FIX,UNI,BUD,END=[x+V0 for x in(6.16,10.74,11.3,14.5,18.05,20.78,21.6,23.3)]
    box((80,60,.1),(0,10,-.45),STAGE,bev=0); cyl(7.3,.3,(0,0,-.34),INK,seg=96); cyl(7.1,.06,(0,0,-.05),FLOOR,seg=96); tor(7.32,.05,(0,0,-.16),GLOW,(0,0,0),None,110,8)
    box((11,.2,3.9),(0,3.1,0),WALL,origin='b'); box((11,.24,1.0),(0,3.09,0),OAK,origin='b'); box((11,.04,.04),(0,2.95,1.06),BULB,bev=0)
    [box((.07,.1,3.9),(-5.2+1.04*i,2.97,0),OAK,origin='b') for i in(0,1,2,8,9,10)]
    sg=empty((0,2.9,2.3)); text('Riwaq Café',(0,0,0),.95,SIGN,parent=sg,ext=.05)
    for i in range(14): # light columns behind the wall take the colour of the moment
        x=-6.5+i; box((.16,.16,2.6+1.5*abs(math.sin(i*1.9))),(x*1.25,5.2+.25*abs(x)*.3,0),GLOW,origin='b')
    ct=empty((1.1,2.0,0)); box((3.6,.7,1.0),(0,0,0),OAK,parent=ct,origin='b'); box((3.75,.82,.07),(0,0,1.0),MARBLE,parent=ct,origin='b'); box((3.5,.03,.04),(0,-.37,.14),BULB,parent=ct,bev=0)
    espresso((.55,.02,1.07),ct); grinder((-.3,.05,1.07),ct,INOX); cupstack((-.75,0,1.07),ct); possys((-1.4,0,1.07),ct)
    ba=person((1.5,2.6,0),-R2,NAVY,apron=DARK,hair=1); work(ba,'talk',-1,EV+1.5); work(ba,'clap',FIX+2,99)
    plant((-4.7,2.2,0),1.7,None,2); plant((4.6,2.2,0),1.6,None,5); plant((-5.6,-.4,0),1.3,None,7)
    LP=[]
    for x,y in((-3,.3),(-.6,-.4),(1.9,.2),(4.0,-.9)):
        q=empty((x,y,5.55)); cyl(.012,1.7,(0,0,-1.7),DARK,parent=q); cyl(.3,.24,(0,0,-1.95),GLD,parent=q,r2=.08,seg=32); ball(.1,(0,0,-1.95),BULB,q)
        l=bpy.data.lights.new('p','POINT'); l.color=srgb('#ffcf93')[:3]; l.shadow_soft_size=.12; o=bpy.data.objects.new('p',l); COL.objects.link(o); o.location=(x,y,3.2); LP.append(l)
    SEATS=[]; TB=((-3,.3),(-.6,-.6),(1.9,.1),(4.0,-1.0))
    for j,(x,y) in enumerate(TB):
        roundtable((x,y,0),.52,.72)
        for a in(.25,P-.25): tubchair((x+.95*math.cos(a),y+.95*math.sin(a),0),a+P,(TERRA,MINT)[j%2]); SEATS.append((x+.87*math.cos(a),y+.87*math.sin(a),a+P))
        cup((x+.12,y-.14,.765)); cup((x-.18,y+.1,.765),None,YEL)
    SH=[RED,YEL,BLUE,LEAF,ORG,WHITE,NAVY,RED]
    for j,(x,y,r) in enumerate(SEATS):
        o=EV+.15+.28*j; kw=dict(hair=j%4,skin=j%4,longhair=j%2==1)
        a=person((x,y,0),r,SH[j],sit=True,s=.9,**kw); alive(a['root'],-1,o); work(a,'sip' if j%3==0 else 'talk',-1,o,j,5)
        w=person((x,y,0),r,SH[j],s=.9,**kw); alive(w['root'],o,o+3.2); s=-1 if x<.4 else 1; walk(w,[(o,x,y),(o+.5,x+.1*s,y-.9),(o+2.9,s*(8.2+.3*j),-3.2-.25*j)]) # they get up and leave
        i=FIX+1.15+.17*j; kw=dict(hair=(j+2)%4,skin=(j+1)%4,longhair=j%2==0)
        n=person((x,y,0),r,SH[(j+3)%8],s=.9,**kw); alive(n['root'],i,i+1.75); s=-1 if x<.4 else 1; walk(n,[(i,s*6.6,-3.4-.2*j),(i+1.7,x,y-.35)])
        b=person((x,y,0),r,SH[(j+3)%8],sit=True,s=.9,**kw); alive(b['root'],i+1.75,99); work(b,'wave' if j%3==1 else 'talk',i+1.75,99,j,6)
    for j,(x,y) in enumerate(((-1.9,-2.5),(-.9,-2.9),(1.0,-2.6),(2.3,-2.9))): # more members come in and cheer
        i=UNI-.15+.2*j; n=person((x,y,0),R2,SH[(j*3+1)%8],hair=j,skin=(j+1)%4,longhair=j%2==1,s=.9); alive(n['root'],i,99); walk(n,[(i,(-7,-6.6,7,6.6)[j],-4),(i+1.5,x,y)]); work(n,'clap',i+1.7,99,j,9)
    # membership cards swing in from the camera
    for j,(x,y,z) in enumerate(((-1.2,-1.6,2.12),(.55,-1.9,2.28),(2.3,-1.6,2.12))):
        c=empty((x,y,z)); q=empty((0,0,0),0,c); box((1.45,.05,.9),(0,0,0),CARDB,parent=q,bev=.024); text('MEMBER',(-.15,-.04,.2),.22,WHITE,parent=q,ext=.01); text('Riwaq Café',(-.2,-.04,-.25),.15,GLD,parent=q,ext=.01); cyl(.13,.03,(.5,-.03,.18),GLD,(R2,0,0),q,seg=32); box((1.45,.02,.07),(0,-.03,-.03),GLD,parent=q,bev=0)
        t0=18.66+V0-.25+.16*j; alive(c,t0,99); L=Vector((x,y,z))
        FUNCS.append(lambda t,c=c,t0=t0,L=L,j=j:(setattr(c,'location',Vector((L.x*1.6,-9,5.5)).lerp(L,ease((t-t0)/.7))+Vector((0,0,.07*math.sin(t*2.4+j)))),setattr(c,'rotation_euler',(0,0,4*P*(1-ease((t-t0)/1.1))+.18*math.sin(t*1.7+j)))) and None)
    # revenue bars: they fall by a fifth, turn red, and grow back green
    br=empty((3.0,-2.7,0),-.1); br.scale=(.82,)*3; box((3.3,.95,.12),(0,0,0),INK,parent=br,origin='b'); BARS=[]
    for j in range(5):
        h=.75+.33*j; x=-1.2+.6*j; B=[box((.42,.42,1),(x,0,.12),m,parent=br,origin='b',bev=.02) for m in(GLOW,REDB,GRN)]; BARS.append((h,B))
    def bars(t):
        for j,(h,B) in enumerate(BARS):
            g=ease((t-(EV-.6+.08*j))/.5); d=ease((t-(N20+.07*j))/.28); u=back(clamp((t-(FIX+1.9+.1*j))/.5)) if t>FIX+1.9+.1*j else 0
            H=h*max(.01,g)*(1-.42*d)*(1+.9*u); k=2 if t>FIX+1.9+.1*j else 1 if t>N20+.07*j+.1 else 0
            for i,b in enumerate(B): b.scale=(1,1,H if i==k else .001); b.hide_render=i!=k
    FUNCS.append(bars)
    ar=empty((3.0,-2.9,2.2),-.1); ar.scale=(.9,)*3; a2=empty((0,0,0),0,ar); text('−20%',(0,0,0),1.05,REDB,parent=a2,ext=.09); anim(a2,'drop',N20-.1,.5,FIX-.1)
    KEY=[(0,(-8.5,-14.5,7.2),(.2,.4,1.3),31),(4.6,(-3.6,-11.2,3.3),(.1,.4,1.5),32),(EV-.1,(-2.6,-10.6,2.8),(.1,.4,1.5),32),(EV+1.2,(.9,-10.3,2.3),(.1,.3,1.4),31),(9.7,(2.2,-10.0,2.1),(.6,.2,1.4),31),(N20+.15,(1.0,-10.6,2.0),(1.2,-.6,1.45),33),(13.6,(-.3,-10.6,2.5),(1.2,-.6,1.5),34),(RATE+.6,(-1.4,-11.5,3.4),(.9,0,1.3),33),(FIX-.1,(-3.0,-11.6,3.7),(.6,0,1.3),33),(FIX+1.0,(-1.0,-11.8,3.0),(.5,0,1.45),32),(END+.5,(1.5,-10.3,2.6),(.4,0,1.4),32)]
    HIT=[(N20+.25,.16),(EV+.1,.05)]
    def mood(t):
        r=tri(t,EV+.4,FIX,.8); g=ease((t-FIX)/.7); setglow(GLOW,mixc(mixc(cBLUE,cRED,r),cGRN,g*.85),1.5+.5*g); fl=1-.9*r*(1 if t>EV+2.2 or math.sin(t*37)>-.2 else 0)
        setglow(SIGN,srgb('#fff1d2')[:3],5*fl); setglow(BULB,srgb('#ffd9a0')[:3],9*(1-.8*r)); [setattr(l,'energy',95*(1-.86*r)+25*g) for l in LP]
        KL.data.energy=1000*(1-.5*r)+100*g; RL.data.energy=430*r; GL.data.energy=260*g; BK.data.energy=500
compile_anim()
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); S.camera=co; cam.clip_end=300; cam.sensor_width=36; cam.shift_x=-.095; cam.shift_y=-.055
def camset(t): # smooth through the keys (monotone hermite), a knock at every hit
    i=max([j for j in range(len(KEY)-1) if KEY[j][0]<=t]+[0]); a,b=KEY[i],KEY[i+1]; h=b[0]-a[0]; x=clamp((t-a[0])/h); p0=KEY[max(0,i-1)]; p3=KEY[min(len(KEY)-1,i+2)]
    def H(k):
        A,B,A0,B3=(Vector(q[k]) for q in(a,b,p0,p3)); m=lambda P0,P1,t0,t1:(P1-P0)/max(.01,t1-t0); ma=m(A0,B,p0[0],b[0]) if i else Vector((0,0,0)); mb=m(A,B3,a[0],p3[0]) if p3 is not b else Vector((0,0,0))
        return A*(2*x**3-3*x*x+1)+ma*h*.6*(x**3-2*x*x+x)+B*(3*x*x-2*x**3)+mb*h*.6*(x**3-x*x)
    p,q=H(1),H(2); s=sum(A*math.exp(-(t-u)*7)*math.sin((t-u)*48) for u,A in HIT if 0<=t-u<1); q=q+Vector((.3*s,0,s)); co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); cam.lens=a[3]+(b[3]-a[3])*ease(x)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=srgb('#0c1d45'); bg.inputs[1].default_value=.6
def light(kind,loc,e,col,size,to=(0,0,1)):
    l=bpy.data.lights.new(kind,kind); l.energy=e; l.color=srgb(col)[:3]; o=bpy.data.objects.new(kind,l); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); l.size=size; o.visible_glossy=False; return o
KL=light('AREA',(-5,-7,7.5),900,'#ffe2bd',3.5); RL=light('AREA',(5.5,-5,6),0,'#ff3a24',4); GL=light('AREA',(5.5,-5,6),0,'#7dffc4',4); BK=light('AREA',(3,7.5,6.5),500,'#6f9bff',4)
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.55
S.render.engine='CYCLES'; S.render.use_persistent_data=True; c=S.cycles
c.use_adaptive_sampling=False; c.use_light_tree=False
for m in bpy.data.materials:
    if m.name!='glow': m.cycles.emission_sampling='NONE'
c.ao_bounces=1; c.use_fast_gi=True; c.ao_bounces=1; c.ao_bounces_render=1; w.light_settings.distance=1.5; w.light_settings.ao_factor=.5; c.use_denoising=True; c.denoising_quality='FAST'; c.denoising_prefilter='FAST'
c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=1; c.transparent_max_bounces=4; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=12
OUT,W_,SP=AV[1],int(AV[2]),int(AV[3]); S.render.resolution_x=W_; S.render.resolution_y=W_*9//16; c.samples=SP; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95; os.makedirs(OUT,exist_ok=True); STILL=AV[4]=='still'
fr=[round(float(x)*24) for x in AV[5:]] if STILL else list(range(round(float(AV[4])*24),round(float(AV[5])*24)))[int(AV[6])::int(AV[7])]
for f in fr:
    p=os.path.join(OUT,'%05d.jpg'%f)
    if not STILL and os.path.exists(p): continue
    s=time.time(); t=f/24; apply(t); mood(t); camset(t); c.seed=f%7; S.render.filepath=p; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-s,2),flush=True)
