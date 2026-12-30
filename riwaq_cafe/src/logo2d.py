"""The brand book as drawn on the wall of the reference picture: royal blue pages, a line of light on every page edge.   logo2d.py LOGO.png  (from city.py logo) rewrites its book: blue = page, red = lit edge"""
import sys,cv2,numpy as np
def curve(p,n=24): # smooth line through the points
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.arange(n)/n: a,b,c,d=q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
# top edge out from the spine, then the lower edge back; back page first
PG=[([(798,262),(808,195),(832,148),(872,111),(926,87)],[(947,138),(900,162),(850,205),(815,262),(798,310)]),
    ([(798,300),(826,240),(868,196),(920,165),(990,144)],[(1000,187),(930,204),(870,236),(828,280),(798,325)]),
    ([(798,318),(838,262),(882,225),(940,202),(1028,194)],[(1036,242),(960,246),(880,262),(830,296),(798,335)]),
    ([(798,330),(832,286),(882,258),(950,246),(1076,264)],[(1068,331),(1000,315),(930,310),(868,322),(832,346),(796,352)])]
def book(h,w,cx,cy,s,ss=2):
    im=np.zeros((h*ss,w*ss,3),np.uint8)
    for a,b in PG:
        A,B=curve(a),curve(b)
        for m in(1,-1):
            f=lambda P:np.int32(np.c_[cx+m*(P[:,0]-796)*s,cy+(P[:,1]-222)*s]*ss*16); t=max(1,int(8.5*s*ss))
            cv2.fillPoly(im,[f(np.vstack([A,B]))],(0,0,255)[::-1],cv2.LINE_AA,4); cv2.polylines(im,[f(A)],False,(0,0,255),t,cv2.LINE_AA,4)
            cv2.polylines(im,[f(np.vstack([A[-1:],B]))],False,(0,0,255),max(1,int(3.2*s*ss)),cv2.LINE_AA,4)
    return cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    L=cv2.imread(sys.argv[1]); h,w=L.shape[:2]; k=w/6.4; zc=lambda z:h/2-(z-1.9)*k; L[:int(zc(1.98))]=0
    b=book(h,w,w/2,zc(2.86),2.95*k/565); m=b.max(2)>40; L[m]=b[m]; cv2.imwrite(sys.argv[1],L)
