"""Closing light show on the rendered logo frames: light gathers into the logo, every slogan word strikes, then the full orchestra hit bursts the logo into sparks, rays and fireworks.
finale.py LOGOFRAMES CAM.json OUT [first last]   (350 frames, second 0 = logo scene starts; all motion is a function of time and is projected with the real camera)"""
import sys,os,json,cv2,numpy as np
from multiprocessing import Pool
FR,CAM,OUT=sys.argv[1:4]; W,H=1920,1080; F0=4008; PM={int(k):np.array(v) for k,v in json.load(open(CAM)).items()}; cl=lambda x,a=0.,b=1.:np.clip(x,a,b); ease=lambda x:(lambda x:x*x*(3-2*x))(cl(x))
SLT=[4.6,5.73,6.83]; HIT=8.0; GOLD=np.array([.22,.62,1.]); WARM=np.array([.55,.85,1.]); BLUE=np.array([1.,.55,.22]); R=lambda s:np.random.default_rng(s)
def rd(i): return cv2.resize(cv2.imread(f'{FR}/{F0+i:05d}.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
def proj(P,p): q=np.c_[p[:,0]+200,p[:,1],p[:,2],np.ones(len(p))]@P.T; w=np.maximum(q[:,3],1e-6); return (q[:,0]/w+1)*W/2,(1-q[:,1]/w)*H/2,np.where(q[:,3]>.3,1,0)*6/w
def plane(P,x,y): # pixel -> point on the logo plane
    A=np.c_[P[:,0],P[:,2],P[:,3]+200*P[:,0]][[0,1,3]]; n=np.c_[x/W*2-1,1-y/H*2,np.ones(len(x))]; s=np.linalg.solve(A,n.T).T; s/=s[:,2:]; return np.c_[s[:,0],np.zeros(len(x)),s[:,1]]
# points on the real logo: book, letters, words
_im=rd(170); _m=_im.max(2)>.42; ys,xs=np.nonzero(_m); _k=R(1).permutation(len(xs)); _p=plane(PM[F0+170],xs[_k].astype(float),ys[_k].astype(float)); _c=_im[ys[_k],xs[_k]]
ok=(abs(_p[:,0])<3)&(_p[:,2]>.2)&(_p[:,2]<4); _p,_c=_p[ok],_c[ok]; BOOK=_p[_p[:,2]>1.95]; TOP=BOOK[:,2].max(); LET=_p[(_p[:,2]>.85)&(_p[:,2]<=1.95)]; WORD=_p[_p[:,2]<.72]
CX=[WORD[(WORD[:,0]>a)&(WORD[:,0]<b)][:,0].mean() for a,b in((-3,-.75),(-.75,.65),(.65,3))]
class Pts:
    def __init__(s): s.b=np.zeros((H*W,3),np.float32)
    def add(s,P,p,col,a,mirror=.0):
        for z,g in((1,1.),(-1,mirror)):
            if g<=0: continue
            x,y,k=proj(P,p*np.array([1,1,z])); w=np.asarray(a)*k*g; ix=np.floor(x-.5).astype(int); iy=np.floor(y-.5).astype(int); fx,fy=x-.5-ix,y-.5-iy
            for dx,dy,v in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
                X,Y=ix+dx,iy+dy; o=(X>=0)&(X<W)&(Y>=0)&(Y<H)&(w>.002)
                if not o.any(): continue
                j=(Y*W+X)[o]
                for c in range(3): s.b[:,c]+=np.bincount(j,(v*w*(col[:,c] if col.ndim==2 else col[c]))[o],H*W).astype(np.float32)
    def img(s,core=1.15,gain=1.):
        b=s.b.reshape(H,W,3); h=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); g=lambda q,k:cv2.resize(cv2.GaussianBlur(h,(0,0),q),(W,H)); return gain*(cv2.GaussianBlur(b,(0,0),core)*9+g(2,0)*22+g(9,0)*42)
def mixcol(r,n): return np.array([GOLD,GOLD,WARM,BLUE])[r.integers(0,4,n)]
def swirl(tg,ta,t,D,seed,n):
    r=R(seed); p=tg[:n]; n=len(p); u=(t-(ta-D))/D; e=1-ease(u)**.8; th=r.uniform(0,6.28,n)+5.5*e; rad=r.uniform(2.5,7,n)*e
    q=p+np.c_[rad*np.cos(th),rad*np.sin(th)*.7,rad*.55*np.sin(th*.7+r.uniform(0,6,n))]; q[:,2]=np.maximum(q[:,2],.02); return q,cl(u*4)*np.where(u<1,1,np.exp(-(u-1)*D*5))
def ring(P,L,cx,z,rad,floor,a,col,width=.05,seed=0):
    r=R(seed); n=5200; th=r.uniform(0,6.28,n); q=rad+r.normal(0,1,n)*width*(1+rad*.5); p=np.c_[cx+q*np.cos(th),q*np.sin(th),np.full(n,z)] if floor else np.c_[cx+q*np.cos(th),np.full(n,.2),z+q*np.sin(th)]; p=p if floor else p[p[:,2]>0]; L.add(P,p,col,a)
SHELL=[(0,-4.6,5.0,0),(0,4.7,5.2,1),(.625,0,6.2,2),(1.25,-3.4,6.0,1),(1.25,3.5,5.8,0),(1.875,5.6,4.6,2),(2.5,-5.6,4.4,0),(3.125,1.6,6.3,1),(3.75,-2.4,6.1,2)]
def f(i):
    t=i/24; P=PM[F0+i]; im=rd(i); m=cl((im.max(2)-.28)/.3); m=cv2.GaussianBlur(m,(0,0),1.6)[...,None]; back,front=Pts(),Pts(); x=t-HIT; lx,ly,_=proj(P,np.array([[0,0,1.9]])); lx,ly=float(lx[0]),float(ly[0])
    for s in range(6): # six sub-steps per frame draw the light trails
        q=t-s*.011; a=(1-s/7)*.5
        if t<4.2:
            n=3600; ta=.75+1.55*(BOOK[:n,2]-1.95)/(TOP-1.95)+R(3).uniform(-.12,.12,len(BOOK[:n])); p,v=swirl(BOOK,ta,q,1.5,11,n); front.add(P,p,mixcol(R(5),len(p)),a*v*.34,.35)
            n=2600; ta=2.4+.75*(LET[:n,0]+2.2)/4.4+R(4).uniform(-.1,.1,len(LET[:n])); p,v=swirl(LET,ta,q,1.2,12,n); front.add(P,p,np.tile(WARM,(len(p),1)),a*v*.27,.35)
        if 7.0<t<HIT+.05: # everything is pulled in before the hit
            r=R(21); n=2600; u=cl((q-7.0-r.uniform(0,.35,n))/.62); th=r.uniform(0,6.28,n)+2.6*u; rad=r.uniform(2.5,7.5,n)*(1-u**2.4)+.12; front.add(P,np.c_[rad*np.cos(th),r.uniform(-1.5,1,n)*(1-u),1.75+rad*.6*np.sin(th)],mixcol(r,n),a*cl(u*3)*(.75-.62*u**3),.3)
        if x>=0: # the logo throws off its own shape in sparks
            r=R(31); A=np.concatenate([BOOK[-4500:],LET[-3500:],WORD[-1500:]]); n=len(A); d=A-np.array([0,0,1.5]); d[:,1]=r.uniform(-1.4,.9,n); d+=r.normal(0,.55,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; sp=r.gamma(2.2,1.9,n); X=max(0.,q-HIT); k=1.7
            p=A+d*(sp*(1-np.exp(-k*X))/k)[:,None]; p[:,2]-=.30*X*X; p[:,2]=np.abs(p[:,2]); life=r.uniform(.7,3.6,n); tw=.55+.45*np.sin(q*r.uniform(9,26,n)+r.uniform(0,6,n)); front.add(P,p,mixcol(r,n),a*cl(1-X/life)**1.3*(.35+.65*tw)*(.14+.95*cl(X/.45)),.4)
            for j,(dt,cx,cz,kc) in enumerate(SHELL): # fireworks behind, on the beat of the last chord
                X=q-HIT-dt; r=R(50+j); c=np.array([cx*1.15,7.5,cz*.92]); col=[GOLD,BLUE,WARM][kc]
                if -.5<X<0: back.add(P,np.array([[c[0],c[1],c[2]*(1-(X/.5)**2)]])+r.normal(0,.03,(30,3)),col,a*.5,.3)
                elif 0<=X<2.6:
                    n=620; d=r.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; sp=r.uniform(3.6,5.2,n)
                    for lag in(0,.05,.10,.16): Y=max(0.,X-lag); p=c+d*(sp*(1-np.exp(-2.1*Y))/2.1)[:,None]; p[:,2]-=.35*Y*Y; back.add(P,p,col*.75+.25*WARM,a*cl(1-X/2.5)**1.5*(1-lag*4)*(.5+.5*np.sin(q*30+np.arange(n)))*(.12+1.7*cl(X/.5)),.35)
    for j in range(3): # three comets circle the logo
        n=1500; r=R(70+j); u=np.sort(r.random(n)); tt=t-u*(.95 if x<0 else .7); th=2.09*j+2.5*tt; rad=3.15+.35*np.sin(tt*1.3+j); v=cl(tt/.4)*(1-u)**1.7*(cl((HIT-.1-tt)/.5) if x<0 else .75*cl((x-.6)/.8)*cl((14-t)/.8)); s_=.012+.10*u
        p=np.c_[rad*np.cos(th),rad*np.sin(th)*.8,1.75+.95*np.sin(th*1.0+2.09*j+.4*tt)]+r.normal(0,1,(n,3))*s_[:,None]; b=p[:,1]>0; col=BLUE if j==1 else GOLD
        if b.any(): back.add(P,p[b],col,v[b]*.85,.4)
        if (~b).any(): front.add(P,p[~b],col,v[~b]*.85,.4)
    for j,s0 in enumerate(SLT): # each word lands: ring on the floor, sparks, a column of light
        X=t-s0
        if 0<=X<1.1:
            ring(P,front,CX[j],.01,5.2*(1-np.exp(-2.6*X)),True,(.22+.45*cl(X/.35))*(1-X/1.1)**1.5,GOLD,seed=j); r=R(90+j); n=900; d=r.normal(0,1,(n,3))*np.array([1.5,.8,1.]); d[:,2]=abs(d[:,2])*2.2+.6
            for s in range(4): Y=max(0.,X-s*.012); p=np.array([CX[j],-.12,.45])+np.c_[R(95+j).uniform(-.55,.55,n),np.zeros((n,2))]+d*(1-np.exp(-2.4*Y))/2.4; p[:,2]=abs(p[:,2]-1.6*Y*Y); front.add(P,p,mixcol(R(97+j),n),(1-X/1.1)**1.4*(1-s/5)*(.12+.5*cl(X/.3)),.4)
    if 0<=x<1.6: ring(P,front,0,.01,11*(1-np.exp(-1.9*x)),True,(.3+.6*cl(x/.4))*(1-x/1.6)**1.5,GOLD,.07,7); ring(P,back,0,1.75,8.5*(1-np.exp(-2.4*x)),False,(.2+.6*cl(x/.4))*(1-x/1.6)**1.6,BLUE,.05,8); ring(P,back,0,1.75,6.2*(1-np.exp(-2.4*x)),False,(.2+.5*cl(x/.4))*(1-x/1.6)**1.6,GOLD,.03,9)
    if x>.8: # gold dust settles
        r=R(33); n=700; p=np.c_[r.uniform(-7,7,n),r.uniform(-3,5,n),(r.uniform(0,6,n)-r.uniform(.15,.5,n)*x)%6]; front.add(P,p,mixcol(r,n),cl((x-.8)/1.5)*(.3+.7*np.sin(t*r.uniform(2,5,n)+r.uniform(0,6,n))**2)*.75,.3)
    # volumetric rays cast by the bright parts of the logo itself
    k=(0 if t<.6 else .10*ease((t-.6)/2))+sum(.30*np.exp(-2.4*(t-s0)) for s0 in SLT if t>=s0)+((.62*np.exp(-2.1*x)+.27) if x>=0 else 0); k*=1-.75*ease((t-7.2)/.7)*(x<0)
    S=cv2.resize(im*m,(W//4,H//4),interpolation=cv2.INTER_AREA); S=S*(.72+.28*np.sin(np.arctan2(np.arange(H//4)[:,None]*4-ly,np.arange(W//4)[None]*4-lx)*17+t*1.6))[...,None].astype(np.float32); rays=np.zeros_like(S); G=S; L=.055
    for z in range(5): M=cv2.getRotationMatrix2D((lx/4,ly/4),0,1+L*2**z); G=(G+.93*cv2.warpAffine(G,M,(W//4,H//4)))*.62; G=cv2.GaussianBlur(G,(0,0),1+.8*z); 
    rays=cv2.GaussianBlur(cv2.resize(G,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),7); rays=np.maximum(rays,0)*k*(1-.72*m)
    bk=back.img()*(1-m); fr=front.img()*(1-.6*m); X_=np.arange(W)[None]; Y_=np.arange(H)[:,None]; add=bk+fr+rays
    for j,s0 in enumerate(SLT):
        X=t-s0
        if 0<=X<1.2: px,py,_=proj(P,np.array([[CX[j],0,.45]])); c=np.exp(-((X_-px[0])/(60+170*X))**2)*np.exp(-np.maximum(0,py[0]-Y_)/420)*(Y_<py[0]+40)*np.exp(-3.4*X)*.55; add=add+c[...,None]*GOLD*(1-.6*m)
    if x>=0: # flash, long lens flare
        e=np.exp(-2.6*x); s=np.exp(-((Y_-ly)/5)**2)*np.exp(-abs(X_-lx)/1000)*1.1*e+np.exp(-((Y_-ly)/60)**2)*np.exp(-((X_-lx)/760)**2)*.45*e; add=add+s[...,None]*(BLUE*.5+.5)*(1-.6*m); add=add+np.exp(-(((X_-lx)/760)**2+((Y_-ly)/420)**2))[...,None]*GOLD*.34*np.exp(-3.5*x)*(1-.6*m)
        for a0 in(1.7,3.9): im=im+(m*np.exp(-((X_-(lx-1100+2200*cl((x-a0)/1.0))+.45*(Y_-ly))/75)**2)[...,None])*.55*(0<x-a0<1.0) # a glint runs across the letters
    im=im*(1-.45*ease((t-7.15)/.7)*(x<0)); o=im+add.astype(np.float32); o=np.where(o>.75,.75+.25*np.tanh((o-.75)/.45),o)
    if x>=0: # the frame feels the blow
        z=1+.055*np.exp(-5*x); j=11*np.exp(-4.5*x); M=cv2.getRotationMatrix2D((lx,ly),.25*np.exp(-5*x)*np.sin(x*50),z); M[:,2]+=(j*np.sin(x*71),j*np.cos(x*59)); o=cv2.warpAffine(o.astype(np.float32),M,(W,H),borderMode=cv2.BORDER_REFLECT); d=int(12*np.exp(-8*x)); o=np.dstack([np.roll(o[...,0],-d,1),o[...,1],np.roll(o[...,2],d,1)]) if d else o
        o=o+.6*np.exp(-15*x)
    cv2.imwrite(f'{OUT}/{i:05d}.jpg',(cl(o)*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); cv2.setNumThreads(1); L=[int(a) for a in sys.argv[4].split(',')] if len(sys.argv)>4 else range(350); Pool(4).map(f,L,1); print('finale ok',[round(c,2) for c in CX])
