"""Opening teaser, 240 frames: the sign strikes on, four quick shots, then the building un-builds itself back to the empty unit.  intro.py FRAMES OUT [a|b|c]
a: rewind (above).  b: quiet close-ups under a travelling light, then one flight through the door.  c: the drawing turns into the building, stage by stage"""
import sys,os,cv2,numpy as np
from multiprocessing import Pool
FR,OUT=sys.argv[1:3]; KIND=(sys.argv+['a'])[3] if len(sys.argv)>3 else 'a'; W,H=1920,1080; os.makedirs(OUT,exist_ok=True); cl=lambda x:max(0.,min(1.,x)); ease=lambda x:(lambda x:x*x*(3-2*x))(cl(x))
def rd(p): return cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
story=lambda s:rd(f'{FR}/{int(s*24):05d}.jpg'); PL=['E3','C4','C1','B5','A3','B3','B2','B1']
def zoom(im,z,cx=W/2,cy=H/2,rot=0): return cv2.warpAffine(im,cv2.getRotationMatrix2D((cx,cy),rot,z),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def rush(im,a,n=9): return sum(zoom(im,1+a*i/n) for i in range(n))/n if a>.004 else im          # radial speed blur
def split(im,d): # colour fringes on the hits
    d=int(d); return im if d<1 else np.dstack([np.roll(im[...,0],-d,1),im[...,1],np.roll(im[...,2],d,1)])
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); VIG=1-.42*np.clip((((X-W/2)/W*1.15)**2+((Y-H/2)/H*1.15)**2)*2,0,1)[...,None]
GOLD=np.array([.30,.70,1.],np.float32); BLUE=np.array([1.,.55,.25],np.float32)
def flare(im,x,y,a,w=900): s=np.exp(-((Y-y)/5)**2)*np.exp(-np.abs(X-x)/w)+.35*np.exp(-((Y-y)/38)**2)*np.exp(-((X-x)/(w*.6))**2); return im+a*(s[...,None]*(BLUE*.5+.5)+np.exp(-(((X-x)**2+(Y-y)**2)/(2*170**2)))[...,None]*GOLD*.8)
def title(u,im): # the name over a blurred view, gold dust
    im=cv2.GaussianBlur(im,(0,0),3+16*ease(u/.4))*np.array([.62,.40,.28],np.float32)*(.75-.2*ease(u)); k=np.exp(-u*3.2); im=flare(im,W/2,470,1.2*k+.10,1200)+.9*np.exp(-u*9)
    rng=np.random.default_rng(4); n=260; px=rng.random(n)*W; py=(rng.random(n)*H-u*rng.uniform(20,90,n))%H; d=np.zeros((H,W),np.float32)
    for a,b,r,s in zip(px,py,rng.uniform(1.2,4,n),rng.random(n)): cv2.circle(d,(int(a),int(b)),int(r+.5),float(.35+.65*abs(np.sin(u*4+s*6))),-1,cv2.LINE_AA)
    d=d+2*cv2.GaussianBlur(d,(0,0),7); im=im+d[...,None]*GOLD*ease(u/.3); im=im*(1-ease((u-1.5)/.36))
    return im
def bars(im,k): # cinema bars, k=1 closed .. 0 open
    h=int(132*k)
    if h>0: im=im.copy(); im[:h]=0; im[H-h:]=0
    return im
def sweep(im,x,w=600,amb=.17): d=(X-x)+.35*(Y-H/2); m=np.exp(-(d/w)**2); return im*(amb+1.05*m)[...,None]+np.exp(-(d/w*1.6)**2)[...,None]*GOLD*.035 # a light travels over the dark object
def fb(i):
    t=i/24
    if t<5: # two quiet close-ups
        j=int(t/2.5); u=t-2.5*j; im=story((123.45,112.35)[j]+u*.35); im=zoom(im,1.42-.05*u if j==0 else 1.22+.05*u,(1000,900)[j],(480,520)[j]); im=sweep(im,W*(-.25+1.45*ease(u/2.35)) if j==0 else W*(1.25-1.45*ease(u/2.35))); return bars(im*ease(u/.35)*(1-ease((u-2.2)/.3)),1)
    if t<6.25: # the front, then a dive at the door
        u=(t-5)/1.25; z=1+2.6*u**3.2; im=story(153.6+2.2*u); im=zoom(im,z,985,770); im=rush(im,.42*u**3,14); return bars(im+1.0*max(0,(u-.8)/.2)**2+.5*np.exp(-u*14),1-ease(u*1.6))
    if t<8.125: # out of the light into the room
        u=(t-6.25)/1.875; e=1-(1-u)**2.6; im=sum(story(157.05+6.4*min(1,e+d*(1-u)**1.6)) for d in(0,.012,.024,.036))/4; im=zoom(im,1.5-.48*e,960,470); return rush(im,.30*np.exp(-u*7),12)+1.0*np.exp(-u*9)
    return title(t-8.125,zoom(story(163.45),1.02+.05*(t-8.125)))
SEQ=['B1','B2','B3','A3','B5','C1','C4','E3','E4']
def fc(i):
    t=i/24
    if t<2.5: # the drawing draws itself and its walls stand up
        u=t/2.5; im=story(2.9+6.1*(.55*u+.45*u*u)); im=zoom(im,1.0+.16*u*u,960,560); b=cv2.GaussianBlur(np.maximum(im-.45,0),(0,0),22); im=im*(1.05+.2*u)+b*(.5+.8*u); im=rush(im,.35*max(0,(u-.86)/.14)**2,12)+.9*max(0,(u-.9)/.1)**2; return im*ease(t/.2)
    if t<7.5: # one stage per beat, the light rises from the floor and leaves the next stage behind
        q=(t-2.5)/.625; j=min(7,int(q+1e-6)); v=q-j; b=rd(f'{FR}/plan_{SEQ[j]}.jpg'); a=rd(f'{FR}/plan_{SEQ[j-1]}.jpg') if j else b; e=cl(v/.55); y=H*(1.08-1.16*ease(e)); m=np.clip((Y-y)/50+.5,0,1)[...,None]; im=a*(1-m)+b*m
        g=(np.exp(-np.abs(Y-y)/12)+.4*np.exp(-np.abs(Y-y)/110))*(1-ease((e-.85)/.15)); im=im+g[...,None]*(GOLD if j%2==0 else BLUE*.8+.2)*(j>0); k=np.exp(-v*6); im=zoom(im,1.03+.02*q+.045*k,1190,430); im=rush(im,.06*k,6); im=im*(1-.5*np.clip((Y-H*.66)/(H*.34),0,1))[...,None]; return im+(.8*np.exp(-(t-2.5)*9) if j==0 else 0)
    if t<8.125: u=(t-7.5)/.625; im=rd(f'{FR}/plan_E4.jpg'); return rush(zoom(im,1.0+.9*u**2.4,1200,430),.25*u**3,10)*(1-.35*u)+.8*max(0,(u-.85)/.15)**2+.35*np.exp(-u*9)
    u=t-8.125; im=story(153); return title(u,zoom(im,1.05+.05*u))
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
    else: u=t-8.125; im=title(u,zoom(rd(f'{FR}/plan_B1.jpg'),1.15+.05*u,1190,430))
    return im
def save(i):
    im={'a':f,'b':fb,'c':fc}[KIND](i)
    cv2.imwrite(f'{OUT}/{i:05d}.jpg',(np.clip(im*VIG,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':
    cv2.setNumThreads(1); Pool(4).map(save,range(240),4); print('intro ok')
