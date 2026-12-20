// Builds build/video.html for the group deck: each slide is its block-free base image
// plus its block cut-outs, animated on a time-driven timeline (window.setTime(t)).
//   - blocks enter in sync with the narration (estimated, or measured: sync.json)
//   - a camera pushes in toward the block being explained, then pulls back
//   - depth: the base drifts less than the blocks (parallax), soft vignette, gold dust
//   - spotlight: the active block glows, the rest of the slide dims a little
//   - shine sweep across each block, blur-whip transitions between slides
// Also writes build/timeline.json and keeps the narration for the script.
const fs = require("fs");
const path = require("path");
const N = require("./narration.js");
const L = JSON.parse(fs.readFileSync(path.join(__dirname, "build/layers.json"), "utf8"));
const OUT = path.join(__dirname, "build");

const FPS = 25, RATE = 2.45, GAP = 0.7;
const q = (x) => Math.round(x * FPS) / FPS;
const segDur = (t) => t.split(/\s+/).length / RATE + GAP;
const SYNC_FILE = path.join(__dirname, "sync.json");
const SYNC = fs.existsSync(SYNC_FILE) ? JSON.parse(fs.readFileSync(SYNC_FILE, "utf8")) : null;

const scenes = [];
const timeline = [];
let t = 0;
L.forEach((lay, si) => {
  const n = N[lay.slide];
  const segs = [n.lead, ...n.blocks];
  let acc = 0.4;
  const est = segs.map((x) => { const st = acc; acc += segDur(x); return q(st); });
  const sy = SYNC && SYNC.scenes[si];
  const start = sy ? sy.start : t;
  const narrated = n.blocks.length;
  // block entrance times (scene-local); un-narrated decorative blocks pop in early
  const BT = lay.blocks.map((_, k) => (k < narrated ? (sy ? sy.blocks[k] : est[k + 1]) : 0.6 + 0.15 * k));
  const dur = sy ? q((SYNC.scenes[si + 1]?.start ?? SYNC.total) - sy.start) : q(acc + 1.2);
  const id = String(lay.slide).padStart(2, "0");
  const blocks = lay.blocks
    .map((b, k) =>
      `<div class="gcard blk" data-a="pop" data-i="${BT[k]}" data-b="${k < narrated ? 1 : 0}" style="left:${b.x}px;top:${b.y}px;width:${b.w}px;height:${b.h}px">` +
      `<img src="blk/${id}_${k}.png"><i class="shine"></i></div>`)
    .join("");
  const dark = [1, 4, 30, 57].includes(lay.slide);
  scenes.push(`<section class="scene${dark ? " dark" : ""}" data-start="${start}" data-dur="${dur}" data-slide="${lay.slide}">` +
    `<div class="world"><img class="base" src="base/${id}.png"><div class="spot"></div><div class="blocks">${blocks}</div></div></section>`);
  timeline.push({ slide: lay.slide, start, end: start + dur, lead: n.lead, blocks: n.blocks.map((x, k) => ({ t: start + BT[k], x })) });
  t = start + dur;
});
const TOTAL = SYNC ? SYNC.total : t;

const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:#0E1A33}
.scene{position:absolute;inset:0;display:none;overflow:hidden;background:#fff}
.scene.dark{background:#1B2A4A}
.world{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}
.base{position:absolute;inset:0;width:1920px;height:1080px}
.blocks{position:absolute;inset:0}
.spot{position:absolute;inset:0;pointer-events:none;opacity:0}
.blk{position:absolute;opacity:0;--hl:0;border-radius:10px;will-change:transform,opacity,filter;
  box-shadow:0 0 0 calc(var(--hl)*4px) rgba(201,162,39,calc(var(--hl)*.95)),0 calc(var(--hl)*26px) calc(var(--hl)*60px) rgba(14,26,51,calc(var(--hl)*.35))}
.blk img{position:absolute;inset:0;width:100%;height:100%;border-radius:10px}
.blk{overflow:hidden}
.shine{position:absolute;top:-30%;bottom:-30%;left:0;width:40%;opacity:0;pointer-events:none;
  background:linear-gradient(100deg,rgba(255,255,255,0),rgba(255,240,200,.75),rgba(255,255,255,0))}
#fx{position:absolute;inset:0;pointer-events:none}
#vig{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 62%,rgba(10,18,36,.12) 100%)}
.dust{position:absolute;width:6px;height:6px;border-radius:50%;background:radial-gradient(circle,rgba(232,196,80,.95),rgba(232,196,80,0) 70%)}
#prog{position:absolute;left:0;bottom:0;height:5px;background:#C9A227;width:0}
</style></head><body>
${scenes.join("\n")}
<div id="fx"><div id="vig"></div>${Array.from({ length: 34 }, (_, i) => `<i class="dust" data-k="${i}"></i>`).join("")}</div>
<div id="prog"></div>
<script>
const TOTAL=${TOTAL};
const clamp=x=>Math.max(0,Math.min(1,x)), eo=x=>1-Math.pow(1-x,3), eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const eb=x=>{const c=1.70158,c3=c+1;return 1+c3*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const S=[...document.querySelectorAll('.scene')].map(el=>{
  const start=+el.dataset.start,dur=+el.dataset.dur;
  const items=[...el.querySelectorAll('.blk')].map(e=>({e,i:+e.dataset.i,b:e.dataset.b==='1',shine:e.querySelector('.shine'),
    x:parseFloat(e.style.left),y:parseFloat(e.style.top),w:parseFloat(e.style.width),h:parseFloat(e.style.height)}));
  // camera keys: rest -> each narrated block -> rest
  const keys=[{t:0,x:960,y:540,z:1.0}];
  const nb=items.filter(b=>b.b);
  nb.forEach((b,k)=>{
    const z=Math.max(1.05,Math.min(nb.length>7?1.1:1.2,0.85*1920/b.w,0.85*1080/b.h));
    const cx=960+(b.x+b.w/2-960)*0.6, cy=540+(b.y+b.h/2-540)*0.45;
    keys.push({t:b.i,x:cx,y:cy,z});
  });
  // pull back to the full slide, finishing before the transition out
  keys.push({t:Math.min(Math.max((nb.length?nb[nb.length-1].i:0)+2,dur-1.6),dur-1.45),x:960,y:540,z:1.0});
  return {el,start,dur,items,nb,keys,world:el.querySelector('.world'),base:el.querySelector('.base'),spot:el.querySelector('.spot')};
});
function camAt(keys,lt){
  // the camera eases into each key over 1.1s starting at that key's time
  let prev={x:960,y:540,z:1}, cur=keys[0];
  for(const k of keys){ if(k.t<=lt){ prev=cur; cur=k; } }
  const e=eio(clamp((lt-cur.t)/1.1));
  const z=prev.z+(cur.z-prev.z)*e;
  // keep the view inside the slide
  const hx=960/z, hy=540/z;
  return {x:Math.min(1920-hx,Math.max(hx,prev.x+(cur.x-prev.x)*e)), y:Math.min(1080-hy,Math.max(hy,prev.y+(cur.y-prev.y)*e)), z};
}
const dust=[...document.querySelectorAll('.dust')].map((d,i)=>({d,sx:(i*373)%1920,sy:(i*619)%1080,sp:12+(i*37)%30,ph:i*1.7,sc:.6+((i*53)%10)/10}));
const prog=document.getElementById('prog');
window.setTime=function(t){
  for(const s of S){
    const lt=t-s.start;
    if(lt<0||lt>=s.dur){s.el.style.display='none';continue;}
    s.el.style.display='block';
    // blur-whip in, quick fade out
    const tin=1-eo(clamp(lt/0.6)), tout=1-clamp((s.dur-lt)/0.3);
    s.el.style.opacity=(1-tout).toFixed(3);
    s.el.style.filter=(tin>0.002)?'blur('+(tin*16).toFixed(2)+'px)':'none';
    const c=camAt(s.keys,lt), drift=1+0.015*lt/s.dur;
    const z=c.z*drift, tx=960-c.x*z+tin*160, ty=540-c.y*z;
    s.world.style.transform='translate('+tx.toFixed(2)+'px,'+ty.toFixed(2)+'px) scale('+z.toFixed(4)+')';
    // parallax: the base sits slightly "behind" the blocks
    const px=(c.x-960)*0.06*(z-1)*4, py=(c.y-540)*0.06*(z-1)*4;
    s.base.style.transform='translate('+px.toFixed(2)+'px,'+py.toFixed(2)+'px) scale('+(1-0.012*(z-1)*4).toFixed(4)+')';
    // which block is being explained
    let act=null;
    for(let k=0;k<s.nb.length;k++){ if(lt>=s.nb[k].i) act=k; }
    const ending=clamp((lt-(s.dur-1.6))/0.6);
    for(const it of s.items){
      const raw=(lt-it.i)/0.85, p=clamp(raw), e=eo(p), b=eb(p), st=it.e.style;
      st.opacity=clamp(raw*1.8).toFixed(3);
      let hl=0;
      if(it.b && act!==null && s.nb[act]===it){ hl=clamp((lt-it.i-0.35)/0.4)*(1-ending); }
      const dim=(act!==null && it.b && s.nb[act]!==it && p>=1)?0.18*(1-ending):0;
      st.setProperty('--hl',hl.toFixed(3));
      st.filter=p<1?'blur('+((1-e)*12).toFixed(2)+'px)':(dim>0?'saturate('+(1-dim*1.5).toFixed(3)+') brightness('+(1-dim*0.35).toFixed(3)+')':'none');
      st.transform='perspective(1600px) translateY('+((1-e)*70).toFixed(1)+'px) rotateX('+((1-e)*-50).toFixed(1)+'deg) scale('+((0.78+0.22*b)*(1+0.025*hl)).toFixed(4)+')';
      const sp=clamp((lt-it.i-0.4)/0.9);
      it.shine.style.opacity=(sp>0&&sp<1?Math.sin(Math.PI*sp):0).toFixed(3);
      it.shine.style.transform='translateX('+(-110+390*sp).toFixed(1)+'%) skewX(-18deg)';
    }
    // spotlight: dim everything outside the active block a little
    if(act!==null){
      const b=s.nb[act], hl=clamp((lt-b.i-0.35)/0.5)*(1-ending);
      s.spot.style.opacity=(hl*0.8).toFixed(3);
      s.spot.style.background='radial-gradient(ellipse '+(b.w*0.9)+'px '+(b.h*0.95)+'px at '+(b.x+b.w/2)+'px '+(b.y+b.h/2)+'px, rgba(14,26,51,0) 72%, rgba(14,26,51,.09) 100%)';
    } else s.spot.style.opacity=0;
  }
  for(const d of dust){
    const y=(d.sy-t*d.sp)%1080, yy=y<0?y+1080:y, x=d.sx+Math.sin(t*0.35+d.ph)*40;
    d.d.style.transform='translate('+x.toFixed(1)+'px,'+yy.toFixed(1)+'px) scale('+d.sc+')';
    d.d.style.opacity=(0.35+0.35*Math.sin(t*0.8+d.ph)).toFixed(3);
  }
  prog.style.width=(100*t/TOTAL).toFixed(3)+'%';
};
window.TOTAL=TOTAL; setTime(0);
</script></body></html>`;
fs.writeFileSync(path.join(OUT, "video.html"), html);
fs.writeFileSync(path.join(OUT, "timeline.json"), JSON.stringify({ total: TOTAL, scenes: timeline }, null, 1));
console.log("slides", L.length, "total", TOTAL.toFixed(1), "s");
