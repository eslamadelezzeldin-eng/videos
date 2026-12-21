// First minute of the academic version (v3): intro + start of axis 1, as cinematic set pieces.
// Timings are estimated from the script (2.45 words/s) until the narration is recorded.
const fs = require("fs");
const path = require("path");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const fa = require("react-icons/fa");
const OUT = path.join(__dirname, "build_v3");
fs.mkdirSync(OUT, { recursive: true });
const svg = (n) => ReactDOMServer.renderToStaticMarkup(React.createElement(fa[n], { size: "1em" }));

// narration line lengths (words) → scene starts
const W = [27, 23, 26, 18, 17, 21, 19];
const starts = [0];
W.forEach((w) => starts.push(+(starts[starts.length - 1] + w / 2.45 + 0.7).toFixed(2)));
const TOTAL = 62;

// seeded network
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const nodes = Array.from({ length: 70 }, () => ({ x: 960 + (rnd() - 0.5) * 2200, y: 540 + (rnd() - 0.5) * 1300 }));
const edges = [];
nodes.forEach((a, i) => nodes.forEach((b, j) => { if (j > i && Math.hypot(a.x - b.x, a.y - b.y) < 330) edges.push([i, j]); }));
const net = (id) => `<svg class="net" id="${id}" viewBox="0 0 1920 1080">${edges.map(([i, j]) =>
  `<line x1="${nodes[i].x}" y1="${nodes[i].y}" x2="${nodes[j].x}" y2="${nodes[j].y}" data-d="${Math.hypot((nodes[i].x + nodes[j].x) / 2 - 960, (nodes[i].y + nodes[j].y) / 2 - 540).toFixed(0)}"/>`).join("")}
  ${nodes.map((n) => `<circle cx="${n.x}" cy="${n.y}" r="7" data-d="${Math.hypot(n.x - 960, n.y - 540).toFixed(0)}"/>`).join("")}</svg>`;

const book = (cls, title, year) => `<div class="book ${cls}"><div class="face front"><div class="by">JOHN C. MAXWELL</div><div class="bt">${title}</div><div class="yr">${year}</div></div>
  <div class="face back"></div><div class="face spine"></div></div>`;

const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:#070D1E;font-family:Inter,sans-serif;color:#fff}
h1,.bt,.pn,.q,.big,.eq{font-family:Caladea,serif}
#bg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,#16264D 0%,#0B1430 55%,#050A18 100%)}
.dust{position:absolute;width:6px;height:6px;border-radius:50%;background:radial-gradient(circle,rgba(232,195,80,.95),rgba(232,195,80,0) 70%)}
#vig{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%);pointer-events:none}
.scene{position:absolute;inset:0;display:none}.cam{position:absolute;inset:0}
.net{position:absolute;inset:0;width:1920px;height:1080px}
.net line{stroke:#E8C350;stroke-width:2;opacity:0}.net circle{fill:#FFE7A0;opacity:0;filter:drop-shadow(0 0 8px #E8C350)}
#seed{position:absolute;left:960px;top:540px;height:4px;width:0;background:linear-gradient(90deg,transparent,#FFE7A0,transparent);box-shadow:0 0 30px #E8C350;transform:translate(-50%,-50%)}
.stage{position:absolute;inset:0;perspective:1800px}
.book{position:absolute;top:300px;width:380px;height:520px;transform-style:preserve-3d}
.face{position:absolute;inset:0;backface-visibility:hidden}
.front{background:linear-gradient(150deg,#1E2E55,#0E1A36);border:3px solid #C9A227;border-radius:6px 16px 16px 6px;padding:50px 36px;box-shadow:inset 0 0 60px rgba(232,195,80,.15)}
.back{transform:rotateY(180deg);background:#0E1A36;border-radius:16px 6px 6px 16px}
.spine{width:60px;left:-30px;transform:rotateY(-90deg);background:linear-gradient(90deg,#C9A227,#8A6D10)}
.by{font-size:20px;letter-spacing:.22em;color:#E8C350;font-weight:700}.bt{font-size:48px;line-height:1.08;margin-top:40px;font-weight:700}
.yr{position:absolute;left:36px;bottom:40px;font-size:64px;color:#E8C350;font-family:Caladea,serif;font-weight:700}
.glare{position:absolute;inset:0;background:linear-gradient(110deg,transparent 40%,rgba(255,240,200,.35) 50%,transparent 60%);mix-blend-mode:screen}
.page{position:absolute;left:930px;top:500px;width:60px;height:80px;background:#F5F1E6;border-radius:3px;box-shadow:0 0 20px rgba(232,195,80,.5)}
.pillar{position:absolute;bottom:170px;width:130px;border-radius:14px 14px 0 0;transform-origin:50% 100%;
  background:linear-gradient(180deg,rgba(255,231,160,.95),rgba(201,162,39,.55) 40%,rgba(201,162,39,.05));box-shadow:0 0 50px rgba(232,195,80,.45)}
.pn{position:absolute;top:-80px;left:0;right:0;text-align:center;font-size:56px;font-weight:700;color:#FFE7A0}
.cap{position:absolute;left:0;right:0;text-align:center;font-size:30px;letter-spacing:.3em;font-weight:700;color:#E8C350}
.q{position:absolute;left:160px;right:160px;top:380px;text-align:center;font-size:92px;font-weight:700;line-height:1.15}
.w{display:inline-block}.gold{color:#FFD86B;text-shadow:0 0 40px rgba(232,195,80,.8)}
.split{position:absolute;left:960px;top:0;width:4px;height:0;background:linear-gradient(180deg,transparent,#FFE7A0,transparent);box-shadow:0 0 30px #E8C350;transform:translateX(-50%)}
.pl{position:absolute;top:220px;width:900px;text-align:center}.pl .k{font-size:28px;letter-spacing:.24em;color:#E8C350;font-weight:700}.pl h1{font-size:80px;margin-top:14px}
.orb{position:absolute;width:120px;height:120px;margin:-60px 0 0 -60px;border-radius:50%;background:radial-gradient(circle,#FFE7A0,#C9A227 60%,rgba(201,162,39,0) 72%);box-shadow:0 0 60px rgba(232,195,80,.7)}
.axis{position:absolute;left:140px;top:120px}.axis .n{font-family:Caladea,serif;font-size:180px;font-weight:700;color:#E8C350;line-height:1}.axis .t{font-size:30px;letter-spacing:.24em;font-weight:700;margin-top:10px}
.cone{position:absolute;left:1210px;top:-80px;width:600px;height:1000px;background:linear-gradient(180deg,rgba(255,231,160,.35),rgba(255,231,160,0));clip-path:polygon(42% 0,58% 0,100% 100%,0 100%)}
.chair{position:absolute;left:1360px;top:430px;font-size:300px;color:#C9CFDD}
.tl{position:absolute;left:1420px;top:780px;padding:10px 30px;border:2px solid #C9CFDD;border-radius:999px;font-size:30px;letter-spacing:.16em}
.big{position:absolute;left:0;right:0;top:470px;text-align:center;font-size:150px;font-weight:700;letter-spacing:.06em;color:#FFE7A0;text-shadow:0 0 60px rgba(232,195,80,.8)}
.eqrow{position:absolute;left:260px;right:260px;display:flex;align-items:center;justify-content:center;gap:50px;font-family:Caladea,serif;font-size:96px;font-weight:700}
.eqrow .ar{color:#E8C350;font-size:80px}.dim{color:#8B93AB}
#prog{position:absolute;left:0;bottom:0;height:5px;background:#C9A227;width:0}
[data-a]{opacity:0}
</style></head><body>
<div id="bg"></div>${Array.from({ length: 50 }, (_, i) => `<i class="dust" data-k="${i}"></i>`).join("")}
<section class="scene" data-start="${starts[0]}" data-dur="${((starts[1])-starts[0]).toFixed(2)}" data-s="0"><div class="cam"><div id="seed"></div>${net("n0")}</div></section>
<section class="scene" data-start="${starts[1]}" data-dur="${((starts[2])-starts[1]).toFixed(2)}" data-s="1"><div class="cam"><div class="stage">${book("b1", "Developing the Leader Within You", "1993")}${book("b2", "Developing the Leaders Around You", "1995")}<div class="glare" id="glare"></div></div></div></section>
<section class="scene" data-start="${starts[2]}" data-dur="${((starts[3])-starts[2]).toFixed(2)}" data-s="2"><div class="cam">${Array.from({ length: 20 }, (_, i) => `<i class="page" data-p="${i}"></i>`).join("")}
  ${Array.from({ length: 10 }, (_, i) => `<div class="pillar" data-k="${i}" style="left:${215 + i * 155}px;height:${300 + (i % 5) * 40}px"><div class="pn">${String(i + 1).padStart(2, "0")}</div></div>`).join("")}
  <div class="cap" style="top:960px" data-a="up" data-i="4">DEFINE · ANALYZE · APPLY</div></div></section>
<section class="scene" data-start="${starts[3]}" data-dur="${((starts[4])-starts[3]).toFixed(2)}" data-s="3"><div class="cam"><div class="q">${"Leadership is not only born. It can be".split(" ").map((w, k) => `<span class="w" data-a="word" data-i="${(0.3 + k * 0.28).toFixed(2)}">${w}</span>`).join(" ")} <span class="w gold" data-a="word" data-i="3.2">learned.</span></div></div></section>
<section class="scene" data-start="${starts[4]}" data-dur="${((starts[5])-starts[4]).toFixed(2)}" data-s="4"><div class="cam"><div class="split" id="split"></div>
  <div class="pl" style="left:30px" data-a="up" data-i="0.6"><div class="k">PART 1</div><h1>Lead Yourself</h1></div>
  <div class="pl" style="left:990px" data-a="up" data-i="2.8"><div class="k">PART 2</div><h1>Lead Others</h1></div>
  <i class="orb" id="o0"></i>${Array.from({ length: 8 }, (_, i) => `<i class="orb ob" data-k="${i}"></i>`).join("")}</div></section>
<section class="scene" data-start="${starts[5]}" data-dur="${((starts[6])-starts[5]).toFixed(2)}" data-s="5"><div class="cam"><div class="axis" data-a="up" data-i="0.2"><div class="n">01</div><div class="t">LEADERSHIP = INFLUENCE</div></div>
  <div class="cone" id="cone"></div><div class="chair" id="chair">${svg("FaChair")}</div><div class="tl" id="tl">TITLE</div>${net("n5")}<div class="big" id="infl">INFLUENCE</div></div></section>
<section class="scene" data-start="${starts[6]}" data-dur="${((TOTAL)-starts[6]).toFixed(2)}" data-s="6"><div class="cam">
  <div class="eqrow" style="top:330px"><span data-a="left" data-i="0.3" class="dim">Title</span><span class="ar" data-a="pop" data-i="0.9">→</span><span data-a="right" data-i="1.3" class="dim">Position</span></div>
  <div class="eqrow" style="top:560px"><span data-a="left" data-i="3.2" class="gold">Influence</span><span class="ar" data-a="pop" data-i="3.8">→</span><span data-a="right" data-i="4.2" class="gold">Followers</span></div></div></section>
<div id="vig"></div><div id="prog"></div>
<script>
const ST=${JSON.stringify(starts)}, TOTAL=${TOTAL};
const clamp=x=>Math.max(0,Math.min(1,x)), eo=x=>1-Math.pow(1-x,3), eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const eb=x=>{const c=1.70158,c3=c+1;return 1+c3*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const S=[...document.querySelectorAll('.scene')].map((el,k)=>({el,k,start:ST[k],end:k===6?TOTAL:ST[k+1],cam:el.querySelector('.cam'),
  items:[...el.querySelectorAll('[data-a]')].map(e=>({e,a:e.dataset.a,i:+e.dataset.i}))}));
const dust=[...document.querySelectorAll('.dust')].map((d,i)=>({d,sx:(i*373)%1920,sy:(i*619)%1080,sp:8+(i*37)%26,ph:i*1.7,sc:.5+((i*53)%10)/10}));
function grow(svgEl,t,speed){ // network grows outward from the centre
  svgEl.querySelectorAll('line').forEach(l=>{const p=clamp((t*speed-(+l.dataset.d))/140);l.style.opacity=(p*.55).toFixed(3);});
  svgEl.querySelectorAll('circle').forEach(c=>{const p=clamp((t*speed-(+c.dataset.d))/90);c.style.opacity=p.toFixed(3);c.setAttribute('r',(3+5*eb(p)).toFixed(2));});
}
window.setTime=function(t){
  dust.forEach(d=>{const y=(d.sy-t*d.sp)%1080,yy=y<0?y+1080:y,x=d.sx+Math.sin(t*.35+d.ph)*40;d.d.style.transform='translate('+x.toFixed(1)+'px,'+yy.toFixed(1)+'px) scale('+d.sc+')';d.d.style.opacity=(.25+.35*Math.sin(t*.8+d.ph)).toFixed(3);});
  document.getElementById('prog').style.width=(100*t/TOTAL).toFixed(2)+'%';
  for(const s of S){
    const lt=t-s.start, dur=s.end-s.start;
    if(lt<0||lt>=dur){s.el.style.display='none';continue;}
    s.el.style.display='block';
    const tin=1-eo(clamp(lt/0.6)), tout=1-clamp((dur-lt)/0.35);
    s.el.style.opacity=(1-tout).toFixed(3);
    s.cam.style.filter=(tin>0.002||tout>0.002)?'blur('+((tin+tout)*14).toFixed(2)+'px)':'none';
    let camTf='translateX('+(tin*140-tout*80).toFixed(1)+'px)';
    for(const it of s.items){const raw=(lt-it.i)/0.8,p=clamp(raw),e=eo(p),b=eb(p),st=it.e.style;st.opacity=clamp(raw*1.8).toFixed(3);
      st.transform=it.a==='up'?'translateY('+((1-e)*50).toFixed(1)+'px)':it.a==='word'?'perspective(900px) translateY('+((1-e)*70).toFixed(1)+'px) rotateX('+((1-e)*-85).toFixed(1)+'deg)':
        it.a==='left'?'translateX('+((1-e)*-200).toFixed(1)+'px)':it.a==='right'?'translateX('+((1-e)*200).toFixed(1)+'px)':'scale('+(0.5+0.5*b).toFixed(3)+')';
      st.filter=p<1?'blur('+((1-e)*10).toFixed(1)+'px)':'none';}
    if(s.k===0){ // seed line, then the network bursts out while the camera pulls back
      const sd=document.getElementById('seed'); const g=eo(clamp((lt-0.3)/1.6)); sd.style.width=(g*900).toFixed(0)+'px'; sd.style.opacity=(1-clamp((lt-2.2)/0.6)).toFixed(3);
      grow(document.getElementById('n0'),Math.max(0,lt-1.9),420);
      camTf+=' scale('+(1.7-0.7*eio(clamp((lt-1.9)/8))).toFixed(4)+')';
    }
    if(s.k===1){ // two books turning in space
      const b1=s.el.querySelector('.b1'),b2=s.el.querySelector('.b2');
      const r=-35+lt*6, f=Math.sin(lt*1.2)*14;
      b1.style.left=(560-eo(clamp(lt/1.2))*0)+'px';b2.style.left='980px';
      b1.style.transform='translateY('+(f+(1-eo(clamp(lt/1.2)))*600).toFixed(1)+'px) rotateY('+r.toFixed(1)+'deg) rotateX(8deg)';
      b2.style.transform='translateY('+(-f+(1-eo(clamp((lt-0.5)/1.2)))*600).toFixed(1)+'px) rotateY('+(-r).toFixed(1)+'deg) rotateX(8deg)';
      const gp=((lt-1.5)%3.5)/3.5; document.getElementById('glare').style.transform='translateX('+((gp*2-1)*1200).toFixed(0)+'px)';
      camTf+=' scale('+(1+0.05*lt/dur).toFixed(4)+')';
    }
    if(s.k===2){ // pages fly into place, then ten pillars of light rise
      s.el.querySelectorAll('.page').forEach(p=>{const k=+p.dataset.p,q=clamp((lt-0.1-k*0.04)/1.4),e=eio(q),ang=k*0.9;
        const tx=Math.cos(ang)*900*e+(215+(k%10)*155+35-930)*clamp((lt-1.6)/0.8), ty=Math.sin(ang)*420*e*(1-clamp((lt-1.6)/0.8))+ 300*clamp((lt-1.6)/0.8);
        p.style.transform='translate('+tx.toFixed(0)+'px,'+ty.toFixed(0)+'px) rotate('+(k*40*e).toFixed(0)+'deg)';p.style.opacity=(clamp(lt/0.3)*(1-clamp((lt-2.3)/0.4))).toFixed(3);});
      s.el.querySelectorAll('.pillar').forEach(p=>{const k=+p.dataset.k,q=clamp((lt-2.2-k*0.18)/0.9);p.style.transform='scaleY('+(0.02+0.98*eb(q)).toFixed(3)+')';p.style.opacity=clamp(q*3).toFixed(3);});
      camTf+=' scale('+(1.08-0.08*eio(clamp(lt/dur))).toFixed(4)+')';
    }
    if(s.k===3) camTf+=' scale('+(1+0.06*lt/dur).toFixed(4)+')';
    if(s.k===4){ // light splits the screen; one orb on the left, orbs multiplying on the right
      document.getElementById('split').style.height=(eo(clamp(lt/1))*1080).toFixed(0)+'px';
      const o0=document.getElementById('o0'),a=eb(clamp((lt-0.8)/0.7));o0.style.left='480px';o0.style.top='640px';o0.style.transform='scale('+a.toFixed(3)+')';o0.style.opacity=clamp((lt-0.8)/0.3);
      const stage=Math.min(3,Math.floor(Math.max(0,lt-3)/1.1)+1), cnt=[1,2,4,8][stage];
      s.el.querySelectorAll('.ob').forEach(o=>{const k=+o.dataset.k;const on=k<cnt&&lt>3;const row=Math.floor(k/4),col=k%4;
        const n=Math.min(cnt,4),cx=1440+(col-(n-1)/2)*150,cy=cnt>4?580+row*150:650;o.style.left=cx+'px';o.style.top=cy+'px';
        o.style.opacity=on?1:0;o.style.transform='scale('+(on?eb(clamp((lt-3-Math.floor(Math.log2(k+1))*1.1)/0.6)):0).toFixed(3)+')';});
    }
    if(s.k===5){ // empty chair in a spotlight, then it fades and the network of influence takes over
      const fade=clamp((lt-4.2)/1.2);
      document.getElementById('cone').style.opacity=(clamp((lt-0.6)/0.8)*(1-fade)).toFixed(3);
      document.getElementById('chair').style.opacity=(clamp((lt-0.9)/0.8)*(1-fade)).toFixed(3);
      document.getElementById('tl').style.opacity=(clamp((lt-1.6)/0.6)*(1-fade)).toFixed(3);
      grow(document.getElementById('n5'),Math.max(0,lt-4.6),500);
      const ip=clamp((lt-5.6)/0.9);const inf=document.getElementById('infl');inf.style.opacity=ip.toFixed(3);inf.style.transform='scale('+(0.6+0.4*eb(ip)).toFixed(3)+')';inf.style.filter=ip<1?'blur('+((1-ip)*12).toFixed(1)+'px)':'none';
      camTf+=' scale('+(1+0.05*lt/dur).toFixed(4)+')';
    }
    s.cam.style.transform=camTf;
  }
};
window.TOTAL=TOTAL; setTime(0);
</script></body></html>`;
fs.writeFileSync(path.join(OUT, "video.html"), html);
console.log("scene starts", starts);
