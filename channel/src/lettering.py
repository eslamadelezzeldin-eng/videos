"""The channel's own lettering, drawn from scratch as even strokes on one grid (no font). Writes logo.json: clean outlines + dots + the lens."""
import json, sys, pathops
from pathlib import Path
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
S=66; R=80; K=62; T=-128; H=-345; DR=41
def ring(cx,cy,r=R): return f'M{cx-r} {cy}A{r} {r} 0 1 1 {cx+r} {cy}A{r} {r} 0 1 1 {cx-r} {cy}Z'
# '|' in front of a path: flat ends instead of round ones
class W:
    def __init__(s,x=0): s.x=x; s.p=[]; s.d=[]; s.l=[]
    def sheen(s,k=0):
        x=s.x-S/2; s.p.append(f'M{x} {T}V{-K}A{K} {K} 0 0 1 {x-2*K} {-K}V{T+14}M{x-2*K} {-K}A{K} {K} 0 0 1 {x-4*K} {-K}V{T}M{x-4*K} {-K}A{K} {K} 0 0 1 {x-5*K} 0H{x-5*K-k}'); s.d+=[(x-2*K-48,-232),(x-2*K+48,-232),(x-2*K,-316)]; s.x=x-5*K-k
    def waw(s,lens=False):
        q=R+10 if lens else R; cx=s.x-q-8; s.p.append(f'M{s.x+4} 0H{cx+q+12}'); g=[ring(cx,-q,q),f'|M{cx+q} {-q}V-10C{cx+q} 84 {cx+6} 128 {cx-104} 128',f'M{cx-104} 128h.1']
        if lens: s.l=[cx,-q,q]; s.g=g
        else: s.p+=g+[f'M{s.x} 0H{cx}']
        s.x=cx-q-S/2
    def yeh(s,k,dx=20): x=s.x-S/2; s.p.append(f'M{x} {T}V{-K}A{K} {K} 0 0 1 {x-K} 0H{x-K-k}'); s.d+=[(x-K-dx-46,108),(x-K-dx+46,108)]; s.x=x-K-k
    def teh_m(s): x=s.x-6; s.p.append(f'M{x+8} 0H{x-R}M{x} {-R}V-196'); s.p.append(ring(x-R,-R)); s.p.append(f'M{x} {-R}V0'); s.d+=[(x-R-30-48,-292),(x-R-30+48,-292)]; s.x=x-2*R-S/2
    def meem(s,k=0): cx=s.x-S/2-R; s.p.append(ring(cx,-R)); s.p.append(f'M{cx} 0H{cx-R-k}'); s.x=cx-R-k
    def ain(s,k=0): c=s.x-122; s.p.append(f'M{s.x} 0H{c+46}L{c-98} -174H{c+98}L{c-46} 0H{c-122-k}'); s.x=c-122-k
    def lam(s,k=0): x=s.x-26; s.p.append(f'M{s.x} 0H{x-60-k}M{x} 0V{H}'); s.x=x-60-k
    def alef(s): x=s.x-K; s.p.append(f'M{s.x} 0H{x+K}A{K} {K} 0 0 1 {x} {-K}V{H}'); s.x=x-S/2
    def teh(s,w): x=s.x-S/2; q=74; s.p.append(f'M{x} {T-6}V{-q}A{q} {q} 0 0 1 {x-q} 0H{x-w+q}A{q} {q} 0 0 1 {x-w} {-q}V{T-6}'); s.d+=[(x-w/2-48,-176),(x-w/2+48,-176)]; s.x=x-w-S/2
def outline(ds):
    P=pathops.Path()
    for d in ds:
        q=pathops.Path(); parse_path(d.strip('|'),q.getPen()); q.stroke(S,pathops.LineCap.BUTT_CAP if d[0]=='|' else pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); q.convertConicsToQuads(0.005); q.simplify(fix_winding=True); P=pathops.op(P,q,pathops.PathOp.UNION)
    cs=list(P.contours); sg=max(cs,key=lambda c:abs(c.area)).clockwise
    def cmd(c): s=SVGPathPen(None); c.draw(s); return s.getCommands()
    A=[[c.bounds,cmd(c)] for c in cs if c.clockwise==sg]
    for c in cs:
        if c.clockwise!=sg: q=c.bounds; min((g for g in A if g[0][0]<=q[0] and g[0][1]<=q[1] and g[0][2]>=q[2] and g[0][3]>=q[3]),key=lambda g:(g[0][2]-g[0][0])*(g[0][3]-g[0][1]))[1]+=cmd(c)
    return [a[1] for a in A]
def shewaya(x=0,k1=20,k2=40,dx=20): w=W(x); w.sheen(k1); w.waw(True); w.x-=34; w.yeh(k2,dx); w.teh_m(); return w
def maalomat(x=0,tw=330): w=W(x); w.meem(24); w.ain(6); w.lam(24); w.waw(); w.x-=34; w.meem(); w.alef(); w.ax=w.x+S/2; w.x-=40; w.teh(tw); return w
def pack(L): # L: words with a y shift
    return {'ink':sum(([[d,dy] for d in outline(w.p)] for w,dy in L),[]),'dots':[[x,y+dy,DR] for w,dy in L for x,y in w.d],'lens':next([w.l[0],w.l[1]+dy,w.l[2]] for w,dy in L if w.l),'lensInk':next([[d,dy] for d in outline(w.g)] for w,dy in L if w.l),'x':[min(w.x for w,_ in L),0]}
b=maalomat(); a=shewaya(); extra=a.x-b.x # stretch the upper word until both are exactly as wide
u=[20+extra*.45,40+extra*.55]; a=shewaya(0,*u); y0=next(x for x,y in a.d if y==108)+46+20 # ya's dots move clear of the alef below
a=shewaya(0,*u,y0-(b.ax-S/2-DR-46-46)); stack=pack([(a,-478),(b,0)])
a1=shewaya(); line=pack([(a1,0),(maalomat(a1.x-95),0)])
w=W(); w.sheen(); X=-S/2-4*K; w.p=[f'M{-S/2} {T}V{-K}A{K} {K} 0 0 1 {-S/2-2*K} {-K}V{T+14}M{-S/2-2*K} {-K}A{K} {K} 0 0 1 {X} {-K}V{T}M{X} {-K}V20A132 132 0 0 1 {X-264} 20V-44']; w.x=X-264-S/2
sh={'ink':[[d,0] for d in outline(w.p)],'dots':[[x,y,DR] for x,y in w.d],'lensInk':[],'x':[w.x,0]}
json.dump({'stack':stack,'line':line,'sh':sh},open(Path(__file__).parent/'logo.json','w')); print(round(a.x),round(b.x),line['x'])
