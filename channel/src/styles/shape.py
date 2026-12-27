"""shape.py <folder with the @fontsource packages>: the name in many free (OFL) typefaces -> shapes.json (clean outlines, dots apart)."""
import json, sys, tempfile, uharfbuzz as hb, pathops
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F=Path(sys.argv[1]); H=Path(__file__).parents[1]; T=tempfile.mkdtemp()
def word(n,w,t):
    f=TTFont(H/f'fonts/{n}-arabic-{w}-normal.woff2' if n.startswith('baloo') else F/n/f'package/files/{n}-arabic-{w}-normal.woff2'); f.flavor=None; p=f'{T}/{n}{w}.ttf'; f.save(p); gs=f.getGlyphSet(); O=f.getGlyphOrder(); u=1000/f['head'].unitsPerEm
    font=hb.Font(hb.Face(hb.Blob.from_file_path(p))); b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font,b); x=y=0; P=pathops.Path()
    for i,q in zip(b.glyph_infos,b.glyph_positions):
        g=pathops.Path(); gs[O[i.codepoint]].draw(TransformPen(g.getPen(glyphSet=gs),(u,0,0,-u,(x+q.x_offset)*u,-(y+q.y_offset)*u))); g.simplify(fix_winding=True); P=pathops.op(P,g,pathops.PathOp.UNION); x+=q.x_advance; y+=q.y_advance
    cs=list(P.contours); sg=max(cs,key=lambda c:abs(c.area)).clockwise
    def cmd(c): s=SVGPathPen(None); c.draw(s); return s.getCommands()
    A=[[c.bounds,cmd(c),abs(c.area)] for c in cs if c.clockwise==sg and abs(c.area)>60]
    for c in cs:
        if c.clockwise!=sg:
            q=c.bounds; k=[g for g in A if g[0][0]<=q[0] and g[0][1]<=q[1] and g[0][2]>=q[2] and g[0][3]>=q[3]]
            if k: min(k,key=lambda g:g[2])[1]+=cmd(c)
    m=max(a[0][3]-a[0][1] for a in A); dot=lambda a:a[0][3]-a[0][1]<.42*m and a[0][2]-a[0][0]<.62*m and a[2]<.2*max(z[2] for z in A)
    B=[min(a[0][0] for a in A),min(a[0][1] for a in A),max(a[0][2] for a in A),max(a[0][3] for a in A)]
    return {'box':B,'ink':[a[1] for a in A if not dot(a)],'dots':[[a[1],[round(v,1) for v in a[0]]] for a in A if dot(a)]}
R={}
for k,n,w in [('rakkas','rakkas',400),('qahiri','qahiri',400),('handjet','handjet',800),('heavy','alexandria',900),('thin','alexandria',300),('changa','changa',800),('messiri','el-messiri',700),('ruqaa','aref-ruqaa',700),('lalezar','lalezar',400),('kufam','kufam',800)]:
    R[k]={'a':word(n,w,'شوية'),'b':word(n,w,'معلومات'),'c':word(n,w,'ش')}; print(k,[(len(v['ink']),len(v['dots']),[round(z) for z in v['box']]) for v in R[k].values()])
B={k:word('baloo-bhaijaan-2',800,t) for k,t in dict(like='لايك',share='شير',sub='اشترك',bell='فعّل الجرس').items()}; print({k:[round(z) for z in v['box']] for k,v in B.items()}); json.dump(B,open(Path(__file__).parent/'buttons.json','w'))
json.dump(R,open(Path(__file__).parent/'shapes.json','w'))
