"""Light for the two drawn openings, 240 frames.
teaser.py light FILMFRAMES CAM.json CLOUD.npz OUT [frames]   a galaxy of light turns into the building, then the real one switches on
teaser.py book  BOOKFRAMES CAM.json - OUT [frames]           dust, rays and sparks for the book that opens (frames of book.py)"""
import sys,os,json,cv2,numpy as np
from multiprocessing import Pool
from fx import *
MODE,FR,CAM,CLOUD,OUT=sys.argv[1:6]; PM={int(k):np.array(v) for k,v in json.load(open(CAM)).items()}; ON=8.125
def rd(p): return cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
soft=lambda o:np.where(o>.75,.75+.25*np.tanh((o-.75)/.45),o)
Y_,X_=np.mgrid[0:H,0:W].astype(np.float32)
def flare(o,x,y,e): s=np.exp(-((Y_-y)/5)**2)*np.exp(-abs(X_-x)/1000)*1.1*e+np.exp(-((Y_-y)/60)**2)*np.exp(-((X_-x)/760)**2)*.4*e; return o+(s[...,None]*(BLUE*.5+.5)+np.exp(-(((X_-x)/700)**2+((Y_-y)/380)**2))[...,None]*GOLD*.3*e).astype(np.float32)
def shake(o,x,lx,ly):
    M=cv2.getRotationMatrix2D((lx,ly),.2*np.exp(-5*x)*np.sin(x*50),1+.05*np.exp(-5*x)); j=9*np.exp(-4.5*x); M[:,2]+=(j*np.sin(x*71),j*np.cos(x*59)); return cv2.warpAffine(o.astype(np.float32),M,(W,H),borderMode=cv2.BORDER_REFLECT)+.45*np.exp(-15*x)
def burst(P,L,x0,seed,n,src,up,dn,g=1.): # sparks thrown from points src at local time x0
    if x0<0: return
    r=R(seed); A=src[r.integers(0,len(src),n)]; d=r.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=d[:,2]*.7+up; d[:,1]-=.35; sp=r.gamma(2.2,1.7,n); life=r.uniform(.6,2.6,n); tw=.55+.45*np.sin(x0*r.uniform(9,26,n)+r.uniform(0,6,n)); c=mixcol(r,n)
    for s in range(5): X=max(0.,x0-s*.012); p=A+d*(sp*(1-np.exp(-1.8*X))/1.8)[:,None]; p[:,2]=np.maximum(p[:,2]-dn*X*X,.02); L.add(P,p,c,(1-s/6)*.55*g*cl(1-X/life)**1.3*tw*(.2+.8*cl(X/.35)))
if MODE=='light':
    z=np.load(CLOUD); p0,c0,k0=z['p'].astype(float),z['c'].astype(float),z['k']; r=R(1); o=r.permutation(len(p0)); p0,c0,k0=p0[o],c0[o],k0[o]; N=len(p0); ins=(p0[:,0]>-.8)&(p0[:,0]<10.8)&(p0[:,1]>-1.3)&(p0[:,1]<7.8)
    HOT=k0>=4; lum=c0.max(1,keepdims=True); c1=c0[:,::-1]/np.maximum(lum,.05); TC=.55*c1*np.clip(lum,.18,.8)+.45*np.where(p0[:,1:2]<.05,GOLD,BLUE*.8+.1)*np.clip(lum,.25,.8); TC[HOT]=WARM*1.6
    FL=p0[:,2]<.16; TC=np.where((p0[:,2]>2.7)[:,None]&(p0[:,1:2]<-.2),GOLD*.9+.12*c1,TC); edge=(k0%4)>=1.5
    BW=np.where(FL,.16,np.where((p0[:,1]>.3)&(p0[:,2]<2.6),.42,1.))*np.where(edge,1.5,.55)*np.where(ins,1,.35)*np.where(HOT,1.8,1)*r.lognormal(-.35,.85,N); TC=np.where(ins[:,None],TC,BLUE*.5); LT=(p0[:,1]<-.2)&(p0[:,2]>3.1)&(p0[:,0]>2.9)&(lum[:,0]>.55); TC[LT]=WARM*1.1; BW[LT]*=2.6; print('letters',LT.sum()) # the name reads in light too
    GR=np.abs(r.gamma(2.6,2.6,N))+.6; ARM=r.integers(0,3,N)*2.094+r.normal(0,.33,N); GZ=r.normal(0,1,N)*.45*np.exp(-GR/9); ai=r.integers(0,3,N); ARM=ai*2.094+r.normal(0,.36,N); GW=r.lognormal(-1.25,1.25,N)*np.where(GR<2.2,.45,1); GC=np.where(((ai<2)^(r.random(N)<.10))[:,None],GOLD*np.array([.7,.92,1.]),BLUE)*(.5+.8*np.exp(-GR/6))[:,None]+np.exp(-GR/1.6)[:,None]*WARM*.35
    TA=2.3+3.9*np.clip(.62*np.clip(p0[:,2]/4.6,0,1)+.38*np.clip(np.hypot(p0[:,0]-5,p0[:,1]-3)/9,0,1),0,1)+r.uniform(-.35,.35,N); TA[~ins]+=.7; SIGN=p0[ins&(p0[:,1]<-.2)&(p0[:,2]>2.7)]; FRONT=p0[ins&(p0[:,1]<.2)]
def fl(i):
    t=i/24; P=PM[i]; L=Pts(); x=t-ON
    if t<8.7:
        vis=1-ease((t-8.0)/.6); m=N if t>1.5 else N
        for s in range(2):
            q=t-s*.02; u=(q-TA)/1.55; e=1-ease(u); k=e**.85; th=ARM+GR*.42-1.15*q-2.2/(GR+.8)*q; gx=5+GR*np.cos(th)*1.25; gy=3+GR*np.sin(th)*1.25; gz=2.2+GZ+.5*np.sin(th*2+q)
            lift=2.6*np.sin(np.pi*np.clip(u,0,1))*np.sin(ARM*3+GR); p=np.c_[p0[:,0]+(gx-p0[:,0])*k,p0[:,1]+(gy-p0[:,1])*k,p0[:,2]+(gz-p0[:,2])*k+lift*.5]
            land=np.where(u>1,np.exp(-(u-1)*1.55*4.5),0); col=GC*k[:,None]+TC*(1-k)[:,None]+WARM*(land*.8)[:,None]; tw=.75+.25*np.sin(q*7+ARM*40)
            L.add(P,p,col,.078*vis*(.55 if s else 1)*tw*(GW*k*.8+BW*(1-k)*.95)*cl(t/.6)); 
    g=Pts()
    if t<8.2: # comets lead the way
        for j in range(3):
            n=1500; r=R(70+j); u=np.sort(r.random(n)); tt=t-u*.8; th=2.09*j-2.1*tt; rad=10.5-7.5*ease(tt/3)+5.5*ease((tt-3.2)/2.5); v=cl(tt/.4)*(1-u)**1.7*cl((ON-tt)/.4); g.add(P,np.c_[5+rad*np.cos(th),3+rad*np.sin(th)*.8,1.2+4.2*ease(tt/7)*(.5+.5*np.sin(th+j))]+r.normal(0,1,(n,3))*(.015+.13*u)[:,None],BLUE if j==1 else GOLD,v*1.1)
    if x>=0: burst(P,g,x,31,6500,SIGN,.15,.35,1.1); burst(P,g,x,32,2500,FRONT,.4,.35,.8)
    if 0<=x<1.5: ring(P,g,5,.02,13*(1-np.exp(-1.9*x)),True,(.3+.6*cl(x/.4))*(1-x/1.5)**1.5,GOLD,.07,7)
    add=L.img(1.0,.95)+g.img(); core=proj(P,np.array([[5,3,2.2]])); lx,ly=float(core[0][0]),float(core[1][0])
    if t<3.4: S=cv2.resize(add.astype(np.float32),(W//4,H//4),interpolation=cv2.INTER_AREA); add=add+rays(np.minimum(S,1.5),lx,ly,t,.16*(1-ease((t-2.2)/1.2)))
    base=np.zeros((H,W,3),np.float32)+np.array([.055,.028,.012],np.float32)*(1-.5*Y_/H)[...,None]
    if t>7.55: st=151.2+x; f=int(st*24+1e-3); im=rd(f'{FR}/{f:05d}.jpg'); w=ease((t-7.6)/.5); base=base*(1-w)+im*w*(.42+.58*(x>=0)); add=add*(1-.55*w)
    o=soft(base+add)
    if x>=0:
        sx,sy,_=proj(P,np.array([[5.6,-.4,3.8]])); b=cv2.GaussianBlur(np.maximum(base-.6,0),(0,0),30); o=soft(o+b*(.3+2.2*np.exp(-2.6*x))); o=shake(flare(o,float(sx[0]),float(sy[0]),np.exp(-2.6*x)),x,float(sx[0]),float(sy[0]))
    return o*(1-ease((t-9.62)/.36))
def fk(i):
    t=i/24; P=PM[i]; im=rd(f'{FR}/{i:05d}.jpg'); g=Pts(); x=t-ON; m=cl((im.max(2)-.80)/.2)
    if t>1.9: # gold dust streams out of the open book
        n=5200; r=R(5); born=r.uniform(1.95,7.4,n); life=r.uniform(1.1,2.6,n); a=r.uniform(0,6.28,n); y=r.uniform(-5.6,5.6,n)
        for s in range(4):
            q=t-s*.014; u=q-born; on=(u>0)&(u<life)
            if on.any(): U=u[on]; h=(2.6*U+.9*U*U)*(.6+.7*r.random(n)[on]*0+.5); rad=.25+.95*U*(1+.4*np.sin(a[on])); th=a[on]+2.4*U; g.add(P,np.c_[5+rad*np.cos(th)*1.3,3.1+y[on]*(1-.25*U)+rad*np.sin(th)*.6,-.1+h],mixcol(R(6),n)[on],(1-s/5)*.42*cl(U*5)*(1-U/life[on])**1.2)
    if 4.6<t<8: # rings run over the pages while the building rises
        for j,s0 in enumerate((4.75,5.4,6.05,6.7)):
            X=t-s0
            if 0<=X<1.2: ring(P,g,5,-.08,1.5+8*(1-np.exp(-2*X)),True,(.15+.4*cl(X/.35))*(1-X/1.2)**1.5,GOLD if j%2==0 else BLUE,.05,j)
    if x>=0:
        r=R(3); n=4000; S1=np.c_[r.uniform(0,10.2,n),np.full(n,-.7),r.uniform(2.8,4.8,n)]; burst(P,g,x,31,6500,S1,.25,.35,1.15); ring(P,g,5,-.08,13*(1-np.exp(-1.9*x)),True,(.3+.6*cl(x/.4))*(1-x/1.5)**1.5,GOLD,.07,7) if x<1.5 else None
    r=R(33); n=420; g.add(P,np.c_[r.uniform(-9,19,n),r.uniform(-8,12,n),(r.uniform(0,9,n)+r.uniform(.1,.4,n)*t)%9],mixcol(r,n),.32*(.3+.7*np.sin(t*r.uniform(1.5,4,n)+r.uniform(0,6,n))**2)*cl(t/.8))
    q=(5,3.1,.3); lx,ly,_=proj(P,np.array([q])); lx,ly=float(lx[0]),float(ly[0]); k=.62*ease((t-1.95)/.6)*(1-ease((t-5.2)/1.6))
    add=g.img()
    if k>.01: hot=np.maximum(im-.62,0)*2.2; add=add+rays(cv2.resize(hot,(W//4,H//4),interpolation=cv2.INTER_AREA),lx,ly,t,k,6)*np.array([.62,.88,1.])
    if t<2.2: a=np.exp(-((X_-(-400+2700*cl((t-.25)/1.5))+.5*(Y_-540))/150)**2)[...,None]; im=im+a*np.maximum(im-.22,0)*1.6 # glint over the gold letters
    o=soft(im+add.astype(np.float32))
    if x>=0: sx,sy,_=proj(P,np.array([[5.6,-.6,3.8]])); b=cv2.GaussianBlur(np.maximum(im-.62,0),(0,0),30); o=soft(o+b*(.25+2.6*np.exp(-2.6*x))); o=shake(flare(o,float(sx[0]),float(sy[0]),np.exp(-2.6*x)),x,float(sx[0]),float(sy[0]))
    return o*ease(t/.45)*(1-ease((t-9.62)/.36))
def save(i): cv2.imwrite(f'{OUT}/{i:05d}.jpg',(cl((fl if MODE=='light' else fk)(i))*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__': os.makedirs(OUT,exist_ok=True); cv2.setNumThreads(1); L=[int(a) for a in sys.argv[6].split(',')] if len(sys.argv)>6 else range(240); Pool(4).map(save,L,1); print('teaser ok')
