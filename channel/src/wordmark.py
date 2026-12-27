"""Shape the channel name with HarfBuzz and save its outlines (name.json): letters in ink, dots apart so they can be coloured."""
import json, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from pathlib import Path
import pathops
from fontTools.svgLib.path import parse_path
H=Path(__file__).parent; f=TTFont(H/'fonts/baloo-bhaijaan-2-arabic-800-normal.woff2'); f.flavor=None; f.save('/tmp/claude-0/s/046905551882/scratchpad/ch/a.ttf'); gs=f.getGlyphSet(); order=f.getGlyphOrder()
face=hb.Face(hb.Blob.from_file_path('/tmp/claude-0/s/046905551882/scratchpad/ch/a.ttf')); font=hb.Font(face)
def word(t,x0):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font,b); x=x0; ink=[]; dots=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        r=DecomposingRecordingPen(gs); gs[order[i.codepoint]].draw(r); cs=[]; c=[]
        for op in r.value:
            c.append(op)
            if op[0] in('closePath','endPath'): cs.append(c); c=[]
        def play(c,pen):
            for n,a in c: getattr(pen,n)(*a)
        info=[]
        for c in cs:
            a=AreaPen(); play(c,a); q=BoundsPen(None); play(c,q); info.append((a.value,q.bounds))
        sg=1 if max(info,key=lambda v:abs(v[0]),default=(1,))[0]>0 else -1; big=[]; holes=[]
        for c,(a,q) in zip(cs,info):
            w,h=q[2]-q[0],q[3]-q[1]; cy=(q[1]+q[3])/2; s=SVGPathPen(None); play(c,TransformPen(s,(1,0,0,-1,x+p.x_offset,-p.y_offset)))
            if a*sg<0: holes.append((q,s.getCommands()))
            elif 130<w<165 and 130<h<165 and abs(w-h)<14 and (cy>200 or cy<-90): dots.append([x+p.x_offset+(q[0]+q[2])/2,-cy-p.y_offset,(w+h)/4])
            else: big.append([q,s.getCommands()])
        for q,d in holes:
            o=min((g for g in big if g[0][0]<=q[0] and g[0][1]<=q[1] and g[0][2]>=q[2] and g[0][3]>=q[3]),key=lambda g:(g[0][2]-g[0][0])*(g[0][3]-g[0][1])); o[1]+=d
        ink+=[g[1] for g in big]; x+=p.x_advance
    return ink,dots,x
def union(ds): # joined letters become one clean outline
    p=pathops.Path()
    for d in ds: q=pathops.Path(); parse_path(d,q.getPen()); q.simplify(fix_winding=True); p=pathops.op(p,q,pathops.PathOp.UNION)
    out=[]; cs=[c for c in p.contours]; sg=max(cs,key=lambda k:abs(k.area)).clockwise; big=[c for c in cs if c.clockwise==sg]
    def cmd(c): s=SVGPathPen(None); c.draw(s); return s.getCommands()
    R=[[c.bounds,cmd(c)] for c in big]
    for h in cs:
        if any(h is b for b in big): continue
        q=h.bounds; o=min((g for g in R if g[0][0]<=q[0] and g[0][1]<=q[1] and g[0][2]>=q[2] and g[0][3]>=q[3]),key=lambda g:(g[0][2]-g[0][0])*(g[0][3]-g[0][1])); o[1]+=cmd(h)
    return [g[1] for g in R]
a=word('معلومات',0); b=word('شوية',a[2]+230); out={'w':b[2],'ink':union(a[0])+union(b[0]),'dots':a[1]+b[1]}
json.dump(out,open(H/'name.json','w'))
# the same words one by one, and the slogan in its two colours (its dots stay part of the letters)
def part(t,dots=True):
    k,d,w=word(t,0)
    if not dots: k=union(k)+[f'M{x-r} {y}A{r} {r} 0 1 0 {x+r} {y}A{r} {r} 0 1 0 {x-r} {y}Z' for x,y,r in d]; return {'w':w,'ink':k,'dots':[]}
    return {'w':w,'ink':union(k),'dots':d}
slog=part('معلومة تقيلة',False)
# the two full stops are not in the Arabic font file: draw them at the end (left) of the first half
slog={'w':slog['w']+330,'shift':330,'dots':[],'ink':slog['ink'],'stops':[70,230]}
json.dump({'a':part('شوية'),'b':part('معلومات'),'s1':slog,'s2':part('على الخفيف',False),'c':part('ش')},open(H/'words.json','w')); print({k:(round(v['w']),len(v['ink']),len(v['dots'])) for k,v in json.load(open(H/'words.json')).items()})
