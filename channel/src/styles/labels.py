"""the words on the buttons, in the slogan's typeface -> labels.json"""
import json, tempfile, uharfbuzz as hb, pathops
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
H=Path(__file__).parent; f=TTFont(H.parent/'fonts/baloo-bhaijaan-2-arabic-800-normal.woff2'); f.flavor=None; p=tempfile.mktemp('.ttf'); f.save(p); gs=f.getGlyphSet(); O=f.getGlyphOrder(); font=hb.Font(hb.Face(hb.Blob.from_file_path(p))); R={}
for k,t in {'like':'لايك','share':'شير','sub':'اشترك','done':'تم الاشتراك','bell':'فعل الجرس'}.items():
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font,b); x=0; P=pathops.Path(); assert all(i.codepoint for i in b.glyph_infos),t
    for i,q in zip(b.glyph_infos,b.glyph_positions): g=pathops.Path(); gs[O[i.codepoint]].draw(TransformPen(g.getPen(glyphSet=gs),(1,0,0,-1,x+q.x_offset,-q.y_offset))); g.simplify(fix_winding=True); P=pathops.op(P,g,pathops.PathOp.UNION); x+=q.x_advance
    s=SVGPathPen(None); P.draw(s); R[k]={'box':list(P.bounds),'ink':[s.getCommands()],'dots':[]}; print(k,[round(v) for v in P.bounds])
json.dump(R,open(H/'labels.json','w'))
