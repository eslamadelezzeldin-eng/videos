"""Additive light: projected points with glow, rings, sparks. Shared by finale.py and teaser.py"""
import cv2,numpy as np
W,H=1920,1080; ORG=0 # x origin of the set the points live in
cl=lambda x,a=0.,b=1.:np.clip(x,a,b); ease=lambda x:(lambda x:x*x*(3-2*x))(cl(x)); R=lambda s:np.random.default_rng(s)
GOLD=np.array([.22,.62,1.]); WARM=np.array([.55,.85,1.]); BLUE=np.array([1.,.55,.22])
def proj(P,p): q=np.c_[p[:,0]+ORG,p[:,1],p[:,2],np.ones(len(p))]@P.T; w=np.maximum(q[:,3],1e-6); return (q[:,0]/w+1)*W/2,(1-q[:,1]/w)*H/2,np.where(q[:,3]>.3,1,0)*6/w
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
def ring(P,L,cx,z,rad,floor,a,col,width=.05,seed=0):
    r=R(seed); n=5200; th=r.uniform(0,6.28,n); q=rad+r.normal(0,1,n)*width*(1+rad*.5); p=np.c_[cx+q*np.cos(th),q*np.sin(th),np.full(n,z)] if floor else np.c_[cx+q*np.cos(th),np.full(n,.2),z+q*np.sin(th)]; p=p if floor else p[p[:,2]>0]; L.add(P,p,col,a)
def rays(S,lx,ly,t,k,blur=7): # S: bright picture at quarter size -> shafts from (lx,ly)
    h,w=S.shape[:2]; S=S*(.72+.28*np.sin(np.arctan2(np.arange(h)[:,None]*4-ly,np.arange(w)[None]*4-lx)*17+t*1.6))[...,None].astype(np.float32); G=S
    for z in range(5): M=cv2.getRotationMatrix2D((lx/4,ly/4),0,1+.055*2**z); G=(G+.93*cv2.warpAffine(G,M,(w,h)))*.62; G=cv2.GaussianBlur(G,(0,0),1+.8*z)
    return np.maximum(cv2.GaussianBlur(cv2.resize(G,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),blur),0)*k
