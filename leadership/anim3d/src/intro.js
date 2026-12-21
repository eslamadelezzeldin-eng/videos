// Real-3D first minute of the academic video (Three.js), rendered frame by frame via window.setTime(t).
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { Reflector } from "three/examples/jsm/objects/Reflector.js";

const W = 1920, H = 1080;
const ST = window.SCENE_STARTS, TOTAL = window.TOTAL;
const clamp = (x) => Math.max(0, Math.min(1, x));
const eo = (x) => 1 - Math.pow(1 - x, 3);
const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const eb = (x) => { const c = 1.70158, c3 = c + 1; return 1 + c3 * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, k) => a + (b - a) * k;
let seed = 11; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

const GOLD = 0xe8c350, GOLD2 = 0xffd86b, NAVY = 0x0b1430;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
// lighter navy backdrop: a soft radial gradient instead of near-black
scene.background = (() => { const c = document.createElement("canvas"); c.width = 1920; c.height = 1080; const g = c.getContext("2d");
  const BG = window.BG || ["#2c4682", "#1b2f5e", "#111f42", 0x26407a];
  const gr = g.createRadialGradient(960, 420, 80, 960, 540, 1150); gr.addColorStop(0, BG[0]); gr.addColorStop(0.55, BG[1]); gr.addColorStop(1, BG[2]);
  g.fillStyle = gr; g.fillRect(0, 0, 1920, 1080); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
scene.fog = new THREE.FogExp2((window.BG || [0, 0, 0, 0x26407a])[3], 0.05);
const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 400);
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.55, 0.4, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass());

scene.add(new THREE.AmbientLight(0x3a4a7a, 0.6));
const key = new THREE.SpotLight(0xffe2a0, 150, 60, 0.5, 0.6, 1.4); key.position.set(4, 14, 8); scene.add(key, key.target);
const rim = new THREE.PointLight(0x4a7dff, 60, 40); rim.position.set(-8, 4, -6); scene.add(rim);

// ── helpers
function textTexture(str, { size = 140, color = "#ffffff", font = "Caladea", weight = "700", italic = false, glow = 0, pad = 40 } = {}) {
  const c = document.createElement("canvas"), g = c.getContext("2d");
  const f = `${italic ? "italic " : ""}${weight} ${size}px ${font}`;
  g.font = f; const w = Math.ceil(g.measureText(str).width) + pad * 2, h = Math.ceil(size * 1.35) + pad * 2;
  c.width = w; c.height = h; g.font = f; g.textBaseline = "middle"; g.fillStyle = color;
  if (glow) { g.shadowColor = color; g.shadowBlur = glow; }
  g.fillText(str, pad, h / 2);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return { t, aspect: w / h };
}
// a word/line of text with a few stacked layers behind it, so it has real thickness when the camera moves
function text3D(str, height, opts = {}, depth = 6) {
  const grp = new THREE.Group();
  const front = textTexture(str, opts);
  const back = textTexture(str, { ...opts, color: opts.edge || "#6b5410", glow: 0 });
  const geo = new THREE.PlaneGeometry(height * front.aspect, height);
  for (let k = depth; k >= 0; k--) {
    const m = new THREE.MeshBasicMaterial({ map: k ? back.t : front.t, transparent: true, depthWrite: false, toneMapped: !opts.bright });
    // highlighted words are pushed above 1.0 so only they bloom; plain text stays crisp
    if (!k) m.color.setScalar(opts.bright ? 1.25 : 0.86);
    const mesh = new THREE.Mesh(geo, m); mesh.position.z = -k * 0.012 * height; grp.add(mesh);
  }
  grp.userData.width = height * front.aspect;
  return grp;
}
function setOpacity(obj, o) { obj.traverse((m) => { if (m.material) { m.material.transparent = true; m.material.opacity = o; } }); obj.visible = o > 0.003; }
const dotTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d");
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,240,190,1)"); gr.addColorStop(0.35, "rgba(232,195,80,.8)"); gr.addColorStop(1, "rgba(232,195,80,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();

// ── ambient gold dust everywhere
const dustN = 2500, dustPos = new Float32Array(dustN * 3), dustBase = [];
for (let i = 0; i < dustN; i++) { const p = [(rnd() - 0.5) * 80, (rnd() - 0.5) * 40, (rnd() - 0.5) * 80]; dustBase.push(p); }
const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute("position", new THREE.BufferAttribute(dustPos, 3));
const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ size: 0.11, map: dotTex, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending, color: GOLD }));
scene.add(dust);

// ── reflective floor (shots with objects standing on it)
const floor = new Reflector(new THREE.PlaneGeometry(200, 200), { textureWidth: W / 2, textureHeight: H / 2, color: 0x3a4f86 });
floor.rotation.x = -Math.PI / 2; floor.position.y = -3; scene.add(floor);
const floorTint = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshBasicMaterial({ color: 0x1b2f5e, transparent: true, opacity: 0.72 }));
floorTint.rotation.x = -Math.PI / 2; floorTint.position.y = -2.99; scene.add(floorTint);

const shots = [];
const shot = (build) => { const g = new THREE.Group(); scene.add(g); const s = build(g) || {}; s.g = g; shots.push(s); return s; };

// ── 0: a seed of light bursts into a 3D network of influence
shot((g) => {
  const nodes = [];
  for (let i = 0; i < 150; i++) { const r = 2 + rnd() * 16, a = rnd() * Math.PI * 2, b = (rnd() - 0.5) * 1.6; nodes.push(new THREE.Vector3(Math.cos(a) * r, Math.sin(b) * r * 0.55, Math.sin(a) * r)); }
  const spheres = new THREE.InstancedMesh(new THREE.SphereGeometry(0.12, 16, 12), new THREE.MeshBasicMaterial({ color: 0xc9a227 }), nodes.length);
  g.add(spheres);
  const segs = []; nodes.forEach((a, i) => nodes.forEach((b, j) => { if (j > i && a.distanceTo(b) < 4.2) segs.push([i, j]); }));
  const lp = new Float32Array(segs.length * 6), lineGeo = new THREE.BufferGeometry(); lineGeo.setAttribute("position", new THREE.BufferAttribute(lp, 3));
  const lines = new THREE.LineSegments(lineGeo, new THREE.LineBasicMaterial({ color: GOLD, transparent: true, opacity: 0.32, blending: THREE.AdditiveBlending, depthWrite: false }));
  g.add(lines);
  const seedLine = new THREE.Mesh(new THREE.BoxGeometry(1, 0.04, 0.04), new THREE.MeshBasicMaterial({ color: 0xfff0c0 })); g.add(seedLine);
  const m4 = new THREE.Matrix4();
  return {
    update(lt) {
      const grow = eo(clamp((lt - 0.3) / 1.6)); seedLine.scale.x = 0.01 + grow * 14; seedLine.visible = lt < 2.6;
      seedLine.material.opacity = 1 - clamp((lt - 2) / 0.6); seedLine.material.transparent = true;
      const reach = Math.max(0, lt - 1.9) * 4.2;
      nodes.forEach((n, i) => { const p = clamp((reach - n.length()) / 1.2), s = eb(p); m4.makeScale(s, s, s).setPosition(n); spheres.setMatrixAt(i, m4); });
      spheres.instanceMatrix.needsUpdate = true;
      segs.forEach(([i, j], k) => { const a = nodes[i], b = nodes[j], p = clamp((reach - Math.min(a.length(), b.length())) / 1.5), e = b.clone().sub(a).multiplyScalar(p).add(a);
        lp.set([a.x, a.y, a.z, e.x, e.y, e.z], k * 6); });
      lineGeo.attributes.position.needsUpdate = true;
      const back = eio(clamp((lt - 1.8) / 8));
      camera.position.set(Math.sin(lt * 0.08) * lerp(3, 26, back), lerp(0.5, 6, back), Math.cos(lt * 0.08) * lerp(3, 26, back));
      camera.lookAt(0, 0, 0);
      return { floor: false };
    },
  };
});

// ── 1: two books turning in space above a mirror floor
shot((g) => {
  const coverTex = (title, year) => { const c = document.createElement("canvas"); c.width = 600; c.height = 800; const x = c.getContext("2d");
    const gr = x.createLinearGradient(0, 0, 600, 800); gr.addColorStop(0, "#22366a"); gr.addColorStop(1, "#0b1430"); x.fillStyle = gr; x.fillRect(0, 0, 600, 800);
    x.strokeStyle = "#e8c350"; x.lineWidth = 10; x.strokeRect(24, 24, 552, 752);
    x.fillStyle = "#e8c350"; x.font = "700 30px Inter"; x.fillText("JOHN C. MAXWELL", 60, 110);
    x.fillStyle = "#fff"; x.font = "700 72px Caladea"; title.split("|").forEach((l, k) => x.fillText(l, 60, 250 + k * 84));
    x.fillStyle = "#ffd86b"; x.font = "700 110px Caladea"; x.fillText(year, 60, 700);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  const book = (title, year) => {
    const mats = [new THREE.MeshStandardMaterial({ color: 0xf2ead2, roughness: 0.9 }), new THREE.MeshStandardMaterial({ color: 0xc9a227, metalness: 0.8, roughness: 0.3 }),
      new THREE.MeshStandardMaterial({ color: 0xf2ead2 }), new THREE.MeshStandardMaterial({ color: 0xf2ead2 }),
      new THREE.MeshStandardMaterial({ map: coverTex(title, year), roughness: 0.35, metalness: 0.2, emissive: 0x111a33, emissiveIntensity: 0.4 }),
      new THREE.MeshStandardMaterial({ color: 0x0e1a36, roughness: 0.4 })];
    const m = new THREE.Mesh(new THREE.BoxGeometry(3, 4, 0.55), mats); g.add(m); return m;
  };
  const b1 = book("Developing|the Leader|Within You", "1993"), b2 = book("Developing|the Leaders|Around You", "1995");
  const sweep = new THREE.PointLight(0xfff0c0, 35, 12); g.add(sweep);
  return {
    update(lt, dur) {
      const rise1 = eo(clamp(lt / 1.4)), rise2 = eo(clamp((lt - 0.5) / 1.4));
      b1.position.set(-2.2, lerp(-8, 0.3, rise1) + Math.sin(lt * 1.1) * 0.15, 0); b2.position.set(2.2, lerp(-8, 0.3, rise2) + Math.cos(lt * 1.1) * 0.15, 0);
      b1.rotation.set(0.12, -0.55 + lt * 0.09, 0.04); b2.rotation.set(0.12, 0.55 - lt * 0.09, -0.04);
      sweep.position.set(lerp(-8, 8, ((lt * 0.35) % 1)), 2, 3);
      camera.position.set(Math.sin(lt * 0.07) * 2, 1.2, lerp(11.5, 9.5, eio(clamp(lt / dur)))); camera.lookAt(0, 0.4, 0);
      return { floor: false };
    },
  };
});

// ── 2: pages fly in a spiral, then ten pillars of light rise in an arc
shot((g) => {
  const pages = [];
  for (let i = 0; i < 40; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.8), new THREE.MeshStandardMaterial({ color: 0xf5f1e6, side: THREE.DoubleSide, emissive: 0x332200, emissiveIntensity: 0.3 })); g.add(p); pages.push(p); }
  const pillars = [];
  for (let i = 0; i < 10; i++) {
    const a = -0.95 + (i / 9) * 1.9, r = 9;
    const h = 3.2 + (i % 5) * 0.55;
    const mat = new THREE.MeshStandardMaterial({ color: i < 5 ? 0xe8c350 : 0xffd86b, emissive: i < 5 ? 0x8a6a10 : 0xb08418, emissiveIntensity: 0.22, metalness: 0.7, roughness: 0.3 });
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.9, h, 0.9), mat); p.geometry.translate(0, h / 2, 0);
    p.position.set(Math.sin(a) * r, -3, -Math.cos(a) * r + 4); p.rotation.y = -a;
    const label = text3D(String(i + 1).padStart(2, "0"), 0.9, { color: "#ffffff", glow: 0 }, 3); label.position.set(0, h + 0.8, 0.5); p.add(label);
    g.add(p); pillars.push(p);
  }
  const cap = text3D("DEFINE  ·  ANALYZE  ·  APPLY", 0.6, { font: "Inter", color: "#e8c350", size: 90, weight: "800" }, 2); cap.position.set(0, -0.9, 6.5); g.add(cap);
  return {
    update(lt, dur) {
      pages.forEach((p, k) => { const q = clamp((lt - k * 0.03) / 2.2), e = eio(q), ang = k * 0.7 + lt * 1.4, r = lerp(0.5, 7, e);
        p.position.set(Math.cos(ang) * r, lerp(0, 3, e) + Math.sin(k) * 0.5, Math.sin(ang) * r); p.rotation.set(lt * 2 + k, lt * 1.5 + k * 0.3, 0);
        setOpacity(p, clamp(lt / 0.3) * (1 - clamp((lt - 2.4) / 0.6))); });
      pillars.forEach((p, k) => { const q = clamp((lt - 2.3 - k * 0.2) / 1.0); p.scale.y = 0.02 + 0.98 * eb(q); p.visible = q > 0; });
      setOpacity(cap, clamp((lt - 4.5) / 0.8));
      const k = eio(clamp((lt - 2) / (dur - 2)));
      camera.position.set(lerp(-6, 6, k), lerp(1.5, 2.6, k), 13); camera.lookAt(lerp(-2, 2, k), 0.5, -2);
      return { floor: false };
    },
  };
});

// ── 3: the key sentence flies in word by word, "learned." ignites
shot((g) => {
  const words = "Leadership is not only born. It can be learned.".split(" ");
  const rows = [words.slice(0, 5), words.slice(5)], objs = [];
  rows.forEach((row, r) => {
    const items = row.map((w) => text3D(w, 1.25, w === "learned." ? { color: "#ffd86b", bright: true, glow: 8, edge: "#7a5a00" } : { color: "#ffffff" }));
    const total = items.reduce((s, o) => s + o.userData.width * 0.86 + 0.25, 0) - 0.25;
    let x = -total / 2;
    items.forEach((o) => { const w = o.userData.width * 0.86; o.userData.home = new THREE.Vector3(x + w / 2, r ? -0.95 : 0.95, 0); x += w + 0.25; g.add(o); objs.push(o); });
  });
  const burstN = 600, bp = new Float32Array(burstN * 3), bdir = [];
  for (let i = 0; i < burstN; i++) bdir.push(new THREE.Vector3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize().multiplyScalar(2 + rnd() * 7));
  const bg = new THREE.BufferGeometry(); bg.setAttribute("position", new THREE.BufferAttribute(bp, 3));
  const burst = new THREE.Points(bg, new THREE.PointsMaterial({ size: 0.1, map: dotTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: GOLD })); g.add(burst);
  return {
    update(lt, dur) {
      objs.forEach((o, k) => { const ti = 0.3 + k * 0.32 + (k === objs.length - 1 ? 0.4 : 0), q = clamp((lt - ti) / 0.9), e = eo(q);
        o.position.copy(o.userData.home).add(new THREE.Vector3(0, 0, -(1 - e) * 30)); o.rotation.set((1 - e) * 1.4, (1 - e) * -0.6, 0); setOpacity(o, clamp((lt - ti) / 0.4)); });
      const bt = lt - (0.3 + (objs.length - 1) * 0.32 + 0.4 + 0.6), last = objs[objs.length - 1].userData.home;
      for (let i = 0; i < burstN; i++) { const e = eo(clamp(bt / 2.2)); const p = bdir[i].clone().multiplyScalar(e).add(last); bp.set([p.x, p.y, p.z], i * 3); }
      bg.attributes.position.needsUpdate = true; burst.material.opacity = bt > 0 ? 0.6 - clamp((bt - 0.8) / 1.8) : 0;
      camera.position.set(Math.sin(lt * 0.12) * 3.5, 0.6 + Math.sin(lt * 0.2) * 0.4, lerp(12, 10.5, eio(clamp(lt / dur)))); camera.lookAt(0, 0, 0);
      return { floor: false };
    },
  };
});

// ── 4: a blade of light splits the world: one sphere on the left, spheres dividing on the right
shot((g) => {
  const blade = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1, 0.06), new THREE.MeshBasicMaterial({ color: 0xfff0c0 })); g.add(blade);
  const gold = () => new THREE.MeshStandardMaterial({ color: 0xe8c350, metalness: 0.95, roughness: 0.18, emissive: 0x7a5a00, emissiveIntensity: 0.2 });
  const one = new THREE.Mesh(new THREE.SphereGeometry(0.9, 48, 32), gold()); one.position.set(-4.2, 0, 0); g.add(one);
  const many = Array.from({ length: 8 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.55, 40, 28), gold()); g.add(m); return m; });
  const l1 = text3D("PART 1", 0.5, { font: "Inter", color: "#e8c350", size: 80 }, 1), t1 = text3D("Lead Yourself", 1.05, { color: "#ffffff" });
  const l2 = text3D("PART 2", 0.5, { font: "Inter", color: "#e8c350", size: 80 }, 1), t2 = text3D("Lead Others", 1.05, { color: "#ffffff" });
  l1.position.set(-4.2, 3.4, 0); t1.position.set(-4.2, 2.45, 0); l2.position.set(4.2, 3.4, 0); t2.position.set(4.2, 2.45, 0); g.add(l1, t1, l2, t2);
  // division tree: generation k has 2^k spheres
  const layout = (n) => Array.from({ length: n }, (_, i) => { const cols = Math.min(n, 4), row = Math.floor(i / 4), col = i % 4;
    return new THREE.Vector3(4.2 + (col - (cols - 1) / 2) * 1.35, n > 4 ? 0.6 - row * 1.35 : 0, 0); });
  return {
    update(lt, dur) {
      blade.scale.y = 0.01 + eo(clamp(lt / 1)) * 16;
      one.scale.setScalar(eb(clamp((lt - 0.8) / 0.7))); one.rotation.y = lt;
      [l1, t1].forEach((o) => setOpacity(o, clamp((lt - 0.6) / 0.6))); [l2, t2].forEach((o) => setOpacity(o, clamp((lt - 2.6) / 0.6)));
      const gen = Math.min(3, Math.max(0, Math.floor((lt - 3) / 1.1))), split = clamp(((lt - 3) % 1.1) / 0.6);
      const prev = layout(Math.max(1, 2 ** (gen - 1))), cur = layout(2 ** gen);
      many.forEach((m, i) => { const on = lt > 3 && i < 2 ** gen; m.visible = on; if (!on) return;
        const from = gen === 0 ? cur[0] : prev[Math.floor(i / 2)]; m.position.lerpVectors(from, cur[i], gen === 0 ? 1 : eio(split));
        m.scale.setScalar(gen === 0 ? eb(clamp((lt - 3) / 0.6)) : 1); m.rotation.y = lt + i; });
      camera.position.set(Math.sin(lt * 0.1) * 1.5, 0.8, 13); camera.lookAt(0, 0.6, 0);
      return { floor: false };
    },
  };
});

// ── chapter gate: the camera flies through a turning ring of light onto the chapter number
function chapterGate(g, num, title, big = false) {
  const goldM = () => new THREE.MeshStandardMaterial({ color: 0xe8c350, metalness: 0.95, roughness: 0.2, emissive: 0x6a4e08, emissiveIntensity: 0.35 });
  const R = big ? 4.2 : 3.2;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R, 0.14, 24, 160), goldM()); g.add(ring);
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(R * 0.86, 0.05, 16, 160), goldM()); g.add(ring2);
  const ticks = new THREE.Group();
  for (let i = 0; i < 24; i++) { const t = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.5, 0.08), goldM()); const a = (i / 24) * Math.PI * 2; t.position.set(Math.cos(a) * R * 1.12, Math.sin(a) * R * 1.12, 0); t.rotation.z = a + Math.PI / 2; ticks.add(t); }
  g.add(ticks);
  // streaks rushing past the camera
  const N = 700, sp = new Float32Array(N * 3), base = [];
  for (let i = 0; i < N; i++) { const a = rnd() * Math.PI * 2, r = 1.5 + rnd() * 9; base.push([Math.cos(a) * r, Math.sin(a) * r, -rnd() * 60 + 20]); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.BufferAttribute(sp, 3));
  const streaks = new THREE.Points(sg, new THREE.PointsMaterial({ size: 0.09, map: dotTex, transparent: true, opacity: 0.7, depthWrite: false, blending: THREE.AdditiveBlending, color: GOLD })); g.add(streaks);
  const n = text3D(num, big ? 3.2 : 2.8, { color: "#e8c350", bright: true, glow: 4, edge: "#6b5410" }, 10); n.position.set(0, 0.5, -14); g.add(n);
  const tl = text3D(title, 0.62, { font: "Inter", color: "#ffffff", size: 90, weight: "800" }, 1); tl.position.set(0, -1.15, -14); g.add(tl);
  const sweep = new THREE.PointLight(0xfff0c0, 40, 8); g.add(sweep);
  return {
    update(lt, dur) {
      // fly-through: fast in, gentle landing in front of the number
      const fly = eio(clamp(lt / 1.7));
      camera.position.set(Math.sin(lt * 0.6) * 0.4, 0.2, lerp(16, -5.5, fly)); camera.lookAt(0, 0, -14);
      ring.rotation.z = lt * 0.9; ring2.rotation.z = -lt * 1.4; ticks.rotation.z = lt * 0.35;
      const rs = eb(clamp(lt / 0.6)); ring.scale.setScalar(rs); ring2.scale.setScalar(rs); ticks.scale.setScalar(rs);
      for (let i = 0; i < N; i++) { const b = base[i]; let z = b[2] + lt * 26; z = ((z + 40) % 60) - 40; sp.set([b[0], b[1], z], i * 3); }
      sg.attributes.position.needsUpdate = true; streaks.material.opacity = 0.7 * (1 - clamp((lt - 1.6) / 0.6));
      const np = clamp((lt - 1.2) / 0.7); setOpacity(n, np); n.rotation.y = (1 - eo(np)) * -1.2; n.scale.setScalar(0.7 + 0.3 * eb(np));
      setOpacity(tl, clamp((lt - 1.9) / 0.5)); tl.position.y = -1.15 - (1 - eo(clamp((lt - 1.9) / 0.5))) * 0.5;
      sweep.position.set(lerp(-6, 6, clamp((lt - 1.6) / 1.2)), 1.5, -11);
      return { floor: false };
    },
  };
}
shot((g) => chapterGate(g, "01", "LEADERSHIP = INFLUENCE"));

// ── 5: an empty chair under a spotlight dissolves into the network of influence
shot((g) => {
  const metal = new THREE.MeshStandardMaterial({ color: 0xc9cfdd, metalness: 0.85, roughness: 0.25 });
  const chair = new THREE.Group();
  const box = (w, h, d, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), metal.clone()); m.position.set(x, y, z); chair.add(m); };
  box(2.2, 0.2, 2.0, 0, 0, 0); [[-0.95, -0.85], [0.95, -0.85], [-0.95, 0.85], [0.95, 0.85]].forEach(([x, z]) => box(0.16, 1.9, 0.16, x, -1.05, z));
  box(2.2, 2.4, 0.18, 0, 1.3, -0.92);
  chair.position.set(3.2, -0.6, 0); chair.rotation.y = -0.5; g.add(chair);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(3.4, 11, 48, 1, true), new THREE.MeshBasicMaterial({ color: 0xffe7a0, transparent: true, opacity: 0.08, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  cone.position.set(3.2, 3.2, 0); g.add(cone);
  const tag = text3D("TITLE", 0.6, { font: "Inter", color: "#c9cfdd", size: 90 }, 1); tag.position.set(3.2, -2.5, 1.5); g.add(tag);
  const num = text3D("01", 2.6, { color: "#e8c350", glow: 4, bright: true }); num.position.set(-5.2, 2.2, -1); g.add(num);
  const sub = text3D("LEADERSHIP = INFLUENCE", 0.62, { font: "Inter", color: "#ffffff", size: 90, weight: "800" }, 1); sub.position.set(-4.3, 0.55, -1); g.add(sub);
  // particles that leave the chair and settle into a network
  const N = 900, pp = new Float32Array(N * 3), from = [], to = [];
  for (let i = 0; i < N; i++) { from.push(new THREE.Vector3(3.2 + (rnd() - 0.5) * 2.2, -0.6 + (rnd() - 0.3) * 3, (rnd() - 0.5) * 2));
    const r = 2 + rnd() * 9, a = rnd() * Math.PI * 2; to.push(new THREE.Vector3(Math.cos(a) * r, (rnd() - 0.5) * 6, Math.sin(a) * r * 0.6 - 2)); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.BufferAttribute(pp, 3));
  const parts = new THREE.Points(pg, new THREE.PointsMaterial({ size: 0.1, map: dotTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: GOLD })); g.add(parts);
  const infl = text3D("INFLUENCE", 1.9, { color: "#ffe7a0", glow: 6, bright: true, edge: "#8a6a10" }); infl.position.set(0, 0, 1.5); g.add(infl);
  return {
    update(lt, dur) {
      const fade = clamp((lt - 4.2) / 1.2);
      setOpacity(num, clamp((lt - 0.2) / 0.6) * (1 - clamp((lt - 5.2) / 0.8))); setOpacity(sub, clamp((lt - 0.5) / 0.6) * (1 - clamp((lt - 5.2) / 0.8)));
      cone.material.opacity = 0.08 * clamp((lt - 0.6) / 0.8) * (1 - fade);
      chair.traverse((m) => { if (m.material) { m.material.transparent = true; m.material.opacity = clamp((lt - 0.9) / 0.8) * (1 - fade); } });
      setOpacity(tag, clamp((lt - 1.6) / 0.6) * (1 - fade));
      const q = eio(clamp((lt - 4.3) / 2.6));
      for (let i = 0; i < N; i++) { const p = from[i].clone().lerp(to[i], q); bp(i, p); }
      function bp(i, p) { pp.set([p.x, p.y, p.z], i * 3); }
      pg.attributes.position.needsUpdate = true; parts.material.opacity = 0.6 * clamp((lt - 4.2) / 0.4);
      const ip = clamp((lt - 5.6) / 1.0); setOpacity(infl, ip); infl.scale.setScalar(0.6 + 0.4 * eb(ip)); infl.position.z = 1.5 + (1 - eo(ip)) * -8;
      camera.position.set(lerp(0, -1.5, eio(clamp(lt / dur))), 0.8, lerp(13, 11, eio(clamp(lt / dur)))); camera.lookAt(0, 0.3, 0);
      return { floor: lt < 5 };
    },
  };
});

// ── 6: the equation builds in 3D
shot((g) => {
  const mk = (s, c, b) => text3D(s, 1.1, { color: c, bright: b, glow: b ? 12 : 0, font: s === "→" ? "Inter" : "Caladea" });
  const r1 = [mk("Title", "#8b93ab"), mk("→", "#e8c350", true), mk("Position", "#8b93ab")];
  const r2 = [mk("Influence", "#ffd86b", true), mk("→", "#e8c350", true), mk("Followers", "#ffd86b", true)];
  [[r1, 1.2], [r2, -1.2]].forEach(([row, y]) => { let x = -5.2; row.forEach((o, k) => { o.userData.home = new THREE.Vector3([-4.3, 0, 4.3][k], y, 0); g.add(o); }); });
  const all = [...r1, ...r2], times = [0.3, 0.9, 1.3, 3.2, 3.8, 4.2];
  return {
    update(lt) {
      all.forEach((o, k) => { const q = clamp((lt - times[k]) / 0.8), e = eo(q); o.position.copy(o.userData.home).add(new THREE.Vector3((1 - e) * (k % 3 === 0 ? -8 : k % 3 === 2 ? 8 : 0), 0, (1 - e) * -6));
        o.rotation.y = (1 - e) * (k % 3 === 0 ? 1 : -1); setOpacity(o, clamp((lt - times[k]) / 0.4)); });
      camera.position.set(Math.sin(lt * 0.15) * 2, 0.4, 12); camera.lookAt(0, 0, 0);
      return { floor: false };
    },
  };
});

const tmpV = new THREE.Vector3();
window.setTime = function (t) {
  let floorOn = false;
  shots.forEach((s, k) => {
    const start = ST[k], end = k + 1 < shots.length ? ST[k + 1] : TOTAL, lt = t - start, dur = end - start;
    const on = lt >= 0 && lt < dur; s.g.visible = on;
    if (on) { const r = s.update(lt, dur); floorOn = r.floor;
      // blur-whip between shots via a quick camera push + exposure dip
      const tin = 1 - eo(clamp(lt / 0.5)), tout = 1 - clamp((dur - lt) / 0.3);
      camera.getWorldDirection(tmpV); camera.position.addScaledVector(tmpV, -(tin * 4 + tout * -3));
      renderer.toneMappingExposure = 1.05 * (1 - 0.85 * Math.max(tin, tout));
    }
  });
  floor.visible = floorTint.visible = floorOn;
  for (let i = 0; i < dustN; i++) { const b = dustBase[i]; dustPos.set([b[0] + Math.sin(t * 0.2 + i) * 0.6, ((b[1] + t * (0.2 + (i % 7) * 0.05) + 20) % 40) - 20, b[2]], i * 3); }
  dustGeo.attributes.position.needsUpdate = true;
  composer.render();
};
window.setTime(0);
