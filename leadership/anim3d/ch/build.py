"""Collect the icons the film uses from react-icons, then write video.html."""
import re, json, subprocess
from pathlib import Path
H=Path(__file__).resolve().parents[1]/'film'; names=sorted(set(re.findall(r'"(Fa[A-Z]\w+)"',''.join((H.parent/'src'/f).read_text() for f in('ch_shots.js','hh_shots.js','ch_world.js','ts_world.js','ts_epic.js','si_world.js','ct_world.js','wl_world.js','hh_world.js','world.js','scenes.js','ch_film.js')))))
js='const f=require("react-icons/fa"),s=require("react-dom/server"),r=require("react");const n=%s;const bad=n.filter(x=>!f[x]);if(bad.length){console.error("MISSING",bad.join(" "));process.exit(1)}console.log(JSON.stringify(Object.fromEntries(n.map(x=>[x,s.renderToStaticMarkup(r.createElement(f[x]))]))))'%json.dumps(names)
ic=subprocess.run(['node','-e',js],cwd=H.parents[1],capture_output=True,text=True)
if ic.returncode: raise SystemExit(ic.stderr[-600:])
slim=[]
t=(H.parent/'story/video.html').read_text().replace('.l,.a{','.t u i{color:#ffd35c}.m{text-align:center}.m.t{transform-origin:50% 50%}.l,.a{')
t=t.replace('<script src="bundle.js"></script>',f'<script>window.PR=+(new URLSearchParams(location.search).get("pr")||1);window.ICONS={ic.stdout.strip()};window.TL={json.dumps(slim)};</script><script src="bundle.js"></script>')
(H.parent/'ch/video.html').write_text(t); print(len(names),'icons')
