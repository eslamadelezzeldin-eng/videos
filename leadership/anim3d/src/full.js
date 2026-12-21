// Real-3D first minute of the academic video (Three.js), rendered frame by frame via window.setTime(t).
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { Reflector } from "three/examples/jsm/objects/Reflector.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { SVGLoader } from "three/examples/jsm/loaders/SVGLoader.js";

const W = 1920, H = 1080;
const TOTAL = window.TOTAL;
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
// soft studio reflections so the gold reads as real metal
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;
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

// intro set pieces are registered here and placed on the timeline by window.SHOTS
const SET = [];
const shot = (build) => SET.push(build);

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
  const sweep = new THREE.PointLight(0xfff0c0, 9, 12); g.add(sweep);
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
SET.push((g) => chapterGate(g, "01", "LEADERSHIP = INFLUENCE"));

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
  const hw = w + 0.13, hh = ch / PX + 0.13, hr = 0.2, hs = new THREE.Shape(); // rounded gold border
  hs.moveTo(-hw / 2 + hr, -hh / 2); hs.lineTo(hw / 2 - hr, -hh / 2); hs.quadraticCurveTo(hw / 2, -hh / 2, hw / 2, -hh / 2 + hr); hs.lineTo(hw / 2, hh / 2 - hr); hs.quadraticCurveTo(hw / 2, hh / 2, hw / 2 - hr, hh / 2);
  hs.lineTo(-hw / 2 + hr, hh / 2); hs.quadraticCurveTo(-hw / 2, hh / 2, -hw / 2, hh / 2 - hr); hs.lineTo(-hw / 2, -hh / 2 + hr); hs.quadraticCurveTo(-hw / 2, -hh / 2, -hw / 2 + hr, -hh / 2);
  const halo = new THREE.Mesh(new THREE.ShapeGeometry(hs, 12), new THREE.MeshBasicMaterial({ color: gold ? 0xfff0c0 : 0xe8c350, transparent: true, opacity: 0, depthWrite: false }));
  halo.position.z = -0.012; halo.renderOrder = -1; grp.add(halo);
  const back = new THREE.Mesh(new THREE.BoxGeometry(w - 0.12, ch / PX - 0.12, 0.08), new THREE.MeshStandardMaterial({ color: gold ? 0x9c7b12 : 0x132245, metalness: 0.6, roughness: 0.35, transparent: true }));
  back.position.z = -0.06; grp.add(back);
  grp.userData = { w, h: ch / PX, halo };
  return grp;
}
function setHalo(card, v) { card.userData.halo.material.opacity = 0.95 * v; card.userData.halo.visible = v > 0.01; }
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

// frame a w×h content box (centred on cx,cy) in the area under the header band, with a gentle lean to the active item
function fitCam(w, h, cx, cy, lt, fx = 0, fy = 0, min = 8) {
  const d = Math.max(min, w / 1.25, h / 0.545), oy = 0.075 * d;
  camera.position.set(cx + Math.sin(lt * 0.15) * 0.5 + (fx - cx) * 0.06, cy + oy + 0.15 + (fy - cy) * 0.05, d);
  camera.lookAt(cx + (fx - cx) * 0.04, cy + oy + (fy - cy) * 0.04, 0);
}
// eased focus point between the revealed items
function focusAt(times, homes, lt) {
  const a = activeIndex(times, lt); if (a < 0) return new THREE.Vector3();
  const e = eio(clamp((lt - times[a]) / 1.1)); return (a ? homes[a - 1].clone() : new THREE.Vector3()).lerp(homes[a], e);
}
// what the narrator introduces before the first item lands (keyed by the first item)
const LEADS = {
  "LEVEL 1 · POSITION · Rights": "The Five Levels of Leadership", "Organize or agonize": "6 Rules for Choosing", "Builds trust": "INTEGRITY · 7 Functions",
  "1 · Build trust": "Leading Change · 6 Steps", "1 · Identify": "Problem Solving · 9 Steps", "Problem feelings": "Changing Attitude · 6 Stages",
  "Building people, or using them?": "6 Questions for People Developers", "Look within": "6 Sources of VISION", "Small team, big impact": "5 Hiring Principles",
  "Measures the climate ↔ Sets the climate": "Thermometer vs. Thermostat", "Model leadership": "A Climate That Grows Leaders", "Character": "10 Qualities of a Potential Leader",
  "I model": "Equipping · 5 Steps", "Ask 3 motivation questions": "Developing the Few · 6 Tools", "Care for one another": "10 Qualities of a Dream Team",
  "Chooses players well": "The Leader as Coach · 10 Tasks", "Insecurity": "Why Leaders Don't Delegate", "LEVEL 1 · From follower to leader": "LEGACY · 4 Stages",
  "Think big": "6 Ways Leaders Think", "Lead with influence, focus on the vital 20%": "10 Lessons to Remember", "Start with yourself": "SELF-DISCIPLINE · The Price Tag of Leadership",
  "See it before it's an emergency": "PROBLEM SOLVING", "It is not what happens to me… it is what happens in me.": "ATTITUDE · The Extra Plus",
  "20% · of your time produces 80% of your results": "80 / 20 · The Pareto Principle", "Ask the right questions": "8 Mentoring Guidelines",
};
function makeLead(sp) {
  const its = sp.items || [], t0 = (sp.itemTimes || [])[0];
  if (!its.length || t0 === undefined || t0 < 1.2) return null;
  const txt = LEADS[its[0].label] || (sp.phrases || []).join(sp.type === "compare" ? "  vs.  " : " · "); if (!txt) return null;
  const lines = []; let cur = ""; for (const w of txt.split(" ")) { if ((cur + " " + w).length > 42 && cur) { lines.push(cur); cur = w; } else cur = cur ? cur + " " + w : w; } lines.push(cur);
  const o = new THREE.Group(); o.visible = false; camera.add(o);
  let wide = 0; lines.forEach((l, k) => { const m = text3D(l, 0.62, { color: "#ffd86b", bright: true, glow: 3, edge: "#6b5410" }, 5); m.position.y = ((lines.length - 1) / 2 - k) * 0.72; o.add(m); });
  wide = new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()).x;
  const line = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.02), new THREE.MeshBasicMaterial({ color: 0xe8c350, transparent: true })); line.position.y = -lines.length * 0.36 - 0.18; o.add(line);
  return { o, line, t0, wide, n: lines.length };
}
function updateLead(L, lt, dur, on) {
  if (!L) return; const v = on && lt > 0.05; L.o.visible = v; if (!v) return;
  const e = eo(clamp((lt - 0.1) / 0.9)), up = eio(clamp((lt - (L.t0 - 0.75)) / 0.8)), out = clamp((dur - lt) / 0.3);
  const big = Math.min(1.3, 7.6 / L.wide), small = Math.min(L.n > 1 ? 0.42 : 0.55, 5.6 / L.wide);
  setOpacity(L.o, e * out); L.o.scale.setScalar(lerp(big, small, up) * (0.8 + 0.2 * e) * (1 + 0.012 * lt * (1 - up) / Math.max(1, L.t0) * 4));
  L.o.position.set(0, lerp(0.1, 2.12, up), -7 - (1 - e) * 5); L.o.rotation.set(0, (1 - e) * 0.6, 0);
  L.line.scale.x = Math.max(0.001, L.wide * 0.6 * eo(clamp((lt - 0.5) / 0.9)) * (1 - up));
}

const T3 = {};
// key phrases flying in from depth
T3.phrase = (g, s) => {
  const ph = s.phrases.slice(0, 3);
  const objs = ph.map((p, k) => { const o = text3D(p, k === 0 ? 1.15 : 0.8, { color: k === 0 ? "#ffd86b" : "#ffffff", bright: k === 0, glow: k === 0 ? 4 : 0, edge: "#6b5410" }, k === 0 ? 8 : 4);
    const bw = new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()).x, holder = new THREE.Group(); o.scale.setScalar(Math.min(1, 9.6 / bw)); holder.add(o);
    holder.userData.home = new THREE.Vector3(0, ph.length === 1 ? 0 : 1.1 - k * 1.5, 0); g.add(holder); return holder; });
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
    const lab = v.lab ? text3D(v.lab, 0.5, { font: "Inter", color: "#ffffff", size: 80, weight: "700" }, 1) : null; if (lab) g.add(lab);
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
    fitCam(cols.length * 3.5 + 1, 6.7, 0, -0.75, lt);
    return { floor: false }; } };
};
// staircase / pyramid of levels, each level lands when it is explained
T3.steps = (g, s) => {
  const n = s.items.length, steps = s.items.map((it, k) => {
    const h = 1 + k * 0.85, x = (k - (n - 1) / 2) * 2.55;
    const top = k === n - 1;
    const block = new THREE.Mesh(new THREE.BoxGeometry(2.35, h, 2.35), new THREE.MeshStandardMaterial({ color: top ? 0xe8c350 : 0x2f4c9a, metalness: top ? 0.85 : 0.4, roughness: 0.3, emissive: top ? 0x6a4e08 : 0x0d1a3a, emissiveIntensity: 0.4 }));
    block.geometry.translate(0, h / 2, 0); block.position.set(x, -3, 0); g.add(block);
    const [lv, ...rest] = it.label.split(" · ");
    const card = cardMesh(rest[0] || lv, rest.slice(1).join(" · "), { w: 2.4, titleSize: 56, bodySize: 46, gold: top });
    const lvl = text3D(lv, 0.3, { font: "Inter", color: "#e8c350", size: 80, weight: "800" }, 1);
    g.add(card, lvl); return { block, card, lvl, x, h };
  });
  return { update(lt, dur) {
    const a = activeIndex(s.itemTimes, lt);
    steps.forEach((o, k) => { const ti = s.itemTimes[k], q = clamp((lt - ti) / 1.0);
      o.block.scale.y = 0.02 + 0.98 * eb(q); o.block.visible = q > 0;
      o.card.position.set(o.x, -3 + o.h + 0.25 + o.card.userData.h / 2 + (1 - eo(q)) * 1.5, 1.2); setOpacity(o.card, clamp((lt - ti - 0.3) / 0.5)); setHalo(o.card, k === a ? 1 : 0);
      o.lvl.position.set(o.x, -3 + o.h * eb(q) * 0 + 0.35, 1.35); setOpacity(o.lvl, clamp((lt - ti - 0.2) / 0.5)); });
const f = focusAt(s.itemTimes, steps.map((o) => new THREE.Vector3(o.x, 0, 0)), lt);
    fitCam(n * 2.55 + 0.3, 1 + (n - 1) * 0.85 + 2.5, 0, -2.9 + (1 + (n - 1) * 0.85 + 1.5) / 2, lt, f.x, 0, 9.5);
    return { floor: false }; } };
};
// numbered process along a glowing 3D path
T3.path = (g, s) => {
  const n = s.items.length, cols = Math.ceil(n / 2), gap = cols > 3 ? 3.0 : 3.6,
    pts = s.items.map((_, k) => { const r = k < cols ? 0 : 1, c = r ? cols - 1 - (k - cols) : k; return new THREE.Vector3((c - (cols - 1) / 2) * gap, (r ? -1.0 : 1.75) + Math.sin(c * 1.3) * 0.18, 0); });
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 200, 0.05, 8), new THREE.MeshBasicMaterial({ color: 0xffd86b }));
  g.add(tube); tube.geometry.setDrawRange(0, 0);
  const nodes = s.items.map((it, k) => {
    const sph = new THREE.Mesh(new THREE.SphereGeometry(0.3, 32, 24), new THREE.MeshStandardMaterial({ color: 0xe8c350, metalness: 0.9, roughness: 0.2, emissive: 0x6a4e08, emissiveIntensity: 0.4 }));
    sph.position.copy(pts[k]); g.add(sph);
    const m = it.label.match(/^(\d+)\s*·?\s*(.*)$/);
    const card = cardMesh(m ? m[2] : it.label, "", { num: m ? m[1] : String(k + 1), w: 2.75, titleSize: 54 });
    card.position.copy(pts[k]).add(new THREE.Vector3(0, -1.1, 0.4)); g.add(card);
    return { sph, card };
  });
  const total = tube.geometry.index.count;
  return { update(lt, dur) {
    const a = activeIndex(s.itemTimes, lt);
    const reach = a < 0 ? 0 : (a + clamp((lt - s.itemTimes[a]) / 0.8)) / Math.max(1, n - 1);
    tube.geometry.setDrawRange(0, Math.floor(total * clamp(reach)));
    nodes.forEach((o, k) => { const q = clamp((lt - s.itemTimes[k]) / 0.6); o.sph.scale.setScalar(eb(q) * (k === a ? 1.25 : 1)); o.sph.visible = q > 0;
      const home = pts[k].clone().add(new THREE.Vector3(0, -1.1, 0.4)); enter(o.card, home, lt, s.itemTimes[k] + 0.15, new THREE.Vector3(0, -2, -4), 0.5); setHalo(o.card, k === a ? 1 : 0); });
    const f = focusAt(s.itemTimes, pts, lt); fitCam(cols * gap + 0.1, 5.0, 0, -0.2, lt, f.x, f.y);
    return { floor: false }; } };
};
// cards on an arc (≤6) or a grid (7+), the explained card glows and the camera turns to it
T3.arc = T3.grid = (g, s) => {
  const n = s.items.length, grid = n >= 7, cols = grid ? 4 : n <= 3 ? n : Math.ceil(n / 2);
  const cw = grid ? 3.0 : 3.6;
  const cards = s.items.map((it, k) => {
    const [t1, ...r] = it.label.split(" · "); const card = cardMesh(t1, r.join(" · "), { num: grid ? String(k + 1).padStart(2, "0") : "", w: cw, titleSize: grid ? 52 : 62, bodySize: 46 });
    let home;
    const row = Math.floor(k / cols), col = k % cols, rows = Math.ceil(n / cols);
    const inRow = row === rows - 1 ? n - row * cols : cols; // centre a short last row
    home = new THREE.Vector3((col - (inRow - 1) / 2) * (cw + 0.35), ((rows - 1) / 2 - row) * (grid ? 1.75 : 2.1), 0);
    card.userData.home = home; g.add(card); return card;
  });
  return { update(lt, dur) {
    const a = activeIndex(s.itemTimes, lt);
    cards.forEach((c, k) => { enter(c, c.userData.home, lt, s.itemTimes[k], new THREE.Vector3(0, -2, -12), 0.8); if (c.userData.ry !== undefined && lt > s.itemTimes[k] + 0.9) c.rotation.y = c.userData.ry;
      setHalo(c, k === a ? clamp((lt - s.itemTimes[k] - 0.3) / 0.4) : 0); const act = k === a ? clamp((lt - s.itemTimes[k] - 0.3) / 0.5) : 0; c.scale.setScalar(1 + 0.05 * act); c.position.z += 0.35 * act; });
    const R = Math.ceil(n / cols), f = focusAt(s.itemTimes, cards.map((c) => c.userData.home), lt);
    fitCam(cols * (cw + 0.35) + 0.5, (R - 1) * (grid ? 1.75 : 2.1) + 1.7, 0, 0, lt, f.x, f.y, 9);
    return { floor: false }; } };
};
// two sides: rows fly in from left and right and meet at a glowing divider
T3.compare = (g, s) => {
  const rows = s.items.map((it, k) => { const [l, r] = it.label.split("↔").map((x) => x.trim());
    const L = cardMesh(l, "", { w: 5.2, titleSize: 62 }), R = cardMesh(r || "", "", { w: 5.2, titleSize: 62, gold: true });
    g.add(L, R); return { L, R }; });
  const blade = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1, 0.05), new THREE.MeshBasicMaterial({ color: 0xfff0c0 })); g.add(blade);
  const H = s.items.length;
  return { update(lt, dur) {
    const a = activeIndex(s.itemTimes, lt);
    blade.scale.y = 0.01 + eo(clamp((lt - (s.itemTimes[0] - 0.5)) / 0.9)) * (H * 1.08 + 0.3); blade.visible = lt > s.itemTimes[0] - 0.5;
    rows.forEach((o, k) => { const y = ((H - 1) / 2 - k) * 1.08, ti = s.itemTimes[k];
      enter(o.L, new THREE.Vector3(-2.9, y, 0), lt, ti, new THREE.Vector3(-9, 0, -4), -0.6); enter(o.R, new THREE.Vector3(2.9, y, 0), lt, ti + 0.25, new THREE.Vector3(9, 0, -4), 0.6);
      setHalo(o.L, k === a ? 0.7 : 0); setHalo(o.R, k === a ? 1 : 0); });
    fitCam(11.6, H * 1.08 + 0.2, 0, 0, lt, 0, 0, 9.5);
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
  } else { const t = text3D("Egypt & the Middle East", 1.1, { color: "#ffd86b", bright: true, glow: 4 }, 6); t.position.set(0, 0, 0); g.add(t); objs.push(t); }
  const homes = objs.map((o) => o.position.clone());
  return { update(lt, dur) {
    setOpacity(head, clamp((lt - 0.1) / 0.5));
    objs.forEach((o, k) => enter(o, homes[k], lt, k === 2 ? s.doAt : 0.3 + k * 0.35, new THREE.Vector3(0, -1, -8), 0.4));
    if (objs[2]) { setHalo(objs[0], 0); setHalo(objs[1], lt < s.doAt ? 1 : 0); setHalo(objs[2], lt >= s.doAt ? 1 : 0); }
    const focusY = objs[2] && lt >= s.doAt + 0.5 ? -1.2 : 0.6;
    camera.position.set(Math.sin(lt * 0.1) * 1.2, focusY * 0.4 + 0.3, lerp(10.5, 9.4, eio(clamp(lt / dur)))); camera.lookAt(0, focusY * 0.5, 0);
    return { floor: false }; } };
};
// two lists that fill in, for value flowing both ways
T3.twolist = (g, s) => {
  const [a, b] = s.phrases; const mk = (str, x, gold) => { const its = str.split(" · ");
    return its.map((t, k) => { const c = cardMesh(t, "", { w: 4.2, titleSize: 44, gold }); c.userData.home = new THREE.Vector3(x, 2.6 - k * 1.12, 0); g.add(c); return c; }); };
  const L = mk(a, -2.6, false), R = mk(b, 2.6, true);
  const hl = text3D("Leader → New leaders", 0.4, { font: "Inter", color: "#c9d3ea", size: 80, weight: "700" }, 1), hr = text3D("New leaders → Leader", 0.4, { font: "Inter", color: "#e8c350", size: 80, weight: "700" }, 1);
  hl.position.set(-2.6, 3.5, 0); hr.position.set(2.6, 3.5, 0); g.add(hl, hr);
  return { update(lt, dur) {
    const mid = dur * 0.48;
    setOpacity(hl, clamp((lt - 0.2) / 0.5)); setOpacity(hr, clamp((lt - mid) / 0.5));
    L.forEach((c, k) => enter(c, c.userData.home, lt, 0.5 + k * (mid - 0.8) / L.length, new THREE.Vector3(-6, 0, -4), -0.5)); [...L, ...R].forEach((c) => setHalo(c, 0));
    R.forEach((c, k) => enter(c, c.userData.home, lt, mid + 0.3 + k * (dur - mid - 1.2) / R.length, new THREE.Vector3(6, 0, -4), 0.5)); R.forEach((c) => setHalo(c, 0));
    camera.position.set(Math.sin(lt * 0.1) * 1.5, 0.4, 11.5); camera.lookAt(0, 0, 0);
    return { floor: false }; } };
};
T3.gate = (g, s) => chapterGate(g, s.num, s.title, s.big);

// ── illustrative 3D icons: extruded gold shapes that ride with the camera (top-right of the frame)
scene.add(camera);
const iconGeo = {};
const goldCap = (() => { const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d");
  const g = x.createRadialGradient(100, 88, 6, 128, 128, 130); g.addColorStop(0, "#f0cf78"); g.addColorStop(0.35, "#d9ad45"); g.addColorStop(0.7, "#a87a1f"); g.addColorStop(0.92, "#6b4a10"); g.addColorStop(1, "#c79a3a");
  x.fillStyle = g; x.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
function iconMesh(name, withDisc) {
  if (!iconGeo[name]) {
    const data = new SVGLoader().parse(window.ICONS[name]);
    const shapes = data.paths.flatMap((p) => SVGLoader.createShapes(p));
    const geo = new THREE.ExtrudeGeometry(shapes, { depth: 70, bevelEnabled: true, bevelThickness: 10, bevelSize: 6, bevelSegments: 3, curveSegments: 10 });
    geo.computeBoundingBox(); const bb = geo.boundingBox, c = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
    geo.translate(-c.x, -c.y, -c.z); geo.scale(1 / Math.max(sz.x, sz.y), -1 / Math.max(sz.x, sz.y), 1 / Math.max(sz.x, sz.y));
    iconGeo[name] = geo;
  }
  const m = new THREE.Mesh(iconGeo[name], new THREE.MeshMatcapMaterial({ matcap: goldCap, transparent: true, fog: false }));
  const holder = new THREE.Group(); holder.add(m);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(0.85, 64), new THREE.MeshBasicMaterial({ color: 0x2c4682, transparent: true, opacity: 0.55, depthWrite: false }));
  disc.position.z = -0.25; holder.add(disc); disc.visible = !!withDisc;
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.86, 0.02, 8, 96), new THREE.MeshBasicMaterial({ color: 0xe8c350, transparent: true }));
  rim.position.z = -0.24; holder.add(rim); rim.visible = !!withDisc;
  holder.userData.mesh = m;
  return holder;
}
// sparkle sprite (four-point star) used for the glint and the burst
const starTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d");
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,250,225,1)"); g.addColorStop(0.18, "rgba(255,225,140,.55)"); g.addColorStop(1, "rgba(255,210,90,0)");
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); x.fillStyle = "rgba(255,248,220,.95)";
  x.beginPath(); x.moveTo(64, 2); x.lineTo(69, 59); x.lineTo(126, 64); x.lineTo(69, 69); x.lineTo(64, 126); x.lineTo(59, 69); x.lineTo(2, 64); x.lineTo(59, 59); x.closePath(); x.fill();
  return new THREE.CanvasTexture(c); })();
function makeIcons(spec) {
  return (spec.icons || []).map((ic) => {
    // the backing disc is only used where the frame is busy (many cards); elsewhere the shape stands alone
    const h = iconMesh(ic.name, false); h.visible = false; camera.add(h);
    // two thin rings that open outward on entrance
    const rings = [0, 1].map(() => { const r = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.012, 8, 120), new THREE.MeshBasicMaterial({ color: 0xffe08a, transparent: true, opacity: 0, depthWrite: false })); r.position.z = -0.2; h.add(r); return r; });
    // sparks that burst out once, and a glint that crosses the icon
    const sparks = Array.from({ length: 14 }, (_, k) => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
      const a = (k / 14) * Math.PI * 2 + k * 0.37; sp.userData.dir = new THREE.Vector3(Math.cos(a), Math.sin(a), 0); sp.userData.len = 0.9 + ((k * 37) % 10) / 14; h.add(sp); return sp; });
    const glint = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })); glint.position.z = 0.25; h.add(glint);
    return { h, t: ic.t, rings, sparks, glint, corner: !["phrase"].includes(spec.type) };
  });
}
function updateIcons(list, lt, dur, on) {
  list.forEach((o, k) => {
    const next = k + 1 < list.length ? list[k + 1].t : dur - 0.4;
    const age = lt - o.t, inn = clamp(age / 0.75), out = clamp((lt - next) / 0.5);
    const v = on && age >= 0 && out < 1;
    o.h.visible = v; if (!v) return;
    o.h.scale.setScalar(Math.max(0.001, (o.corner ? 0.72 : 0.95) * eb(inn) * (1 - eio(out) * 0.85)));
    o.h.position.set(o.corner ? 3.95 : 3.05, (o.corner ? 1.95 : 1.42) + Math.sin(age * 1.3) * 0.06, -7);
    const m = o.h.userData.mesh;
    m.rotation.set(0.12 * Math.sin(lt * 0.9), (1 - eo(inn)) * -Math.PI * 2 + Math.sin(age * 0.8) * 0.3 + eio(out) * 3, 0);
    m.material.opacity = 1 - out; o.h.children[1].material.opacity = 0.55 * eo(inn) * (1 - out); o.h.children[2].material.opacity = eo(inn) * (1 - out);
    // rings open outward
    o.rings.forEach((r, j) => { const q = clamp((age - 0.15 - j * 0.18) / 0.9); r.scale.setScalar(0.75 + eo(q) * 0.55); r.material.opacity = q > 0 && q < 1 ? 0.45 * (1 - q) : 0; });
    // sparks burst on entrance and again (smaller) on exit
    o.sparks.forEach((sp) => { const qb = clamp((age - 0.1) / 0.8), qe = clamp((lt - next) / 0.5);
      const q = qe > 0 ? qe : qb, len = sp.userData.len * (qe > 0 ? 0.8 : 1.1);
      sp.position.copy(sp.userData.dir).multiplyScalar(0.5 + eo(q) * len); sp.scale.setScalar(0.13 * (1 - q) + 0.02);
      sp.material.opacity = q > 0 && q < 1 ? Math.sin(Math.PI * q) * 0.45 : 0; });
    // a glint crosses the icon on entrance, then every 4.5 s
    const cyc = age < 1.6 ? (age - 0.5) / 0.9 : ((age - 1.6) % 4.5) / 0.9;
    const g = clamp(cyc);
    o.glint.position.set(-0.55 + g * 1.1, 0.45 - g * 0.9, 0.3); o.glint.scale.setScalar(0.32 + Math.sin(Math.PI * g) * 0.18);
    o.glint.material.opacity = cyc > 0 && cyc < 1 ? Math.sin(Math.PI * g) * 0.55 * (1 - out) : 0;
  });
}

// ── timeline: window.SHOTS = [{type:"set", k}|{type:<template>, ...spec, start, end}]
const shots = window.SHOTS.map((sp) => { const g = new THREE.Group(); g.visible = false; scene.add(g);
  const s = (sp.type === "set" ? SET[sp.k](g) : T3[sp.type](g, sp)) || {}; s.g = g; s.start = sp.start; s.end = sp.end; s.lead = makeLead(sp); if (s.lead && sp.icons && sp.icons[0]) sp.icons[0].t = 0.5; s.icons = makeIcons(sp); return s; });
const tmpV = new THREE.Vector3();
window.setTime = function (t) {
  let floorOn = false;
  for (const s of shots) {
    const lt = t - s.start, dur = s.end - s.start, on = lt >= 0 && lt < dur; s.g.visible = on;
    updateIcons(s.icons, lt, dur, on); updateLead(s.lead, lt, dur, on);
    if (!on) continue;
    const r = s.update(lt, dur) || {}; floorOn = !!r.floor;
    const tin = 1 - eo(clamp(lt / 0.5)), tout = 1 - clamp((dur - lt) / 0.3);
    camera.getWorldDirection(tmpV); camera.position.addScaledVector(tmpV, -(tin * 4 + tout * -3));
    renderer.toneMappingExposure = 1.05 * (1 - 0.85 * Math.max(tin, tout));
  }
  floor.visible = floorTint.visible = floorOn;
  for (let i = 0; i < dustN; i++) { const b = dustBase[i]; dustPos.set([b[0] + Math.sin(t * 0.2 + i) * 0.6, ((b[1] + t * (0.2 + (i % 7) * 0.05) + 20) % 40) - 20, b[2]], i * 3); }
  dustGeo.attributes.position.needsUpdate = true;
  composer.render();
};
window.setTime(0);
