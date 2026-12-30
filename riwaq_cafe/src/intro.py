"""Opening teaser, 240 frames: the sign strikes on, four quick shots, then the building un-builds itself back to the empty unit.  intro.py FRAMES OUT"""
import sys,os,cv2,numpy as np
from multiprocessing import Pool
FR,OUT=sys.argv[1:3]; W,H=1920,1080; os.makedirs(OUT,exist_ok=True); cl=lambda x:max(0.,min(1.,x)); ease=lambda x:(lambda x:x*x*(3-2*x))(cl(x))
def rd(p): return cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
story=lambda s:rd(f'{FR}/{int(s*24):05d}.jpg'); PL=['E3','C4','C1','B5','A3','B3','B2','B1']
def zoom(im,z,cx=W/2,cy=H/2,rot=0): return cv2.warpAffine(im,cv2.getRotationMatrix2D((cx,cy),rot,z),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def rush(im,a,n=9): return sum(zoom(im,1+a*i/n) for i in range(n))/n if a>.004 else im          # radial speed blur
def split(im,d): # colour fringes on the hits
    d=int(d); return im if d<1 else np.dstack([np.roll(im[...,0],-d,1),im[...,1],np.roll(im[...,2],d,1)])
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); VIG=1-.42*np.clip((((X-W/2)/W*1.15)**2+((Y-H/2)/H*1.15)**2)*2,0,1)[...,None]
GOLD=np.array([.30,.70,1.],np.float32); BLUE=np.array([1.,.55,.25],np.float32)
def flare(im,x,y,a,w=900): s=np.exp(-((Y-y)/5)**2)*np.exp(-np.abs(X-x)/w)+.35*np.exp(-((Y-y)/38)**2)*np.exp(-((X-x)/(w*.6))**2); return im+a*(s[...,None]*(BLUE*.5+.5)+np.exp(-(((X-x)**2+(Y-y)**2)/(2*170**2)))[...,None]*GOLD*.8)
def f(i):
    t=i/24
    if t<2.5: # evening street, then the sign
        im=story(149.95+t); u=t-1.25; im=zoom(im,1.0+.035*t,900,380); 
        if u<0: im=im*(.03+.42*ease(t/1.2))*np.array([1.15,1.,.85],np.float32)
        else:
            k=np.exp(-u*2.6); im=rush(im,.10*np.exp(-u*7)); im=split(im,14*np.exp(-u*9)); b=cv2.GaussianBlur(np.maximum(im-.62,0),(0,0),28); im=im*(1+.5*k)+b*(.30+2.4*k); im=flare(im,980,300,1.1*k,1100)+.75*np.exp(-u*11)
    elif t<5: # four shots, one per beat
        j=int((t-2.5)/.625+1e-6); u=t-2.5-.625*j; s=(123.6,112.5,114.6,160.2)[j]; im=story(s+u); im=zoom(im,1.16-.10*ease(u/.55)+.02*u,W/2,H/2,(1.2,-1.2,.8,-.6)[j]*(1-ease(u/.5))); im=rush(im,.20*np.exp(-u*13)); im=split(im,16*np.exp(-u*12)); im=im*.62+.5*np.exp(-u*14)
        if u>.54: im=rush(im,.14*(u-.54)/.085)
    elif t<8.125: # rewind: a line of light passes over the same view and takes one stage away each time
        q=(t-5)/3.125*7.999; j=int(q); v=q-j; a=rd(f'{FR}/plan_{PL[j]}.jpg'); b=rd(f'{FR}/plan_{PL[min(j+1,7)]}.jpg'); x=W*(1.12-1.24*ease(v)) if j%2==0 else W*(-.12+1.24*ease(v))
        m=np.clip(((X-x)/60 if j%2==0 else (x-X)/60)+.5,0,1)[...,None]; im=a*(1-m)+b*m if j<7 else a
        if j<7: g=np.exp(-np.abs(X-x)/16)+.45*np.exp(-np.abs(X-x)/120); im=im+g[...,None]*GOLD*1.0
        im=zoom(im,1.02+.016*q,1190,430); z=np.zeros_like(im); lines=((Y+i*37)%6<2)[...,None]; im=split(im,5)*(1-.07*lines); im=im*(1-.45*np.clip((Y-H*.62)/(H*.38),0,1))[...,None]+.6*np.exp(-(t-5)*9)
    else: # title over the empty unit
        u=t-8.125; im=rd(f'{FR}/plan_B1.jpg'); im=cv2.GaussianBlur(zoom(im,1.15+.05*u,1190,430),(0,0),3+16*ease(u/.4)); im=im*np.array([.62,.40,.28],np.float32)*(.75-.2*ease(u)); k=np.exp(-u*3.2); im=flare(im,W/2,470,1.2*k+.10,1200)+.9*np.exp(-u*9)
        rng=np.random.default_rng(4); n=260; px=rng.random(n)*W; py=(rng.random(n)*H-u*rng.uniform(20,90,n))%H; d=np.zeros((H,W),np.float32)
        for a,b,r,s in zip(px,py,rng.uniform(1.2,4,n),rng.random(n)): cv2.circle(d,(int(a),int(b)),int(r+.5),float(.35+.65*abs(np.sin(u*4+s*6))),-1,cv2.LINE_AA)
        d=d+2*cv2.GaussianBlur(d,(0,0),7); im=im+d[...,None]*GOLD*ease(u/.3); im=im*(1-ease((u-1.5)/.36))
    cv2.imwrite(f'{OUT}/{i:05d}.jpg',(np.clip(im*VIG,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':
    cv2.setNumThreads(1); Pool(4).map(f,range(240),4); print('intro ok')
