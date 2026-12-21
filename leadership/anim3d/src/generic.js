// ── generic 3D templates for the rest of the academic video (appended after the intro set pieces)
// Each builder gets (g, spec) and returns { update(lt, dur) } ; item times are shot-local seconds.

function wrapLines(g, text, maxW) {
  const words = String(text).split(" "), out = []; let cur = "";
  for (const w of words) { const t = cur ? cur + " " + w : w; if (g.measureText(t).width > maxW && cur) { out.push(cur); cur = w; } else cur = t; }
  if (cur) out.push(cur); return out;
}
// a glass card with optional number badge, title and body text
function cardMesh(title, body, { num = "", w = 3.4, gold = false, titleSize = 64, bodySize = 40, h = null } = {}) {
  const PX = 220, cw = Math.round(w * PX);
  const c = document.createElement("canvas"), x = c.getContext("2d");
  x.font = `700 ${titleSize}px Caladea`; const tl = wrapLines(x, title, cw - (num ? 230 : 110));
  x.font = `500 ${bodySize}px Inter`; const bl = body ? wrapLines(x, body, cw - (num ? 230 : 110)) : [];
  const ch = h ? Math.round(h * PX) : Math.max(num ? 240 : 170, 60 + tl.length * titleSize * 1.15 + (bl.length ? 24 : 0) + bl.length * bodySize * 1.35 + 50);
  c.width = cw; c.height = ch;
  const r = 34; x.beginPath(); x.roundRect(6, 6, cw - 12, ch - 12, r);
  const gr = x.createLinearGradient(0, 0, cw, ch);
  if (gold) { gr.addColorStop(0, "rgba(248,214,110,0.97)"); gr.addColorStop(1, "rgba(196,154,36,0.97)"); }
  else { gr.addColorStop(0, "rgba(58,86,150,0.92)"); gr.addColorStop(1, "rgba(24,40,82,0.92)"); }
  x.fillStyle = gr; x.fill(); x.lineWidth = 5; x.strokeStyle = gold ? "rgba(255,240,190,0.9)" : "rgba(232,195,80,0.65)"; x.stroke();
  let tx = 55;
  if (num) { x.beginPath(); x.arc(110, 115, 70, 0, Math.PI * 2); x.fillStyle = gold ? "#13203f" : "#e8c350"; x.fill();
    x.fillStyle = gold ? "#e8c350" : "#13203f"; x.font = `700 ${num.length > 2 ? 46 : 66}px Caladea`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(num, 110, 118); x.textAlign = "left"; tx = 210; }
  x.textBaseline = "alphabetic"; x.fillStyle = gold ? "#13203f" : "#ffffff"; x.font = `700 ${titleSize}px Caladea`;
  let y = 60 + titleSize; tl.forEach((l) => { x.fillText(l, tx, y); y += titleSize * 1.15; });
  x.fillStyle = gold ? "#2a2a2a" : "#c9d3ea"; x.font = `500 ${bodySize}px Inter`; y += 18;
  bl.forEach((l) => { x.fillText(l, tx, y); y += bodySize * 1.35; });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const grp = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }); mat.color.setScalar(0.95);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w, ch / PX), mat); grp.add(face);
  // a soft gold halo behind the card, lit while the card is being explained
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.35, ch / PX + 0.35), new THREE.MeshBasicMaterial({ color: 0xffd86b, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
  halo.position.z = -0.03; grp.add(halo);
  const back = new THREE.Mesh(new THREE.BoxGeometry(w * 0.985, ch / PX * 0.985, 0.08), new THREE.MeshStandardMaterial({ color: gold ? 0x9c7b12 : 0x132245, metalness: 0.6, roughness: 0.35, transparent: true }));
  back.position.z = -0.06; grp.add(back);
  grp.userData = { w, h: ch / PX, halo };
  return grp;
}
function setHalo(card, v) { card.userData.halo.material.opacity = 0.45 * v; }
// card entrance: from depth with a tilt, a blur-free 3D swing
function enter(o, home, lt, ti, from = new THREE.Vector3(0, -1.5, -10), spin = 0.9) {
  const q = clamp((lt - ti) / 0.9), e = eo(q);
  o.position.lerpVectors(home.clone().add(from), home, e);
  o.rotation.set((1 - e) * -spin * 0.6, (1 - e) * spin, 0);
  setOpacity(o, clamp((lt - ti) / 0.35));
  return q;
}
const activeIndex = (times, lt) => { let a = -1; times.forEach((t, k) => { if (lt >= t) a = k; }); return a; };
function lookSmooth(target, lt, keys, dist, height = 0.6) {
  // camera eases between key targets (one per revealed item)
  let a = keys[0], b = keys[0];
  for (const k of keys) if (lt >= k.t) { a = b; b = k; }
  const e = eio(clamp((lt - b.t) / 1.1)), p = a.p.clone().lerp(b.p, e);
  camera.position.set(p.x * 0.55 + Math.sin(lt * 0.15) * 0.6, p.y * 0.4 + height, p.z + dist);
  camera.lookAt(p.x * 0.75, p.y * 0.7, p.z);
}

const T3 = {};
// key phrases flying in from depth
T3.phrase = (g, s) => {
  const ph = s.phrases.slice(0, 3);
  const objs = ph.map((p, k) => { const o = text3D(p, k === 0 ? 1.15 : 0.8, { color: k === 0 ? "#ffd86b" : "#ffffff", bright: k === 0, glow: k === 0 ? 4 : 0, edge: "#6b5410" }, k === 0 ? 8 : 4);
    o.userData.home = new THREE.Vector3(0, ph.length === 1 ? 0 : 1.1 - k * 1.5, 0); g.add(o); return o; });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(5.5, 0.02, 8, 200), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: 0.35 })); ring.position.z = -3; g.add(ring);
  return { update(lt, dur) {
    objs.forEach((o, k) => enter(o, o.userData.home, lt, 0.3 + k * 0.6, new THREE.Vector3(0, 0, -16), 0.7));
    ring.rotation.z = lt * 0.2; ring.scale.setScalar(0.7 + 0.3 * eo(clamp(lt / 1.5)));
    camera.position.set(Math.sin(lt * 0.12) * 2.2, 0.4, lerp(11, 9.5, eio(clamp(lt / dur)))); camera.lookAt(0, 0, 0);
    return { floor: false }; } };
};
// numbers that count up on rising columns
T3.counter = (g, s) => {
  const raw = s.override || s.phrases.join(" · ").split(" · ");
  const vals = raw.map((r) => { const m = r.match(/^([\d,]+)(%|\+)?\s*(.*)$/); return m ? { n: +m[1].replace(/,/g, ""), suf: m[2] || "", lab: m[3], comma: m[1].includes(",") } : { n: 0, suf: "", lab: r, comma: false }; });
  const cols = vals.map((v, k) => {
    const x = (k - (vals.length - 1) / 2) * (vals.length > 3 ? 3.3 : 4);
    const h = vals.length > 1 ? 1.2 + (k / (vals.length - 1)) * 2.6 : 2.8;
    const bar = new THREE.Mesh(new THREE.BoxGeometry(1.4, h, 1.4), new THREE.MeshStandardMaterial({ color: 0xe8c350, metalness: 0.8, roughness: 0.28, emissive: 0x6a4e08, emissiveIntensity: 0.3 }));
    bar.geometry.translate(0, h / 2, 0); bar.position.set(x, -2.6, 0); g.add(bar);
    const c = document.createElement("canvas"); c.width = 900; c.height = 260; const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    const num = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 0.98), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false })); num.material.color.setScalar(1.15); g.add(num);
    const lab = v.lab ? text3D(v.lab, 0.36, { font: "Inter", color: "#ffffff", size: 80, weight: "700" }, 1) : null; if (lab) g.add(lab);
    return { bar, num, c, tex, lab, x, h, v, last: -1 };
  });
  const times = s.itemTimes.length ? s.itemTimes : vals.map((_, k) => 0.5 + k * 0.9);
  return { update(lt, dur) {
    cols.forEach((o, k) => {
      const ti = times[k] ?? times[times.length - 1] + k * 0.6, q = clamp((lt - ti) / 1.3);
      o.bar.scale.y = 0.02 + 0.98 * eo(q); o.bar.visible = q > 0;
      const val = Math.round(o.v.n * eo(clamp((lt - ti) / 1.6)));
      if (val !== o.last) { o.last = val; const x = o.c.getContext("2d"); x.clearRect(0, 0, 900, 260); x.font = "700 200px Caladea"; x.textAlign = "center"; x.fillStyle = "#ffd86b";
        x.fillText((o.v.comma ? val.toLocaleString("en-US") : val) + o.v.suf, 450, 210); o.tex.needsUpdate = true; }
      o.num.position.set(o.x, -2.6 + o.h * eo(q) + 0.75, 0.75); setOpacity(o.num, clamp((lt - ti) / 0.4));
      if (o.lab) { o.lab.position.set(o.x, -3.3, 1.2); setOpacity(o.lab, clamp((lt - ti - 0.4) / 0.5)); }
    });
    camera.position.set(Math.sin(lt * 0.1) * 2.5, 1.2, lerp(13.5, 12, eio(clamp(lt / dur)))); camera.lookAt(0, -0.4, 0);
    return { floor: true }; } };
};
// staircase / pyramid of levels, each level lands when it is explained
T3.steps = (g, s) => {
  const n = s.items.length, steps = s.items.map((it, k) => {
    const h = 1 + k * 0.85, x = (k - (n - 1) / 2) * 2.55;
    const top = k === n - 1;
    const block = new THREE.Mesh(new THREE.BoxGeometry(2.35, h, 2.35), new THREE.MeshStandardMaterial({ color: top ? 0xe8c350 : 0x2f4c9a, metalness: top ? 0.85 : 0.4, roughness: 0.3, emissive: top ? 0x6a4e08 : 0x0d1a3a, emissiveIntensity: 0.4 }));
    block.geometry.translate(0, h / 2, 0); block.position.set(x, -3, 0); g.add(block);
    const [lv, ...rest] = it.label.split(" · ");
    const card = cardMesh(rest[0] || lv, rest.slice(1).join(" · "), { w: 2.4, titleSize: 54, bodySize: 36, gold: top });
    const lvl = text3D(lv, 0.3, { font: "Inter", color: "#e8c350", size: 80, weight: "800" }, 1);
    g.add(card, lvl); return { block, card, lvl, x, h };
  });
  return { update(lt, dur) {
    const a = activeIndex(s.itemTimes, lt);
    steps.forEach((o, k) => { const ti = s.itemTimes[k], q = clamp((lt - ti) / 1.0);
      o.block.scale.y = 0.02 + 0.98 * eb(q); o.block.visible = q > 0;
      o.card.position.set(o.x, -3 + o.h + 0.25 + o.card.userData.h / 2 + (1 - eo(q)) * 1.5, 1.2); setOpacity(o.card, clamp((lt - ti - 0.3) / 0.5)); setHalo(o.card, k === a ? 1 : 0);
      o.lvl.position.set(o.x, -3 + o.h * eb(q) * 0 + 0.35, 1.35); setOpacity(o.lvl, clamp((lt - ti - 0.2) / 0.5)); });
    const tgt = a >= 0 ? steps[a] : steps[0];
    const p = new THREE.Vector3(tgt.x, -3 + tgt.h, 0), k2 = eio(clamp((lt - (s.itemTimes[Math.max(a, 0)] || 0)) / 1.2));
    camera.position.set(lerp(camera.position.x || 0, p.x * 0.6, 1), p.y * 0.5 + 1.5, 13.5); camera.lookAt(p.x * 0.7, p.y * 0.55, 0);
    return { floor: true }; } };
};
// numbered process along a glowing 3D path
T3.path = (g, s) => {
  const n = s.items.length, pts = s.items.map((_, k) => new THREE.Vector3((k - (n - 1) / 2) * 3.1, Math.sin(k * 0.9) * 0.7, -Math.cos(k * 0.55) * 1.5));
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 200, 0.05, 8), new THREE.MeshBasicMaterial({ color: 0xffd86b }));
  g.add(tube); tube.geometry.setDrawRange(0, 0);
  const nodes = s.items.map((it, k) => {
    const sph = new THREE.Mesh(new THREE.SphereGeometry(0.42, 32, 24), new THREE.MeshStandardMaterial({ color: 0xe8c350, metalness: 0.9, roughness: 0.2, emissive: 0x6a4e08, emissiveIntensity: 0.4 }));
    sph.position.copy(pts[k]); g.add(sph);
    const m = it.label.match(/^(\d+)\s*·?\s*(.*)$/);
    const card = cardMesh(m ? m[2] : it.label, "", { num: m ? m[1] : String(k + 1), w: 2.8, titleSize: 52 });
    card.position.copy(pts[k]).add(new THREE.Vector3(0, k % 2 ? 1.6 : -1.6, 0.4)); g.add(card);
    return { sph, card };
  });
  const total = tube.geometry.index.count;
  return { update(lt, dur) {
    const a = activeIndex(s.itemTimes, lt);
    const reach = a < 0 ? 0 : (a + clamp((lt - s.itemTimes[a]) / 0.8)) / Math.max(1, n - 1);
    tube.geometry.setDrawRange(0, Math.floor(total * clamp(reach)));
    nodes.forEach((o, k) => { const q = clamp((lt - s.itemTimes[k]) / 0.6); o.sph.scale.setScalar(eb(q) * (k === a ? 1.25 : 1)); o.sph.visible = q > 0;
      const home = pts[k].clone().add(new THREE.Vector3(0, k % 2 ? 1.6 : -1.6, 0.4)); enter(o.card, home, lt, s.itemTimes[k] + 0.15, new THREE.Vector3(0, k % 2 ? 2 : -2, -4), 0.5); setHalo(o.card, k === a ? 1 : 0); });
    const keys = [{ t: 0, p: pts[0].clone() }, ...s.itemTimes.map((t, k) => ({ t, p: pts[k].clone() }))];
    lookSmooth(null, lt, keys, 8.5, 0.8);
    return { floor: false }; } };
};
// cards on an arc (≤6) or a grid (7+), the explained card glows and the camera turns to it
T3.arc = T3.grid = (g, s) => {
  const n = s.items.length, grid = n >= 7, cols = grid ? (n > 8 ? 5 : 4) : n;
  const cw = grid ? 3.0 : n > 4 ? 3.2 : 3.6;
  const cards = s.items.map((it, k) => {
    const [t1, ...r] = it.label.split(" · "); const card = cardMesh(t1, r.join(" · "), { num: grid ? String(k + 1).padStart(2, "0") : "", w: cw, titleSize: grid ? 48 : 58, bodySize: 36 });
    let home;
    if (grid) { const row = Math.floor(k / cols), col = k % cols, rows = Math.ceil(n / cols); home = new THREE.Vector3((col - (cols - 1) / 2) * (cw + 0.35), ((rows - 1) / 2 - row) * 2.0, 0); }
    else { const a = (k - (n - 1) / 2) * 0.33; home = new THREE.Vector3(Math.sin(a) * 9, (k % 2 ? -0.35 : 0.35), 9 - Math.cos(a) * 9); card.rotation.y = -a; card.userData.ry = -a; }
    card.userData.home = home; g.add(card); return card;
  });
  return { update(lt, dur) {
    const a = activeIndex(s.itemTimes, lt);
    cards.forEach((c, k) => { enter(c, c.userData.home, lt, s.itemTimes[k], new THREE.Vector3(0, -2, -12), 0.8); if (c.userData.ry !== undefined && lt > s.itemTimes[k] + 0.9) c.rotation.y = c.userData.ry;
      setHalo(c, k === a ? clamp((lt - s.itemTimes[k] - 0.3) / 0.4) : 0); const sc = k === a ? 1.06 : 1; c.scale.setScalar(sc); });
    const keys = [{ t: 0, p: new THREE.Vector3(0, 0, 0) }, ...s.itemTimes.map((t, k) => ({ t, p: cards[k].userData.home.clone() }))];
    lookSmooth(null, lt, keys, grid ? 10.5 : 9, 0.4);
    return { floor: false }; } };
};
// two sides: rows fly in from left and right and meet at a glowing divider
T3.compare = (g, s) => {
  const rows = s.items.map((it, k) => { const [l, r] = it.label.split("↔").map((x) => x.trim());
    const L = cardMesh(l, "", { w: 5.2, titleSize: 50 }), R = cardMesh(r || "", "", { w: 5.2, titleSize: 50, gold: true });
    g.add(L, R); return { L, R }; });
  const blade = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1, 0.05), new THREE.MeshBasicMaterial({ color: 0xfff0c0 })); g.add(blade);
  const H = s.items.length;
  return { update(lt, dur) {
    const a = activeIndex(s.itemTimes, lt);
    blade.scale.y = 0.01 + eo(clamp(lt / 1)) * (H * 1.35 + 1);
    rows.forEach((o, k) => { const y = (H - 1) / 2 * 1.3 - k * 1.3, ti = s.itemTimes[k];
      enter(o.L, new THREE.Vector3(-2.9, y, 0), lt, ti, new THREE.Vector3(-9, 0, -4), -0.6); enter(o.R, new THREE.Vector3(2.9, y, 0), lt, ti + 0.25, new THREE.Vector3(9, 0, -4), 0.6);
      setHalo(o.L, k === a ? 0.7 : 0); setHalo(o.R, k === a ? 1 : 0); });
    camera.position.set(Math.sin(lt * 0.1) * 1.5, 0.3, Math.max(11, H * 1.6 + 4)); camera.lookAt(0, 0, 0);
    return { floor: false }; } };
};
// Egypt lens: a big glass panel – what we see, then what leaders can do
T3.egypt = (g, s) => {
  const head = text3D("EGYPT & MENA LENS", 0.42, { font: "Inter", color: "#e8c350", size: 90, weight: "800" }, 1); head.position.set(0, 3.15, 0); g.add(head);
  const objs = [];
  if (s.panel) {
    const tag = cardMesh(s.panel.tag, "", { w: 4.2, titleSize: 62, gold: true }); tag.position.set(0, 2.15, 0.2); g.add(tag); objs.push(tag);
    const see = cardMesh("What we see", s.panel.see, { w: 8.6, titleSize: 44, bodySize: 44 }); see.position.set(0, 0.35, 0); g.add(see); objs.push(see);
    const doo = cardMesh("What leaders can do", s.panel.do, { w: 8.6, titleSize: 44, bodySize: 44, gold: true }); doo.position.set(0, -1.95, 0.2); g.add(doo); objs.push(doo);
    s.doAt = s.doAt || 0;
  } else { const t = text3D(s.phrases.filter((p) => p !== "EGYPT & MENA LENS")[0] || "Egypt", 1, { color: "#ffffff" }, 4); t.position.set(0, 0, 0); g.add(t); objs.push(t); }
  const homes = objs.map((o) => o.position.clone());
  return { update(lt, dur) {
    setOpacity(head, clamp((lt - 0.1) / 0.5));
    objs.forEach((o, k) => enter(o, homes[k], lt, k === 2 ? s.doAt : 0.3 + k * 0.35, new THREE.Vector3(0, -1, -8), 0.4));
    if (objs[2]) { setHalo(objs[1], lt < s.doAt ? 1 : 0); setHalo(objs[2], lt >= s.doAt ? 1 : 0); }
    const focusY = objs[2] && lt >= s.doAt + 0.5 ? -1.2 : 0.6;
    camera.position.set(Math.sin(lt * 0.1) * 1.2, focusY * 0.4 + 0.3, lerp(10.5, 9.4, eio(clamp(lt / dur)))); camera.lookAt(0, focusY * 0.5, 0);
    return { floor: false }; } };
};
// two lists that fill in, for value flowing both ways
T3.twolist = (g, s) => {
  const [a, b] = s.phrases; const mk = (str, x, gold) => { const its = str.split(" · ");
    return its.map((t, k) => { const c = cardMesh(t, "", { w: 4.2, titleSize: 50, gold }); c.userData.home = new THREE.Vector3(x, 2.4 - k * 1.0, 0); g.add(c); return c; }); };
  const L = mk(a, -2.6, false), R = mk(b, 2.6, true);
  const hl = text3D("Leader → New leaders", 0.4, { font: "Inter", color: "#c9d3ea", size: 80, weight: "700" }, 1), hr = text3D("New leaders → Leader", 0.4, { font: "Inter", color: "#e8c350", size: 80, weight: "700" }, 1);
  hl.position.set(-2.6, 3.5, 0); hr.position.set(2.6, 3.5, 0); g.add(hl, hr);
  return { update(lt, dur) {
    const mid = dur * 0.48;
    setOpacity(hl, clamp((lt - 0.2) / 0.5)); setOpacity(hr, clamp((lt - mid) / 0.5));
    L.forEach((c, k) => enter(c, c.userData.home, lt, 0.5 + k * (mid - 0.8) / L.length, new THREE.Vector3(-6, 0, -4), -0.5));
    R.forEach((c, k) => enter(c, c.userData.home, lt, mid + 0.3 + k * (dur - mid - 1.2) / R.length, new THREE.Vector3(6, 0, -4), 0.5));
    camera.position.set(Math.sin(lt * 0.1) * 1.5, 0.4, 11.5); camera.lookAt(0, 0, 0);
    return { floor: false }; } };
};
T3.gate = (g, s) => chapterGate(g, s.num, s.title, s.big);
