// Motion-graphics version of the group deck: every slide becomes an animated scene,
// timed to the recorded narration (anim_data.json comes from build_data.py + sync.json).
// Output: build/video.html driven by window.setTime(t), rendered by ../render.js.
const fs = require("fs");
const path = require("path");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const fa = require("react-icons/fa");
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "anim_data.json"), "utf8"));
const OUT = path.join(__dirname, "build");
fs.mkdirSync(OUT, { recursive: true });

const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const svg = (n) => ReactDOMServer.renderToStaticMarkup(React.createElement(fa[n], { size: "1em" }));
const pad = (n) => String(n).padStart(2, "0");
// generic animated element: a = animation, i = entrance (scene-local s)
const el = (cls, a, i, inner, style = "", extra = "") =>
  `<div class="${cls}" data-a="${a}" data-i="${(+i).toFixed(2)}" ${extra} style="${style}">${inner}</div>`;
// kinetic words
const words = (text, t0, step = 0.06, cls = "w") =>
  esc(text).split(" ").map((w, k) => `<span class="${cls}" data-a="word" data-i="${(t0 + k * step).toFixed(2)}">${w}</span>`).join(" ");

function header(s) {
  return `<div class="kick" data-a="up" data-i="0.15">${esc(s.kicker)}</div>
    <h1 class="ttl">${words(s.title, 0.35)}</h1>
    <div class="uline" data-a="sweep" data-i="0.9"></div>
    ${s.sub ? `<div class="sub" data-a="up" data-i="1.4">${esc(s.sub)}</div>` : ""}`;
}
const segEnd = (s, k) => (k + 1 < s.times.length ? s.times[k + 1] : s.end - s.start - 0.8);

const T = {};
// ── hero + stack: each block arrives big on the right, then files into the list on the left
T.hero = T.quote = (s) => {
  const n = s.blocks.length;
  const two = n > 6;
  const sc = two ? 0.3 : n === 6 ? 0.44 : 0.5;
  const slot = two ? 104 : n === 6 ? 140 : 160;
  const top = s.sub ? 360 : 300;
  const cards = s.blocks.map((b, k) => {
    const isQ = b.quote;
    const col = two ? Math.floor(k / 5) : 0, row = two ? k % 5 : k;
    const cx = 120 + col * 330, cy = top + row * slot;
    const nx = k + 1 < n ? s.times[k + 1] : 9999;
    const badge = isQ ? `<div class="qmark">“</div>` : `<div class="badge">${b.num ? b.num : pad(k + 1)}</div>`;
    const head = isQ ? `<div class="qtext">${words(b.head, s.times[k] + 0.4, 0.09)}</div><div class="qlab">KEY IDEA</div>`
      : `<div class="hh">${words(b.head, s.times[k] + 0.35, 0.07)}</div>${b.desc ? `<div class="hd" data-fade="1">${esc(b.desc)}</div>` : ""}`;
    return `<div class="gcard hero${isQ ? " q" : ""}" data-a="hero" data-i="${s.times[k].toFixed(2)}" data-n="${nx.toFixed(2)}"
      data-cx="${cx}" data-cy="${cy}" data-cs="${sc}">${badge}<div class="hb">${head}</div><i class="shine"></i></div>`;
  });
  return header(s) + cards.join("");
};
// ── stats: numbers count up
T.stats = (s) => {
  const n = s.blocks.length, w = 1680 / n;
  return header(s) + s.blocks.map((b, k) => {
    const val = b.num || b.head, lab = b.num ? b.head : b.desc;
    const m = val.match(/^([\d,]+)(.*)$/);
    const year = /^\d{4}$/.test(val);
    const num = m && !year ? `<span class="cnt" data-to="${m[1].replace(/,/g, "")}" data-comma="${m[1].includes(",") ? 1 : 0}" data-i="${s.times[k]}">0</span>${esc(m[2])}` : esc(val);
    return el("gcard stat", "pop", s.times[k], `<div class="sv">${num}</div><div class="sl">${esc(lab)}</div><i class="shine"></i>`,
      `left:${120 + k * w}px;width:${w - 40}px;top:${s.sub ? 470 : 420}px`);
  }).join("");
};
// ── levels: a staircase that builds step by step, a marker climbs it
T.levels = (s) => {
  const n = s.blocks.length, gap = 24, w = (1680 - gap * (n - 1)) / n;
  const steps = s.blocks.map((b, k) => {
    const h = 260 + (420 * k) / (n - 1);
    return el(`gcard step${k === n - 1 ? " top" : ""}`, "grow", s.times[k],
      `<div class="lv">LEVEL ${b.level || k + 1}</div><div class="ln">${esc(b.head)}</div><div class="ld">${esc(b.desc)}</div><i class="shine"></i>`,
      `left:${120 + k * (w + gap)}px;width:${w}px;height:${h}px;bottom:110px`);
  }).join("");
  const marks = s.blocks.map((b, k) => ({ x: 120 + k * (w + gap) + w / 2, y: 1080 - 110 - (260 + (420 * k) / (n - 1)) - 70, t: s.times[k] }));
  return header(s) + steps + `<div class="climber" data-a="climb" data-i="${s.times[0]}" data-path='${JSON.stringify(marks)}'>${svg("FaUserTie")}</div>`;
};
// ── timeline: a line draws from node to node
T.timeline = (s) => {
  const n = s.blocks.length, x0 = 220, x1 = 1700, y = 560, dx = (x1 - x0) / (n - 1);
  const nodes = s.blocks.map((b, k) =>
    el("gcard node", "pop", s.times[k], `<div class="nd">${b.num || k + 1}</div><div class="nh">${esc(b.head)}</div>${b.desc ? `<div class="nds">${esc(b.desc)}</div>` : ""}`,
      `left:${x0 + k * dx - 130}px;top:${y - 55}px;width:260px`)).join("");
  return header(s) + `<div class="tline"><i data-a="line" data-path='${JSON.stringify(s.blocks.map((_, k) => ({ x: k * dx, t: s.times[k] })))}' style="left:${x0}px;top:${y}px"></i></div>` + nodes;
};
// ── compare: two sides meet in the middle
T.compare = (s) => {
  const rows = s.blocks.map((b) => b.raw.split(" ↔ "));
  const out = rows.map((r, k) => {
    const y = 300 + k * (k === 0 ? 0 : 1) * 100 + (k > 0 ? 40 : 0);
    if (k === 0)
      return el("gcard chd l", "left", s.times[0], esc(r[0]), `top:${y}px`) + el("vs", "spin", s.times[0] + 0.4, "VS", `top:${y - 6}px`) + el("gcard chd r", "right", s.times[0] + 0.2, esc(r[1] || ""), `top:${y}px`);
    return el("gcard crow l", "left", s.times[k], esc(r[0]), `top:${y}px`) + el("arr", "pop", s.times[k] + 0.35, svg("FaArrowRight"), `top:${y + 10}px`) +
      el("gcard crow r", "right", s.times[k] + 0.25, esc(r[1] || ""), `top:${y}px`);
  });
  return header(s) + out.join("");
};
// ── Egypt lens: what we see, then what leaders can do
T.egypt = (s) => header({ ...s, kicker: "EGYPT & MENA LENS" }) + s.blocks.map((b, k) => {
  const t0 = s.times[k], tdo = t0 + (segEnd(s, k) - t0) * 0.5;
  return `<div class="gcard eg" data-a="pop" data-i="${t0.toFixed(2)}" data-b="1" style="left:${120 + k * 860}px">
    <div class="tag">${esc(b.tag)}</div>
    <div class="lab">${svg("FaEye")} WHAT WE SEE</div><div class="see">${words(b.see, t0 + 0.5, 0.045)}</div>
    <div class="do" data-a="up" data-i="${tdo.toFixed(2)}"><div class="lab gold">${svg("FaLightbulb")} WHAT LEADERS CAN DO</div><div class="dot">${esc(b.do)}</div></div>
    <i class="shine"></i></div>`;
}).join("");
// ── table: columns, then rows one by one
T.table = (s) => {
  const cells = s.blocks[0].raw.split(" | ");
  const t0 = s.times[0], t1 = segEnd(s, 0), rows = [];
  for (let r = 0; r * 3 < cells.length; r++) rows.push(cells.slice(r * 3, r * 3 + 3));
  return header(s) + rows.map((r, k) => {
    const ti = k === 0 ? t0 : t0 + ((t1 - t0) * k) / rows.length;
    return el(`gcard trow${k === 0 ? " th" : ""}`, k === 0 ? "pop" : "left", ti, r.map((c) => `<span>${esc(c)}</span>`).join(""), `top:${290 + k * 105}px`);
  }).join("");
};
// ── two lists that fill in
T.twolist = (s) => header(s) + s.blocks.map((b, k) => {
  const items = b.raw.split(" / ").slice(1), t0 = s.times[k], t1 = segEnd(s, k);
  return `<div class="gcard tl${k ? " r" : ""}" data-a="pop" data-i="${t0.toFixed(2)}" style="left:${120 + k * 860}px">
    <div class="tlh">${esc(b.head || b.raw.split(" / ")[0])}</div>
    ${items.map((x, j) => el("li", "left", t0 + 0.6 + ((t1 - t0 - 0.8) * j) / items.length, `${svg("FaCheckCircle")} ${esc(x)}`)).join("")}</div>`;
}).join("");
// ── agenda: two rows of five sections
T.agenda = (s) => {
  const names = [["Influence", "Priorities"], ["Integrity", "Positive Change"], ["Problem Solving", "Attitude"], ["People", "Vision"], ["Self-Discipline", "Staff Development"],
    ["Raising Leaders", "Creating a Climate"], ["Identifying", "Nurturing"], ["Equipping", "Developing"], ["Dream Team", "Coaching"], ["Realizing Value", "Reproducing Leaders"]];
  const lab = (k, txt, y) => el("plab", "up", s.times[k], txt, `top:${y}px`);
  const tiles = names.map((nm, j) => {
    const part = j < 5 ? 0 : 1, k = part ? 3 : 1, t0 = s.times[k], t1 = segEnd(s, k);
    return el(`gcard tile${part ? " p2" : ""}`, "pop", t0 + ((t1 - t0 - 0.5) * (j % 5)) / 5,
      `<div class="tn">${pad(j + 1)}</div><div class="tt">${esc(nm[0])}<br>${esc(nm[1])}</div><i class="shine"></i>`,
      `left:${120 + (j % 5) * 340}px;top:${part ? 700 : 380}px`);
  }).join("");
  return header(s) + lab(0, "PART 1 · DEVELOPING THE LEADER WITHIN YOU", 320) + lab(2, "PART 2 · DEVELOPING THE LEADERS AROUND YOU", 640) + tiles;
};
// ── openers
const OPI = { 1: "FaCompass", 4: "FaUserTie", 30: "FaUsers", 57: "FaComments" };
T.opener = (s) => `<div class="op">
  <div class="ring" data-a="ring" data-i="0.2"></div><div class="ring" data-a="ring" data-i="0.6"></div><div class="ring" data-a="ring" data-i="1.0"></div>
  <div class="opi" data-a="spin" data-i="0.3">${svg(OPI[s.slide])}</div>
  <div class="opk" data-a="up" data-i="0.6">${esc(s.kicker)}</div>
  <h1 class="opt">${words(s.title, 0.9, 0.09)}</h1>
  <div class="ops" data-a="up" data-i="2.2">${esc(s.sub)}</div></div>`;

const scenes = D.slides.map((s) => {
  const body = T[s.template](s);
  const dark = s.template === "opener" ? " opn" : "";
  return `<section class="scene${dark}" data-start="${s.start}" data-dur="${(s.end - s.start).toFixed(2)}"><div class="cam">${body}</div></section>`;
});

const css = fs.readFileSync(path.join(__dirname, "anim.css"), "utf8");
const js = fs.readFileSync(path.join(__dirname, "anim_engine.js"), "utf8");
const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}</style></head><body>
<div id="bg"><div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div><div id="grid"></div>
${Array.from({ length: 40 }, (_, i) => `<i class="dust" data-k="${i}"></i>`).join("")}</div>
${scenes.join("\n")}
<div id="prog"></div>
<script>window.TOTAL=${D.total};</script><script>${js}</script></body></html>`;
fs.writeFileSync(path.join(OUT, "video.html"), html);
console.log("scenes", scenes.length, "total", D.total);
