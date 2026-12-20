// Generates build/video.html (a deterministic, time-driven motion-graphics page),
// build/timeline.json and the timed Egyptian voice-over script (Script_AR.md).
const fs = require("fs");
const path = require("path");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const fa = require("react-icons/fa");
const content = require("./content.js");
// Each slide is narrated block by block: `lead` while the title/body appear, then each
// block's `say` exactly while that block appears. The deck's speaker notes hold the same text.
const OUT = path.join(__dirname, "build");
fs.mkdirSync(OUT, { recursive: true });

const FPS = 25;
const RATE = 2.45; // spoken words per second (measured from the earlier recording)
const GAP = 0.7; // pause after each spoken segment
const q = (x) => Math.round(x * FPS) / FPS;
const segDur = (text) => q(text.split(/\s+/).length / RATE + GAP);
const T = { card: 4 };
const blocksOf = (sd) => sd.items || sd.points || [sd.left, sd.right];
// Optional: timings measured from the recorded voice-over (sync.json):
//   { scenes: [{ start, blocks: [t, ...] }, ...], total }  (block times are scene-local)
const SYNC_FILE = path.join(__dirname, "sync.json");
const SYNC = fs.existsSync(SYNC_FILE) ? JSON.parse(fs.readFileSync(SYNC_FILE, "utf8")) : null;
let slideIdx = 0;

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const svg = (name) => ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { size: "1em" }));
const pad = (n) => String(n).padStart(2, "0");
const fmt = (s) => `${pad(Math.floor(s / 60))}:${pad(Math.floor(s % 60))}`;

// element helper: a = animation, i = entrance time (s, scene-local)
// Blocks (rows, cards, steps, points, compare sides) get a light sweep and a spotlight.
const BLOCK = ["row", "gcard", "step", "pt", "cside"];
const el = (tag, cls, a, i, inner, extra = "") => {
  const b = BLOCK.includes(cls.split(" ")[0]);
  return `<${tag} class="${cls}${b ? " blk" : ""}" data-a="${a}" data-i="${i}"${b ? ' data-b="1"' : ""} ${extra}>${inner}${b && cls.split(" ")[0] !== "row" ? '<i class="shine"></i>' : ""}</${tag}>`;
};

const words3d = (text, t0) =>
  esc(text).split(" ").map((w, k) => `<span class="w" data-a="word" data-i="${(t0 + k * 0.07).toFixed(2)}">${w}</span>`).join(" ");
const scenes = [];
const script = [];
let t = 0;
function addScene(kind, dur, html, meta) {
  if (SYNC) dur = +((SYNC.scenes[scenes.length + 1]?.start ?? SYNC.total) - SYNC.scenes[scenes.length].start).toFixed(2);
  scenes.push(`<section class="scene ${kind.split(" ").map((k) => "k-" + k).join(" ")}" data-start="${t}" data-dur="${dur}" data-part="${meta.part ?? -1}" data-slide="${meta.deckNo ?? ""}"><div class="cam">${html}</div></section>`);
  script.push({ start: t, end: t + dur, ...meta });
  t += dur;
}

// ── intro
addScene(
  "intro",
  Math.max(14, segDur(content.intro.say) + 1),
  `<div class="center">
     ${el("div", "crown", "pop", 0.4, svg("FaCrown"))}
     ${el("div", "kicker", "up", 1.0, "JOHN C. MAXWELL")}
     ${el("h1", "mega", "up", 1.5, "Developing the Leader<br>Within You")}
     ${el("div", "amp", "up", 2.6, "&amp; Developing the Leaders Around You")}
     ${el("div", "chips", "up", 3.6, `<span>9 Parts</span><span>20 Chapters</span><span>54 Slides</span>`)}
   </div>`,
  { label: "Intro", say: content.intro.say, part: -1 }
);

content.parts.forEach((part, pi) => {
  const pn = pad(pi + 1);
  addScene(
    "card",
    Math.max(T.card, segDur(part.say) + 0.5),
    `<div class="cardwrap">
       ${el("div", "bignum", "pop", 0.1, pn)}
       <div class="cardtext">
         ${el("div", "kicker", "up", 0.35, `PART ${pi + 1} OF 9`)}
         <h2 class="cardtitle">${words3d(part.title, 0.45)}</h2>
         ${el("div", "chapters", "up", 0.85, esc(part.chapters))}
       </div>
     </div>`,
    { label: `Part ${pi + 1} · ${part.title}`, say: part.say, part: pi }
  );

  part.slides.forEach((sd, si) => {
    const deckNo = slideIdx + 2;
    slideIdx++;
    // block timing: lead first, then one segment per block (or measured from the voice)
    const blocks = blocksOf(sd);
    const segs = [sd.lead, ...blocks.map((b) => b.say)];
    let acc = 0.3;
    const est = segs.map((x) => { const st = acc; acc += segDur(x); return q(st); });
    const sy = SYNC && SYNC.scenes[scenes.length];
    const BT = blocks.map((_, i) => (sy ? sy.blocks[i] : est[i + 1]));
    const dur = q(acc + 0.4);
    const say = segs.join(" ");
    const sayParts = segs.map((x, i) => ({ t: i === 0 ? 0 : BT[i - 1], h: i === 0 ? sd.title : blocks[i - 1].h, x }));
    const op = si === 0 ? " opener" : "";
    const pointsHtml = (pts) =>
      pts ? `<div class="points">${pts.map((pt, i) => el("div", "pt", "up", BT[i], `<div class="h">${esc(pt.h)}</div><div class="d">${esc(pt.d)}</div>`)).join("")}</div>` : "";
    const head = `${el("div", "kicker", "up", 0.15, esc(sd.kicker.toUpperCase()))}${`<h2 class="title">${words3d(sd.title, 0.3)}</h2>`}`;
    let body = "";
    const L = sd.layout;
    if (L === "statement") {
      body = `<div class="stmt">
          ${el("div", "bigicon", "pop", 0.2, svg(sd.icon))}
          <div>
            ${el("div", "kicker", "up", 0.5, esc(sd.kicker.toUpperCase()))}
            <h2 class="stitle">${words3d(sd.title, 0.6)}</h2>
            ${el("p", "sbody", "up", 1.6, esc(sd.body))}
          </div></div>${pointsHtml(sd.points)}`;
      addScene(L + op, dur, body, { label: `Slide ${deckNo} · ${sd.title}`, say, sayParts, part: pi, slide: si, deckNo });
      return;
    }
    if (L === "list") {
      body = `${head}<div class="listwrap"><div class="list">${sd.items
        .map((it, i) =>
          el("div", "row", "left", BT[i],
            `<div class="num">${i + 1}</div><div><div class="h">${esc(it.h)}</div>${it.d ? `<div class="d">${esc(it.d)}</div>` : ""}</div>`)
        )
        .join("")}</div>${el("div", "sideicon", "pop", 0.6, svg(sd.icon))}</div>`;
    } else if (L === "steps") {
      const n = sd.items.length;
      body = `${head}<div class="steps n${n}">${sd.items
        .map((it, i) =>
          el("div", `step${i === n - 1 ? " hi" : ""}`, "grow", BT[i],
            `<div class="sn">${pad(i + 1)}</div><div class="h">${esc(it.h)}</div><div class="d">${esc(it.d)}</div>`,
            `style="height:${36 + (52 * i) / (n - 1)}%"`)
        )
        .join("")}</div>`;
    } else if (L === "grid") {
      const n = sd.items.length;
      body = `${head}<div class="grid g${n}">${sd.items
        .map((it, i) =>
          el("div", "gcard", "pop", BT[i],
            `<div class="sn">${pad(i + 1)}</div><div class="h">${esc(it.h)}</div>${it.d ? `<div class="d">${esc(it.d)}</div>` : ""}`)
        )
        .join("")}</div>`;
    } else if (L === "compare") {
      const side = (it, hi) =>
        `<div class="h">${esc(it.h)}</div>${it.d.split(" · ").map((x) => `<div class="d">${esc(x)}</div>`).join("")}`;
      body = `${head}<div class="compare">
          ${el("div", "cside", "left", BT[0], side(sd.left))}
          ${el("div", "vs", "spin", Math.max(BT[0] + 0.5, BT[1] - 0.6), "VS")}
          ${el("div", "cside hi", "right", BT[1], side(sd.right))}
        </div>`;
    } else if (L === "stat") {
      const toks = sd.stat.split(" ");
      const statHtml = toks.map((w, i) => el("span", "tok", "pop", 1.0 + i * 0.5, esc(w))).join(" ");
      body = `${head}<div class="statwrap"><div>
          <div class="stat">${statHtml}</div>
          ${el("p", "sbody dark", "up", 1.0 + toks.length * 0.5 + 0.6, esc(sd.body))}
        </div>${el("div", "sideicon small", "pop", 0.6, svg(sd.icon))}</div>${pointsHtml(sd.points)}`;
    }
    addScene(`content ${L}${op}`, dur, body, { label: `Slide ${deckNo} · ${sd.title}`, say, sayParts, part: pi, slide: si, deckNo });
  });
});

addScene(
  "outro",
  Math.max(12, segDur(content.outro.say) + 1),
  `<div class="center">
     ${el("div", "crown", "pop", 0.3, svg("FaFlagCheckered"))}
     ${el("h1", "mega", "up", 0.8, "Develop the leader within you.")}
     ${el("h1", "mega accent", "up", 2.4, "Then develop the leaders around you.")}
     ${el("div", "chips", "up", 4.5, `<span>Influence</span><span>Integrity</span><span>Vision</span><span>Multiplication</span>`)}
   </div>`,
  { label: "Outro", say: content.outro.say, part: 9 }
);

const TOTAL = t;
const partNames = content.parts.map((p) => p.title);

const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
:root{--bg:#FFFFFF;--ink:#15171F;--muted:#5B6275;--surface:#F2F3F7;--amber:#F5A623;--amberDeep:#B4690E;}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;height:1080px;overflow:hidden;background:var(--bg);font-family:Inter,Carlito,sans-serif;color:var(--ink)}
.serif,h1,h2,.sn,.num,.bignum,.tok,.vs{font-family:Caladea,Cambria,serif}
#bg{position:absolute;inset:0;overflow:hidden}
.ring{position:absolute;border-radius:50%;border:2px solid var(--amber)}
.glow{position:absolute;width:1100px;height:1100px;border-radius:50%;background:radial-gradient(circle,rgba(245,166,35,.13),rgba(245,166,35,0) 65%)}
.scene{position:absolute;inset:0;display:none}
.cam{position:absolute;inset:0;padding:110px 120px 130px;transform-origin:60% 50%}
[data-a]{opacity:0;will-change:transform,opacity}
.w{display:inline-block}
.kicker{font-size:24px;font-weight:700;letter-spacing:.22em;color:var(--amberDeep)}
.title{font-size:72px;font-weight:700;margin-top:14px;line-height:1.08}
/* intro/outro */
.center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:22px}
.crown{font-size:96px;color:var(--amber)}
.mega{font-size:96px;line-height:1.05;font-weight:700}
.mega.accent{color:var(--amberDeep)}
.amp{font-size:40px;color:var(--muted)}
.chips{display:flex;gap:18px;margin-top:20px}
.chips span{font-size:26px;font-weight:600;padding:14px 28px;border-radius:999px;background:var(--surface)}
/* part card */
.k-card .cam{display:flex;align-items:center}
.cardwrap{display:flex;align-items:center;gap:80px}
.bignum{font-size:420px;font-weight:700;line-height:.8;color:var(--amber)}
.cardtitle{font-size:96px;line-height:1.05;margin:16px 0 18px;font-weight:700;max-width:1050px}
.chapters{font-size:34px;color:var(--muted)}
/* statement */
.stmt{display:flex;gap:60px;align-items:flex-start}
.k-statement .cam{display:flex;flex-direction:column;align-items:stretch;justify-content:center;padding-bottom:150px}
.points{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:56px;margin-left:260px}
.k-content .points{margin-left:0}
.pt{background:var(--surface);border-radius:22px;padding:30px 34px;min-height:220px}
.pt .h{font-size:34px;font-weight:700;line-height:1.15}
.pt .d{font-size:27px;color:var(--muted);margin-top:12px;line-height:1.35}
.bigicon{flex:none;width:180px;height:180px;border-radius:50%;background:var(--amber);color:var(--ink);font-size:96px;display:flex;align-items:center;justify-content:center}
.stitle{font-size:74px;line-height:1.08;margin:14px 0 26px;font-weight:700;max-width:1400px}
.sbody{font-size:38px;line-height:1.35;color:var(--muted);max-width:1400px}
.sbody.dark{color:var(--ink);max-width:1250px;margin-top:22px;font-size:34px}
/* block motion: shine sweep + spotlight (driven by --hl from the timeline) */
.blk{position:relative;--hl:0;--glow:245,166,35;box-shadow:0 0 0 calc(var(--hl)*5px) rgba(var(--glow),calc(var(--hl)*.95)),0 calc(var(--hl)*22px) calc(var(--hl)*48px) rgba(var(--glow),calc(var(--hl)*.35))}
.row.blk{box-shadow:none;border-radius:18px;padding:6px 14px 6px 6px;margin-left:-6px;background:rgba(245,166,35,calc(var(--hl)*.12))}
.row .num{background:color-mix(in srgb,var(--amber) calc(var(--hl)*100%),transparent);color:var(--amberDeep)}
.gcard,.step,.pt,.cside{overflow:hidden}
.shine{position:absolute;top:-20%;bottom:-20%;left:0;width:45%;pointer-events:none;opacity:0;
  background:linear-gradient(100deg,rgba(255,255,255,0) 0%,rgba(255,255,255,.75) 50%,rgba(255,255,255,0) 100%)}
.k-opener .blk{--glow:21,23,31}
/* first slide of each part: amber background */
.k-opener{background:var(--amber)}
.k-opener .kicker,.k-opener .sbody,.k-opener .stat{color:var(--ink)}
.k-opener .bigicon,.k-opener .sideicon{background:var(--ink);color:var(--amber)}
.k-opener .pt,.k-opener .gcard,.k-opener .step,.k-opener .cside{background:var(--bg)}
.k-opener .step.hi,.k-opener .cside.hi{background:var(--ink);color:#fff}
.k-opener .step.hi .sn{color:var(--amber)}
.k-opener .step.hi .d,.k-opener .cside.hi .d{color:#E6E7EC}
/* list */
.listwrap{display:flex;justify-content:space-between;align-items:center;margin-top:44px}
.list{display:flex;flex-direction:column;gap:26px;max-width:1290px}
.row{display:flex;gap:30px;align-items:center}
.num{flex:none;width:76px;height:76px;border-radius:50%;border:3px solid var(--amber);color:var(--amberDeep);font-size:34px;font-weight:700;display:flex;align-items:center;justify-content:center}
.row .h{font-size:38px;font-weight:700}
.row .d{font-size:28px;color:var(--muted);margin-top:4px}
.sideicon.small{width:240px;height:240px;font-size:110px}
.sideicon{flex:none;width:360px;height:360px;border-radius:50%;background:var(--surface);color:var(--amberDeep);font-size:170px;display:flex;align-items:center;justify-content:center}
/* steps */
.steps{position:absolute;left:120px;right:120px;bottom:130px;height:640px;display:flex;align-items:flex-end;gap:26px}
.step{flex:1;background:var(--surface);border-radius:22px;padding:28px 26px;transform-origin:bottom}
.step.hi{background:var(--amber)}
.step .sn{font-size:56px;font-weight:700;color:var(--amberDeep)}
.step.hi .sn{color:var(--ink)}
.step .h{font-size:32px;font-weight:700;margin-top:6px;line-height:1.15}
.step .d{font-size:24px;color:var(--muted);margin-top:10px;line-height:1.3}
.step.hi .d{color:var(--ink)}
/* grid */
.grid{position:absolute;left:120px;right:120px;top:330px;bottom:130px;display:grid;gap:26px}
.g4{grid-template-columns:repeat(2,1fr)} .g6{grid-template-columns:repeat(3,1fr)} .g10{grid-template-columns:repeat(5,1fr)}
.gcard{background:var(--surface);border-radius:22px;padding:32px 34px}
.gcard .sn{font-size:44px;font-weight:700;color:var(--amberDeep)}
.gcard .h{font-size:36px;font-weight:700;margin-top:10px;line-height:1.15}
.g10 .gcard{padding:24px 24px}
.g10 .gcard .sn{font-size:34px}
.g10 .gcard .h{font-size:29px}
.g10 .gcard .d{font-size:23px}
.gcard .d{font-size:29px;color:var(--muted);margin-top:10px;line-height:1.3}
/* compare */
.compare{position:absolute;left:120px;right:120px;top:350px;bottom:150px;display:flex;align-items:stretch;gap:0}
.cside{flex:1;background:var(--surface);border-radius:26px;padding:50px 56px}
.cside.hi{background:var(--amber)}
.cside .h{font-family:Caladea,serif;font-size:54px;font-weight:700;margin-bottom:20px;line-height:1.1}
.cside .d{font-size:34px;color:var(--muted);margin-top:14px}
.cside.hi .d{color:var(--ink)}
.vs{flex:none;align-self:center;width:120px;height:120px;margin:0 -20px;z-index:2;border-radius:50%;background:var(--bg);border:4px solid var(--amber);color:var(--amberDeep);font-size:40px;font-weight:700;display:flex;align-items:center;justify-content:center}
/* stat */
.statwrap{display:flex;justify-content:space-between;align-items:center;margin-top:20px}
.stat{font-size:170px;font-weight:700;color:var(--amberDeep);line-height:1}
.stat .tok{display:inline-block}
.stat.long{font-size:120px}
/* HUD */
#hud{position:absolute;left:120px;right:120px;bottom:48px;height:40px;display:flex;align-items:center;gap:30px}
#hudlabel{font-size:22px;font-weight:600;color:var(--muted);white-space:nowrap;min-width:640px}
#bars{flex:1;display:flex;gap:10px}
#bars div{flex:1;height:8px;border-radius:4px;background:var(--surface);overflow:hidden}
#bars i{display:block;height:100%;width:0;background:var(--amber)}
body.amberbg #bars i{background:var(--ink)} body.amberbg #bars div{background:rgba(0,0,0,.12)} body.amberbg #hudlabel{color:var(--ink)}
</style></head><body>
<div id="bg"><div class="glow" id="glow"></div>${[0, 1, 2, 3, 4].map((i) => `<div class="ring" data-r="${i}"></div>`).join("")}</div>
${scenes.join("\n")}
<div id="hud"><div id="hudlabel"></div><div id="bars">${partNames.map(() => "<div><i></i></div>").join("")}</div></div>
<script>
const TOTAL=${TOTAL}, PARTS=${JSON.stringify(partNames)}, PSTART=[], PEND=[];
const scenes=[...document.querySelectorAll('.scene')].map(s=>({el:s,start:+s.dataset.start,dur:+s.dataset.dur,part:+s.dataset.part,slide:s.dataset.slide,
  amber:s.classList.contains('k-opener'),cam:s.querySelector('.cam'),items:[...s.querySelectorAll('[data-a]')].map(e=>({e,a:e.dataset.a,i:+e.dataset.i,b:!!e.dataset.b,shine:e.querySelector(':scope > .shine')}))}));
scenes.forEach(s=>{if(s.part>=0&&s.part<9){if(PSTART[s.part]==null)PSTART[s.part]=s.start;PEND[s.part]=s.start+s.dur;}});
document.querySelectorAll('.stat').forEach(s=>{if(s.textContent.length>7)s.classList.add('long')});
const rings=[...document.querySelectorAll('.ring')], glow=document.getElementById('glow');
const bars=[...document.querySelectorAll('#bars i')], label=document.getElementById('hudlabel'), hud=document.getElementById('hud');
const clamp=(x)=>Math.max(0,Math.min(1,x));
const eo=(x)=>1-Math.pow(1-x,3);
const eb=(x)=>{const c=1.70158,c3=c+1;return 1+c3*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
window.setTime=function(t){
  // background ripple: rings breathe outward from a slowly drifting centre
  const cx=1500+Math.sin(t*0.05)*160, cy=820+Math.cos(t*0.04)*90;
  rings.forEach((r,i)=>{const ph=((t*0.06+i/5)%1); const d=300+ph*1500; r.style.width=r.style.height=d+'px';
    r.style.left=(cx-d/2)+'px'; r.style.top=(cy-d/2)+'px'; r.style.opacity=(0.35*(1-ph)).toFixed(3);});
  glow.style.left=(cx-550)+'px'; glow.style.top=(cy-550)+'px';
  let amber=false, curPart=-1, curSlide='';
  for(const s of scenes){
    const lt=t-s.start;
    if(lt<0||lt>=s.dur){s.el.style.display='none';continue;}
    s.el.style.display='block';
    const fin=clamp(lt/0.4), fout=clamp((s.dur-lt)/0.35);
    s.el.style.opacity=Math.min(eo(fin),fout).toFixed(3);
    const tin=1-eo(clamp(lt/0.55)), tout=1-clamp((s.dur-lt)/0.35);
    s.cam.style.transform='translateX('+(tin*90-tout*60).toFixed(1)+'px) scale('+(1+0.03*lt/s.dur).toFixed(4)+')';
    s.cam.style.filter=(tin>0.001||tout>0.001)?'blur('+((tin+tout)*9).toFixed(2)+'px)':'none';
    if(s.amber) amber=true; curPart=s.part; curSlide=s.slide;
    // which block is being explained right now (spotlight)
    const blks=s.items.filter(x=>x.b);
    for(const it of s.items){
      const raw=(lt-it.i)/0.9, p=clamp(raw), e=eo(p), b=eb(p), st=it.e.style;
      st.opacity=clamp(raw*1.8).toFixed(3);
      let tf='';
      if(it.a==='up') tf='perspective(1400px) translateY('+((1-e)*70).toFixed(1)+'px) rotateX('+((1-e)*-25).toFixed(1)+'deg)';
      else if(it.a==='left') tf='perspective(1400px) translateX('+((1-e)*-180).toFixed(1)+'px) rotateY('+((1-e)*40).toFixed(1)+'deg)';
      else if(it.a==='right') tf='perspective(1400px) translateX('+((1-e)*180).toFixed(1)+'px) rotateY('+((1-e)*-40).toFixed(1)+'deg)';
      else if(it.a==='pop') tf='perspective(1400px) translateY('+((1-e)*90).toFixed(1)+'px) rotateX('+((1-e)*-55).toFixed(1)+'deg) scale('+(0.72+0.28*b).toFixed(3)+')';
      else if(it.a==='grow') tf='scaleY('+(0.04+0.96*b).toFixed(3)+')';
      else if(it.a==='word') tf='perspective(900px) translateY('+((1-e)*55).toFixed(1)+'px) rotateX('+((1-e)*-80).toFixed(1)+'deg)';
      else if(it.a==='spin') tf='rotate('+((1-e)*-540).toFixed(1)+'deg) scale('+b.toFixed(3)+')';
      st.filter=p<1?'blur('+((1-e)*10).toFixed(2)+'px)':'none';
      if(it.b){
        const k=blks.indexOf(it), nx=blks[k+1];
        let hl=clamp((lt-it.i-0.5)/0.4);
        if(nx) hl*=clamp(1-(lt-nx.i)/0.4);
        hl=Math.max(0,hl); st.setProperty('--hl',hl.toFixed(3));
        if(it.a!=='grow') tf+=' translateY('+(-6*hl).toFixed(2)+'px) scale('+(1+0.02*hl).toFixed(4)+')';
        const sh=it.shine; if(sh){const sp=clamp((lt-it.i-0.45)/0.9);
          sh.style.opacity=(sp>0&&sp<1?Math.sin(Math.PI*sp):0).toFixed(3);
          sh.style.transform='translateX('+(-120+380*sp).toFixed(1)+'%) skewX(-18deg)';}
      }
      st.transform=tf;
    }
  }
  document.body.classList.toggle('amberbg',amber);
  const showHud=curPart>=0&&curPart<9; hud.style.opacity=showHud?1:0;
  if(showHud) label.textContent='PART '+(curPart+1)+' / 9  ·  '+PARTS[curPart]+(curSlide?'  ·  SLIDE '+curSlide:'');
  bars.forEach((b,i)=>{b.style.width=(clamp((t-PSTART[i])/(PEND[i]-PSTART[i]))*100).toFixed(2)+'%'});
};
window.TOTAL=TOTAL; setTime(0);
</script></body></html>`;

fs.writeFileSync(path.join(OUT, "video.html"), html);
fs.writeFileSync(path.join(OUT, "timeline.json"), JSON.stringify({ total: TOTAL, scenes: script }, null, 1));

// ── voice-over script (Arabic, timed)
let md = `# سكريبت الفيديو: Developing the Leader Within You\n\n`;
md += `**المدة:** ${fmt(TOTAL)} · **الكتابة على الشاشة:** إنجليزي · **التعليق الصوتي:** مصري\n\n`;
md += `> كل سلايد متقسم بلوكات. أول فقرة بتتقال وعنوان السلايد بيظهر، وبعدها كل فقرة بتتقال في نفس لحظة ظهور البلوك المكتوب اسمه قدامها.\n`;
md += `> الوقت اللي قدام كل فقرة تقريبي. سجّل براحتك وبنفس الترتيب، وسيب سكتة صغيرة بين كل فقرة والتانية، وأنا هظبط ظهور كل بلوك على صوتك.\n`;
md += `> رقم السلايد مكتوب جنب كل سلايد وظاهر تحت في الفيديو، والكلام هو نفسه الـ Notes بتاعة السلايد في البريزنتيشن.\n\n`;
let lastPart = null;
for (const s of script) {
  if (s.part !== lastPart && s.part >= 0 && s.part < 9) md += `\n## الجزء ${s.part + 1}: ${content.parts[s.part].title}\n\n`;
  lastPart = s.part;
  md += `### [${fmt(s.start)}] ${s.label}\n\n`;
  if (s.sayParts) for (const sp of s.sayParts) md += `- **[${fmt(s.start + sp.t)}] ${sp.h}:** ${sp.x}\n`;
  else md += `${s.say}\n`;
  md += `\n`;
}
fs.writeFileSync(path.join(__dirname, "Script_AR.md"), md);
console.log("scenes", script.length, "total", TOTAL, "s");
