"""glyphs.py : the shapes of the logo's font, overlaps merged, for the 3D letters"""
import json,os,pathops
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
H=os.path.dirname(os.path.abspath(__file__)); f=TTFont(H+'/../../channel/src/fonts/baloo-bhaijaan-2-latin-800-normal.woff2'); gs=f.getGlyphSet(); cm=f.getBestCmap(); o={}
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ!?.'0123456789=&+,-/:":
    p=pathops.Path(); gs[cm[ord(c)]].draw(p.getPen(glyphSet=gs)); p.simplify(fix_winding=True); r=RecordingPen(); p.draw(r); L=[]
    for k,v in r.value:
        if k in('closePath','endPath'): continue
        if v[-1] is None: v=list(v[:-1]); s=((v[0][0]+v[-1][0])/2,(v[0][1]+v[-1][1])/2); L.append(['m',[s]]); v.append(s)
        L.append([k[0],[[round(x,1) for x in q] for q in v]])
    o[c]={'a':gs[cm[ord(c)]].width,'p':L}
json.dump({'cap':max(q[1] for k,v in o['L']['p'] for q in v),'g':o},open(H+'/glyphs.json','w'),separators=(',',':')); print({c:sum(k=='m' for k,_ in v['p']) for c,v in o.items()})
