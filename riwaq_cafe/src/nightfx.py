"""Fireworks that draw the logo over the night city.   nightfx.py CITYFRAMES CAM.json LOGO.png OUT [f,f,f]
Everything is a function of time, projected with the camera of city.py, hidden behind the buildings and mirrored in the water with the masks it writes."""
import sys,os,json,cv2,numpy as np,fx
from fx import *
from multiprocessing import Pool
FR,CAM,LOGO,OUT=sys.argv[1:5]; PM={int(k):np.array(v) for k,v in json.load(open(CAM)).items()}; HIT=8.0; SLT=[4.6,5.73,6.83]; LY,LZ,SC_,CX,WZ=150.,60.0,22.5,5.,-1.25
RED=np.array([.25,.35,1.]); PURP=np.array([1.,.35,.75]); GREEN=np.array([.45,1.,.45]); CY=np.array([1.,.9,.45]); PAL=[GOLD,BLUE,WARM,RED,PURP,CY]
# ---------- the logo as points and as a flat picture ----------
_L=cv2.imread(LOGO); _h,_w=_L.shape[:2]; k_=6.4/_w
def part(m): ys,xs=np.nonzero(m); return np.c_[(xs-_w/2)*k_,(_h/2-ys)*k_+1.9]
_b,_g,_r=[_L[...,i]>128 for i in range(3)]; WHT_=_b&_g&_r; BK1,BK2,NAME,WRD=part(_b&~_g),part(_r&~_g),part(WHT_),part(_g&~_r)
def world(p): return np.c_[CX+p[:,0]*SC_,np.full(len(p),LY),LZ+(p[:,1]-1.62)*SC_]
def pick(p,n,s): return p[R(s).permutation(len(p))[:n]]
B1,B2,NM=pick(BK1,3600,1),pick(BK2,3600,2),pick(NAME,5200,3); WD=[pick(WRD[(WRD[:,0]>a)&(WRD[:,0]<b)],1500,4+i) for i,(a,b) in enumerate(((-9,-.9),(-.9,.8),(.8,9)))]
TEX=np.zeros((_h,_w,3),np.float32); TEX[_b&~_g]=(.66,.22,.045); TEX[_r&~_g]=(.42,.78,1.); TEX[WHT_]=(.90,.97,1.); TEX[_g&~_r]=(.36,.76,1.); GLOW=1-.85*(_b&~_g)[...,None].astype(np.float32) # royal blue pages stay clean, the lit edges and letters glow gold
WC=[w[:,0].mean() for w in WD]
def quad(P,mir=False): # logo picture corners -> pixels
    q=np.array([[-3.2,1.9+_h*k_/2],[3.2,1.9+_h*k_/2],[3.2,1.9-_h*k_/2],[-3.2,1.9-_h*k_/2]]); w=world(q)
    if mir: w[:,2]=2*WZ-w[:,2]
    x,y,_=proj(P,w); return cv2.getPerspectiveTransform(np.float32([[0,0],[_w,0],[_w,_h],[0,_h]]),np.float32(np.c_[x,y]))
class Sky: # every light goes to the sky and, stretched by the ripples, to the water
    def __init__(s,P,t): s.P=P; s.a=Pts(); s.w=Pts(); s.r=R(int(t*24)); s.k=np.linalg.norm(np.linalg.svd(P[[0,1,3],:3])[2][2])*0+1
    def add(s,p,col,a,mir=.55,size=30.):
        s.a.add(s.P,p,col,np.asarray(a)*size)
        if mir>0: q=p.copy(); d=q[:,1]+66; q[:,2]=2*WZ-q[:,2]+s.r.normal(0,1,len(q))*(.045*d); q[:,0]+=s.r.normal(0,1,len(q))*.006*d; s.w.add(s.P,q,col,np.asarray(a)*size*mir)
def burst(S,c,X,col,rad,n,seed,g=1.,life=2.4,kind=0,q=0.):
    if not 0<=X<life: return
    r=R(seed); d=r.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; sp=rad*(r.uniform(.86,1.05,n) if kind!=2 else r.uniform(.2,1.05,n)); K=2.3
    if kind==1: d=d*np.array([1,1,.12]); d[:,2]+=.25*d[:,0]; d/=np.linalg.norm(d,axis=1)[:,None] # ring
    n=int(n*.42); d,sp=d[:n],sp[:n]; rad*=1.12; sp=sp*1.12
    two=np.where(r.random(n)[:,None]<.28,WARM,col)
    for lag,w in[(.018*q_,(1-q_/14)**1.3) for q_ in range(13)]: # a drawn-out tail, not a dot
        Y=X-lag
        if Y<0: continue
        p=np.array(c)+d*(sp*(1-np.exp(-K*Y)))[:,None]; p[:,2]-=(3.2 if kind!=3 else 7.)*Y*Y*rad/22; tw=.55+.45*np.sin(q*r.uniform(16,34,n)+r.uniform(0,6,n)) if X>.7 else 1.
        S.add(p,two*(1-.0*lag),g*w*cl(1-X/life)**1.4*tw*(.25+1.0*np.exp(-3.5*X)+.75*cl(X/.4))*.40)
    if X<.22: S.add(np.array(c)+r.normal(0,.6,(60,3)),np.array([1.,1.,1.]),np.full(60,g*(1-X/.22)*3.2))
def rocket(S,c,t0,t,up=.75,seed=0):
    u=(t-(t0-up))/up
    if 0<u<1:
        r=R(seed); n=120; b=np.sort(r.random(n))*.32; v=cl(u-b,0,1); z=c[2]*(1-(1-v)**1.7); p=np.c_[c[0]+(c[0]*.02)*(1-v)+r.normal(0,.10,n)*(1+b*9),np.full(n,c[1]),z]; S.add(p,WARM,(1-b/.32)**1.5*.5*(u>b))
def draw(S,pts,ta,t,src,col,seed): # sparks fly out of a burst and settle on the shape
    r=R(seed); n=len(pts); w=world(pts); u=(t-ta)/(.62+.25*r.random(n)); ok=u>0; e=1-(1-cl(u))**3; s=np.array(src)+r.normal(0,1.2,(n,3)); mid=np.c_[r.normal(0,9,n),r.normal(0,5,n),r.uniform(2,14,n)]
    for lag,g in((0,1.),(.03,.6),(.06,.35)):
        q=1-(1-cl(u-lag))**3; p=s+(w-s)*q[:,None]+mid*(4*q*(1-q))[:,None]; a=np.where(u<1.15,1.,np.exp(-(u-1.15)*1.1)); S.add(p,col,ok*a*g*.17*(1 if lag==0 else (u<1)))
# second, x, z, colour, radius, dots, kind: on the beats of the last chord
FIN=[(0,-62,64,0,30,1100,0),(0,72,66,1,30,1100,0),(.16,-28,40,2,16,500,2),(.16,40,40,2,16,500,2),(.625,-88,88,4,27,900,0),(.625,98,86,3,27,900,0),(1.25,-58,98,1,30,1100,3),(1.25,68,98,0,34,1200,3),(1.25,5,120,2,26,900,0),(1.875,-98,58,3,24,800,0),(1.875,108,60,4,24,800,0),(2.5,-66,80,2,32,1200,3),(2.5,78,82,2,32,1200,3),(3.125,-96,96,1,24,800,1),(3.125,104,96,0,24,800,1),(3.75,-60,62,5,25,900,0),(3.75,72,64,3,25,900,0),(4.375,-80,96,0,30,1100,3),(4.375,90,94,0,30,1100,3),(5.0,-100,64,4,22,700,0),(5.0,108,66,1,22,700,0)]
SPR=[(-46,.0),(-60,.12),(70,.12),(56,0)] # gold fountains from the far bank
def f(i):
    t=i/24; x=t-HIT; P=PM[i]; im=cv2.resize(cv2.imread(f'{FR}/{i:05d}.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255; mk=cv2.GaussianBlur(cv2.resize(cv2.imread(f'{FR}/m{i:05d}.png'),(W,H)),(0,0),.8).astype(np.float32)/255; sky=(1-mk[...,1])[...,None]; wat=mk[...,0][...,None]
    dark=1-.95*ease((t-7.05)/.75) if x<0 else 1.; S=Sky(P,t)
    # stars
    if t>1.6:
        r=R(77); n=900; th=r.uniform(-1.1,1.1,n); el=np.arcsin(r.uniform(.03,.9,n)); p=np.c_[CX+1500*np.sin(th)*np.cos(el),1500*np.cos(th)*np.cos(el),1500*np.sin(el)]; S.a.add(P,p,np.array([1.,.93,.85]),.9*30*r.random(n)**5*(.65+.35*np.sin(t*r.uniform(1,5,n)+r.uniform(0,6,n))))
    # book page by page, name letter by letter, each out of its own burst
    if 1.9<t<HIT+1.2:
        for j,(sx,t0) in enumerate(((-24,2.55),(34,2.75),(5,3.0))): c=(sx,LY,(60,62,96)[j]); rocket(S,c,t0,t,.62,j); burst(S,c,t-t0,PAL[(0,1,2)[j]],20,700,40+j,.8,1.7,0,t)
        if t<HIT:
            o=.85*dark+.0
            for pts,col,src,t0,sd in((B1,BLUE*np.array([1.,.7,.45]),(34,LY,62),2.75,5),(B2,GOLD,(-24,LY,60),2.55,6)): draw(S,pts,t0+.12+.30*(pts[:,1]-pts[:,1].min())/1.4,t,src,col*o,sd)
            draw(S,NM,3.0+.12+.62*(NM[:,0]+1.8)/3.6,t,(5,LY,96),WARM*o,7)
            for j,s0 in enumerate(SLT): c=(CX+WC[j]*SC_*1.25,LY,LZ-22); rocket(S,c,s0-.30,t,.5,20+j); burst(S,c,t-s0+.30,[GOLD,BLUE,GOLD][j],15,600,60+j,.85,1.6,0,t); draw(S,WD[j],s0-.24+.25*(WD[j][:,0]-WD[j][:,0].min()),t,c,GOLD*o,8+j)
            for j,s0 in enumerate(SLT): # and a pair of shells left and right
                for s in(-1,1): c=(CX+s*(66+12*j),LY-20,(56,70,84)[j]); rocket(S,c,s0,t,.6,80+j); burst(S,c,t-s0,PAL[(1,0,4)[j]],19,650,90+j*2+s,.8,2.0,0,t)
    if 7.0<t<HIT+.04: # everything is pulled in before the last chord
        r=R(21); n=3200; u=cl((t-7.0-r.uniform(0,.35,n))/.62); th=r.uniform(0,6.28,n)+2.4*u; rad=r.uniform(50,130,n)*(1-u**2.4)+1; S.add(np.c_[CX+rad*np.cos(th),np.full(n,LY),LZ+10+rad*.55*np.sin(th)],mixcol(r,n),cl(u*3)*(1-.75*u**3)*.55)
    if x>=0:
        A=np.concatenate([B1[:2200],B2[:2200],NM[:2600]]+[w[:500] for w in WD]); w=world(A); r=R(31); n=len(A); d=w-np.array([CX,LY,LZ]); d+=r.normal(0,14,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; sp=r.gamma(2.4,17,n); life=r.uniform(.8,3.2,n)
        for lag,g in((0,1.),(.04,.6),(.09,.35)): Y=max(0.,x-lag); p=w+d*(sp*(1-np.exp(-1.9*Y)))[:,None]; p[:,2]-=2.6*Y*Y; S.add(p,mixcol(R(32),n),g*cl(1-x/life)**1.3*(.35+.65*(.5+.5*np.sin(t*r.uniform(12,28,n)+r.uniform(0,6,n))))*(.2+.8*cl(x/.35))*.5)
        for j,(dt,cx,cz,k,rad,n,kd) in enumerate(FIN): c=(cx,LY+(j%3)*12-10,cz); (rocket(S,c,HIT+dt,t,.7,200+j) if dt>.3 else 0); burst(S,c,x-dt,PAL[k],rad,n,100+j,1.05,3.1 if kd==3 else 2.5,kd,t)
        for j,(sx,dl) in enumerate(SPR): # fountains
            g=cl((x-dl)/.2)*cl((5.2-x)/1.2)
            if g>0: r=R(300+j+int(t*24)*7); n=650; q=r.random(n)*1.5; v=r.uniform(20,31,n); z=v*q-10*q*q; p=np.c_[sx+r.normal(0,1,n)*(.6+3.2*q),np.full(n,58.),12+z]; S.add(p,WARM*.6+GOLD*.4,g*(1-q/1.5)*.30*(z>-6))
    B_=S.a.b.reshape(H,W,3); h_=cv2.resize(B_,(W//4,H//4),interpolation=cv2.INTER_AREA); G_=lambda q:cv2.resize(cv2.GaussianBlur(h_,(0,0),q),(W,H)); add=(cv2.GaussianBlur(B_,(0,0),1.0)*8+G_(1.6)*9+G_(9)*9)*sky+S.w.img(1.3,.55)*wat
    # flat neon logo grows out of the sparks
    on=np.zeros((_h,_w),np.float32); xs=(np.arange(_w)-_w/2)*k_; zs=(_h/2-np.arange(_h))*k_+1.9; XX,ZZ=np.meshgrid(xs,zs); bk=ZZ>1.9
    if t>2.4: on=np.where(bk,cl((t-3.35-.30*(ZZ-1.9)/1.4)/.4),on); on=np.where((ZZ<=1.9)&(ZZ>.75),cl((t-3.62-.62*(XX+1.8)/3.6)/.35),on)
    for j,s0 in enumerate(SLT): on=np.where((ZZ<=.75)&(abs(XX-WC[j])<.8),cl((t-s0-.22)/.3),on)
    pul=.92*(dark if x<0 else 1.)*(1+(1.3*np.exp(-2.2*x) if x>=0 else 0)+sum(.22*np.exp(-3*(t-s)) for s in SLT if t>=s)*(x<0))
    if on.max()>0:
        tx=TEX*(on*pul)[...,None]
        for a0 in(1.9,4.0): # a glint runs over the letters
            if 0<x-a0<1: tx=tx*(1+1.1*np.exp(-((XX+.5*(ZZ-1.5)-(-4+8*(x-a0)))/.25)**2))[...,None]
        lg=cv2.warpPerspective(tx.astype(np.float32),quad(P),(W,H),flags=cv2.INTER_AREA); al=cv2.warpPerspective(on.astype(np.float32)*(_L.max(2)>128),quad(P),(W,H),flags=cv2.INTER_AREA)[...,None]; h=cv2.resize(cv2.warpPerspective((tx*GLOW*np.array([.42,.76,1.])).astype(np.float32),quad(P),(W,H),flags=cv2.INTER_AREA),(W//4,H//4),interpolation=cv2.INTER_AREA); up=lambda q:cv2.resize(cv2.GaussianBlur(h,(0,0),q),(W,H))
        rf=cv2.warpPerspective(tx.astype(np.float32),quad(P,True),(W,H),flags=cv2.INTER_AREA); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); s_=np.maximum(yy-H*.8,0)/H; dx=(np.sin(yy*.55+t*5+np.sin(xx*.013+t)*2)+.6*np.sin(yy*.21-t*3.3+xx*.01))*(3+34*s_); dy=(np.sin(xx*.05+t*4+yy*.3)+np.sin(xx*.021-t*2.7+yy*.11))*(2.5+26*s_)
        rf=cv2.remap(rf,xx+dx,yy+dy,cv2.INTER_LINEAR); rf=cv2.GaussianBlur(rf,(0,0),sigmaX=1.6,sigmaY=7)*(.55+.45*np.sin(yy*.9+3*np.sin(xx*.02+t*2))[...,None])
        dim=1-.55*al*sky; im=im*dim; add=add*(1-.6*al)+(lg*1.0+up(2.5)*.55+up(9)*.75+up(26)*.75)*sky+rf*.45*wat+cv2.GaussianBlur(rf,(0,0),14)*.6*wat
    # beams of light sweep the sky from the skyline
    if x>.3 or 2.4<t<6.9:
        g=(.55*cl((x-.3)/.6)*cl((6.0-x)/1.0) if x>0 else .30*cl((t-2.4)/.8)*cl((6.9-t)/.5)); B=np.zeros((H//2,W//2),np.float32)
        for j,(sx,sy) in enumerate(((-105,120),(-70,140),(80,140),(118,120))):
            a=(.30 if sx<0 else -.30)+.42*np.sin(t*(.8+.13*j)+j*1.7); p=np.array([[sx,sy,14.],[sx+260*np.sin(a),sy,14+260*np.cos(a)]]); px,py,_=proj(P,p); dx,dy=px[1]-px[0],py[1]-py[0]; L=np.hypot(dx,dy); Y,X=np.mgrid[0:H,0:W:1][:, ::2, ::2].astype(np.float32); u=((X-px[0])*dx+(Y-py[0])*dy)/L; v=((X-px[0])*dy-(Y-py[0])*dx)/L; wd=5+.075*np.maximum(u,0); B+=np.where(u>0,np.exp(-(v/wd)**2)*np.exp(-u/620)*9/(wd+4),0)
        add=add+cv2.resize(B,(W,H))[...,None]*np.array([1.,.82,.62])*g*sky
    smoke=cv2.GaussianBlur(cv2.resize(S.a.b.reshape(H,W,3),(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),16); add=add+cv2.resize(smoke,(W,H))*14*sky
    if x>=0: add=add+(.75*np.exp(-13*x)+.10*np.exp(-2.4*x))*np.array([.8,.92,1.])
    # bloom of the city itself
    h=cv2.resize(np.maximum(im-.62,0),(W//4,H//4),interpolation=cv2.INTER_AREA); im=im+cv2.resize(cv2.GaussianBlur(h,(0,0),3),(W,H))*.45+cv2.resize(cv2.GaussianBlur(h,(0,0),13),(W,H))*.5
    o=im+add.astype(np.float32); o=np.where(o>.72,.72+.28*np.tanh((o-.72)/.5),o)
    if x>=0: z=1+.035*np.exp(-5*x); q=8*np.exp(-4.5*x); M=cv2.getRotationMatrix2D((W/2,H/2),0,z); M[:,2]+=(q*np.sin(x*71),q*np.cos(x*59)); o=cv2.warpAffine(o.astype(np.float32),M,(W,H),borderMode=cv2.BORDER_REFLECT)
    o=o*ease(t/.3)*(1-ease((t-13.75)/.75)); g=R(i).normal(0,.006,(H,W,1)); cv2.imwrite(f'{OUT}/{i:05d}.jpg',(cl(o+g)*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); cv2.setNumThreads(1); L=[int(a) for a in sys.argv[5].split(',')] if len(sys.argv)>5 else range(350); Pool(int(os.environ.get('N',4))).map(f,L,1); print('night ok')
