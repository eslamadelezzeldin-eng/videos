// illustrated story scenes (concept stills): people and objects that act the idea out
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
const W = 1920, H = 1080, V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(W, H); R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 0.92;
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; document.body.appendChild(R.domElement);
const env = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), 0.04).texture;
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.05, ...o });
const GOLD = M(0xe3b23c, { metalness: 0.75, roughness: 0.3 }), IVORY = M(0xf1ead8), NAVY = M(0x2f4c9a), CORAL = M(0xe8674f), TEAL = M(0x3fb6a8), SKIN = M(0xf0c9a0), GREEN = M(0x58b368), BROWN = M(0x7a5230), ROCK = M(0x5b6f9e, { flatShading: true, roughness: 0.9 }), SNOW = M(0xf4f8ff, { flatShading: true });
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
function sky(stops) { const c = document.createElement("canvas"); c.width = 64; c.height = 1080; const x = c.getContext("2d"), g = x.createLinearGradient(0, 0, 0, 1080); stops.forEach(([o, k]) => g.addColorStop(o, k)); x.fillStyle = g; x.fillRect(0, 0, 64, 1080); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const add = (g, geo, mat, p, r, s) => { const m = new THREE.Mesh(geo, mat); if (p) m.position.copy(p); if (r) m.rotation.set(r.x, r.y, r.z); if (s) m.scale.copy(s); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
function limb(g, a, b, r, mat) { const d = b.clone().sub(a), m = add(g, new THREE.CapsuleGeometry(r, d.length(), 8, 20), mat, a.clone().lerp(b, 0.5)); m.quaternion.setFromUnitVectors(V(0, 1), d.normalize()); return m; }
// a rounded little person, posed by joints (local units, feet at y=0, about 1.9 tall)
function person(g, { at = V(0, 0), ry = 0, s = 1, body = NAVY, legs = M(0x22355f), tie = null, bun = false, j = {} } = {}) {
  const o = new THREE.Group(); o.position.copy(at); o.rotation.y = ry; o.scale.setScalar(s); g.add(o);
  const J = { hip: V(0, 0.82), neck: V(0, 1.38), head: V(0, 1.72), eL: V(-0.33, 1.05), hL: V(-0.36, 0.78, 0.08), eR: V(0.33, 1.05), hR: V(0.36, 0.78, 0.08), kL: V(-0.13, 0.44), fL: V(-0.14, 0.07), kR: V(0.13, 0.44), fR: V(0.14, 0.07), ...j };
  limb(o, J.hip.clone().lerp(J.neck, 0.26), J.neck.clone().add(V(0, -0.14)), 0.215, body); limb(o, J.neck.clone().add(V(0, -0.02)), J.head, 0.085, SKIN);
  add(o, new THREE.SphereGeometry(0.2, 28, 20), legs, J.hip.clone().add(V(0, 0.02)));
  add(o, new THREE.SphereGeometry(0.235, 40, 32), SKIN, J.head); // head + hair cap
  add(o, new THREE.SphereGeometry(0.25, 40, 32, 0, Math.PI * 2, 0, Math.PI * 0.46), M(0x2b1d16), J.head.clone().add(V(0, 0.02, -0.025)), V(-0.22, 0, 0));
  if (bun) { add(o, new THREE.SphereGeometry(0.13, 24, 18), M(0x3a2317), J.head.clone().add(V(0, 0.2, -0.2))); add(o, new THREE.SphereGeometry(0.245, 32, 24), M(0x3a2317), J.head.clone().add(V(0, -0.02, -0.055))); }
  for (const x of [-0.085, 0.085]) add(o, new THREE.SphereGeometry(0.026, 16, 12), M(0x1a1a1a), J.head.clone().add(V(x, 0.01, 0.222)));
  const sh = (x) => J.neck.clone().add(V(x, -0.08));
  limb(o, sh(-0.21), J.eL, 0.082, body); limb(o, J.eL, J.hL, 0.07, body); add(o, new THREE.SphereGeometry(0.092, 20, 16), SKIN, J.hL);
  limb(o, sh(0.21), J.eR, 0.082, body); limb(o, J.eR, J.hR, 0.07, body); add(o, new THREE.SphereGeometry(0.092, 20, 16), SKIN, J.hR);
  for (const [x, k, f] of [[-0.11, J.kL, J.fL], [0.11, J.kR, J.fR]]) { limb(o, J.hip.clone().add(V(x, -0.06)), k, 0.105, legs); limb(o, k, f, 0.088, legs); add(o, new THREE.SphereGeometry(0.12, 20, 14), M(0x14203f), f.clone().add(V(0, -0.01, 0.06)), null, V(0.85, 0.6, 1.4)); }
  if (tie) add(o, new THREE.ConeGeometry(0.06, 0.36, 4), tie, J.neck.clone().add(V(0, -0.27, 0.2)), V(0.08, 0, 0));
  return o;
}
function cloud(g, p, s, mat = M(0xdfe9ff, { transparent: true, opacity: 0.92, roughness: 1 })) { const o = new THREE.Group(); o.position.copy(p); o.scale.setScalar(s); g.add(o); [[0, 0, 0, 0.6], [0.6, -0.08, 0.1, 0.45], [-0.62, -0.1, 0, 0.47], [0.22, 0.28, -0.1, 0.45], [-0.3, 0.2, 0.1, 0.4], [1.02, -0.2, 0, 0.27], [-1.05, -0.2, 0, 0.3]].forEach(([x, y, z, r]) => { const m = add(o, new THREE.SphereGeometry(r, 28, 20), mat, V(x, y, z)); m.castShadow = false; }); }
function jag(geo, k, keep = () => false) { const p = geo.attributes.position, map = {}; for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)), key = [v.x, v.y, v.z].map((a) => Math.round(a * 1000) + 0).join(); if (keep(v)) continue; map[key] ??= [rnd() - 0.5, rnd() - 0.5, rnd() - 0.5]; const d = map[key]; p.setXYZ(i, v.x + d[0] * k, v.y + d[1] * k, v.z + d[2] * k); } geo.computeVertexNormals(); return geo; }
function flag(g, p, s = 1, mat = GOLD) { limb(g, p, p.clone().add(V(0, 1.7 * s)), 0.035 * s, IVORY); const sh = new THREE.PlaneGeometry(1.05 * s, 0.62 * s, 20, 8), q = sh.attributes.position; for (let i = 0; i < q.count; i++) q.setZ(i, Math.sin((q.getX(i) / s + 0.5) * 6) * 0.09 * s); sh.computeVertexNormals(); add(g, sh, Object.assign(mat.clone(), { side: THREE.DoubleSide }), p.clone().add(V(0.55 * s, 1.36 * s))); }

const SC = {
  // image is the tip, integrity is the mass that carries it
  iceberg(s, cam) {
    s.background = sky([[0, "#6f9be0"], [0.415, "#bcd6fa"], [0.42, "#2a62b5"], [1, "#0a1b45"]]); cam.position.set(0, 0.2, 17); cam.lookAt(0, -0.55, 0);
    const top = jag(new THREE.ConeGeometry(1.75, 2.1, 9, 4), 0.42); add(s, top, SNOW, V(0, 1.35));
    const lower = jag(new THREE.SphereGeometry(3.2, 13, 9), 0.75); add(s, lower, M(0x6fa8ea, { flatShading: true, roughness: 0.4, emissive: 0x123a7a, emissiveIntensity: 0.5 }), V(0, -2.2), V(0, 0.4, 0), V(1.12, 0.86, 0.9));
    const water = add(s, new THREE.PlaneGeometry(60, 22), new THREE.MeshStandardMaterial({ color: 0x3f7fd6, transparent: true, opacity: 0.55, roughness: 0.15, metalness: 0.2 }), V(0, 0.32, -4), V(-Math.PI / 2, 0, 0)); water.castShadow = false;
    person(s, { at: V(0.05, 2.2, 0.25), s: 0.72, body: CORAL, tie: GOLD, j: { eR: V(0.42, 1.55), hR: V(0.4, 1.95) } });
    cloud(s, V(-5.6, 2.9, -3), 0.9); cloud(s, V(5.8, 3.3, -4), 1);
    for (let i = 0; i < 34; i++) add(s, new THREE.SphereGeometry(0.03 + rnd() * 0.07, 12, 10), new THREE.MeshStandardMaterial({ color: 0xbfe0ff, transparent: true, opacity: 0.45 }), V((rnd() - 0.5) * 15, -0.4 - rnd() * 4.4, 1 + rnd() * 2));
  },
  // hiring is like skydiving
  parachute(s, cam) {
    s.background = sky([[0, "#1c3f8f"], [0.6, "#5b8fe0"], [1, "#f3c98a"]]); cam.position.set(0, 0.4, 11); cam.lookAt(0, 0.3, 0);
    const g = new THREE.Group(); g.rotation.z = -0.1; g.position.set(0, -0.35); s.add(g); const n = 10, cols = [CORAL, IVORY];
    for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, m = add(g, new THREE.SphereGeometry(2.35, 10, 24, a, Math.PI * 2 / n, 0, Math.PI * 0.42), Object.assign(cols[i % 2].clone(), { side: THREE.DoubleSide }), V(0, 1.35), V(0.16, 0, 0), V(1, 0.82, 1));
      const e = V(-Math.cos(a) * 2.27, 1.35 + 0.48, Math.sin(a) * 2.27); limb(g, e, V(Math.sign(e.x) * 0.22, -0.72, 0), 0.012, IVORY); }
    person(g, { at: V(0, -2.2), s: 1.05, body: GOLD, j: { eL: V(-0.42, 1.55), hL: V(-0.3, 1.86, 0.1), eR: V(0.42, 1.55), hR: V(0.3, 1.86, 0.1), kL: V(-0.2, 0.5, 0.25), fL: V(-0.24, 0.12, -0.05), kR: V(0.22, 0.48, 0.2), fR: V(0.3, 0.14, -0.12) } });
    [[-4.4, -1.6, 0, 1.2], [4.6, -2.1, 0, 1.35], [-5.4, 2.6, -4, 1.1], [5.6, 2.3, -4, 1], [0.3, -4.2, -1, 1.9], [-3.4, -4, 0.6, 1.3], [3.7, -4.1, 0.6, 1.2]].forEach(([x, y, z, k]) => cloud(s, V(x, y, z), k));
  },
  // vision: from the summit you see further
  vision(s, cam) {
    s.background = sky([[0, "#16265c"], [0.45, "#6d5aa8"], [0.72, "#f0925c"], [1, "#ffd98a"]]); cam.position.set(0, 1.1, 12); cam.lookAt(0, 0.45, 0);
    const sun = add(s, new THREE.CircleGeometry(1.75, 64), new THREE.MeshBasicMaterial({ color: 0xffe3a0, toneMapped: false }), V(3.7, 0.15, -14), null, V(1.6, 1.6, 1)); sun.castShadow = false;
    [[-9, -4.5, -11, 6, 0x5b5698], [8, -5.2, -10, 6, 0x6d5f9e], [0.5, -5.2, -9, 5, 0x504c90], [5, -5, -5, 4, 0x3f4687]].forEach(([x, y, z, r, c]) => { add(s, jag(new THREE.ConeGeometry(r, 7, 8, 4), 0.8), M(c, { flatShading: true }), V(x, y + 1.5, z)); });
    add(s, jag(new THREE.ConeGeometry(4.6, 6.2, 10, 6), 0.55, (v) => v.y > 2.9), ROCK, V(-2.3, -3)); add(s, jag(new THREE.ConeGeometry(1.42, 1.75, 10, 3), 0.16, (v) => v.y > 0.8), SNOW, V(-2.3, -0.75));
    add(s, new THREE.CylinderGeometry(0.62, 0.95, 0.75, 10), SNOW, V(-2.3, -0.24));
    const p = person(s, { at: V(-2.1, 0.12, 0.2), ry: 1.05, s: 1.05, body: CORAL, j: { eR: V(0.24, 1.42, 0.36), hR: V(0.09, 1.68, 0.4), eL: V(-0.24, 1.42, 0.36), hL: V(-0.09, 1.68, 0.4) } });
    const t = add(p, new THREE.CylinderGeometry(0.1, 0.065, 0.75, 24), GOLD, V(0, 1.72, 0.62), V(Math.PI / 2, 0, 0)); add(p, new THREE.TorusGeometry(0.1, 0.02, 10, 32), IVORY, V(0, 1.72, 0.99));
    flag(s, V(-2.82, 0.05, -0.1), 1.6); 
  },
  // thermometer reads the room, thermostat changes it
  climate(s, cam) {
    s.background = sky([[0, "#2c4682"], [0.6, "#1f3a78"], [1, "#152a5c"]]); cam.position.set(0, 1.5, 12); cam.lookAt(0, 0.75, 0);
    add(s, new THREE.PlaneGeometry(60, 30), M(0x25427f), V(0, -1.6), V(-Math.PI / 2, 0, 0));
    const a = add(s, new THREE.BoxGeometry(5.7, 5.4, 0.2), M(0x33599f), V(-3.15, 1.1, -1.4)), b = add(s, new THREE.BoxGeometry(5.7, 5.4, 0.2), M(0xf0a765), V(3.15, 1.1, -1.4));
    const glass = new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.38, roughness: 0.1 });
    limb(s, V(-4.35, -0.4), V(-4.35, 2.75), 0.36, IVORY); limb(s, V(-4.35, -0.35, 0.2), V(-4.35, 2.7, 0.2), 0.22, M(0xd5dff2)); add(s, new THREE.SphereGeometry(0.62, 40, 30), M(0x4fa3f0, { roughness: 0.25 }), V(-4.35, -0.62, 0.15)); limb(s, V(-4.35, -0.5, 0.36), V(-4.35, 0.55, 0.36), 0.13, M(0x4fa3f0, { roughness: 0.25 }));
    for (let i = 0; i < 8; i++) add(s, new THREE.BoxGeometry(i % 2 ? 0.16 : 0.28, 0.045, 0.05), M(0x22355f), V(-3.86, 0.35 + i * 0.32, 0.1));
    person(s, { at: V(-2.1, -1.6, 0.4), ry: -0.45, s: 1.35, body: M(0x5b8fe0), bun: true, j: { eL: V(-0.3, 1.1, 0.24), hL: V(0.12, 1.08, 0.3), eR: V(0.3, 1.1, 0.24), hR: V(-0.12, 1.16, 0.34) } });
    for (let i = 0; i < 8; i++) { const f = new THREE.Group(); f.position.set(-3.15 + (i % 4) * 0.72 + rnd() * 0.25, 1.75 + Math.floor(i / 4) * 0.72 + rnd() * 0.25, -0.9); s.add(f); for (let k = 0; k < 3; k++) add(f, new THREE.BoxGeometry(0.24, 0.035, 0.035), SNOW, null, V(0, 0, k * Math.PI / 3)); }
    add(s, new THREE.CylinderGeometry(1.3, 1.36, 0.3, 64), IVORY, V(4.15, 1.75, -0.9), V(Math.PI / 2, 0, 0)); add(s, new THREE.CylinderGeometry(0.72, 0.78, 0.4, 64), GOLD, V(4.15, 1.75, -0.68), V(Math.PI / 2, 0, 0)); add(s, new THREE.BoxGeometry(0.09, 0.5, 0.08), M(0x22355f), V(4.42, 1.98, -0.44), V(0, 0, -0.85));
    for (let i = 0; i < 17; i++) { const t = Math.PI * (1.25 - i / 16 * 1.5), c = new THREE.Color(0x4fa3f0).lerp(new THREE.Color(0xe8473a), i / 16); add(s, new THREE.SphereGeometry(0.07, 16, 12), M(c, { emissive: c, emissiveIntensity: 0.4 }), V(4.15 + Math.cos(t) * 1.02, 1.75 + Math.sin(t) * 1.02, -0.72)); }
    person(s, { at: V(2.1, -1.6, 0.2), ry: 0.5, s: 1.35, body: CORAL, tie: GOLD, j: { eR: V(0.62, 1.5, 0.1), hR: V(0.98, 1.82, -0.1) } });
    for (const [x, y] of [[1.0, 3.1], [5.3, 0.1], [1.15, 1.95], [5.45, 3.25]]) { add(s, new THREE.SphereGeometry(0.15, 24, 18), new THREE.MeshStandardMaterial({ color: 0xffdf80, emissive: 0xffb330, emissiveIntensity: 0.9 }), V(x, y, -0.6)); for (let k = 0; k < 8; k++) add(s, new THREE.BoxGeometry(0.035, 0.12, 0.035), GOLD, V(x + Math.sin(k * Math.PI / 4) * 0.28, y + Math.cos(k * Math.PI / 4) * 0.28, -0.6), V(0, 0, -k * Math.PI / 4)); }
  },
  // nurturing: people grow when someone waters them
  nurture(s, cam) {
    s.background = sky([[0, "#27509f"], [0.65, "#6fa6e4"], [1, "#cfe6c0"]]); cam.position.set(0, 1.7, 12); cam.lookAt(0, 0.95, 0);
    add(s, new THREE.SphereGeometry(30, 80, 40), M(0x5fae62, { roughness: 1 }), V(0, -31.35, -4)); cloud(s, V(-5.6, 3.7, -5), 1); cloud(s, V(2.2, 4.3, -6), 1.1);
    const plant = (x, k, h) => { add(s, new THREE.SphereGeometry(0.5 + k * 0.07, 24, 14), BROWN, V(x, -1.35), null, V(1, 0.35, 1)); limb(s, V(x, -1.2), V(x, -1.2 + h), 0.05 + k * 0.05, k > 1 ? BROWN : GREEN); };
    plant(-0.6, 0, 0.55); for (const d of [-1, 1]) add(s, new THREE.SphereGeometry(0.2, 20, 14), GREEN, V(-0.6 + d * 0.2, -0.55), V(0, 0, d * 0.6), V(1.2, 0.35, 0.6));
    plant(1.35, 1, 1.25); [[0, 0], [0.3, -0.32], [-0.32, -0.42], [0.26, -0.74]].forEach(([dx, dy], i) => add(s, new THREE.SphereGeometry(0.3, 20, 14), GREEN, V(1.35 + dx, 0.2 + dy), V(0, 0, i % 2 ? -0.5 : 0.5), V(1.15, 0.5, 0.7)));
    plant(4.4, 4, 2.4); [[0, 0, 1.05], [0.85, -0.3, 0.75], [-0.85, -0.25, 0.78], [0.35, 0.7, 0.75], [-0.42, 0.62, 0.72]].forEach(([dx, dy, r]) => add(s, new THREE.IcosahedronGeometry(r, 3), M(0x4aa65c, { flatShading: true }), V(4.4 + dx, 2.2 + dy)));
    [[3.75, 2.2], [4.9, 2.75], [4.4, 1.6], [5.35, 1.9], [4.05, 3]].forEach(([x, y]) => add(s, new THREE.SphereGeometry(0.17, 24, 18), GOLD, V(x, y, 0.95)));
    const p = person(s, { at: V(-3.2, -1.4, 0.2), ry: 0.75, s: 1.5, body: CORAL, tie: GOLD, j: { eR: V(0.28, 1.16, 0.32), hR: V(0.12, 1.14, 0.66), eL: V(-0.28, 1.12, 0.3), hL: V(-0.04, 1.06, 0.6) } });
    const c = new THREE.Group(); c.position.set(-1.95, 0.2, 0.75); c.rotation.z = -0.35; s.add(c); add(c, new THREE.CylinderGeometry(0.3, 0.36, 0.55, 40), GOLD); limb(c, V(0.25, -0.12), V(0.82, 0.3), 0.055, GOLD); add(c, new THREE.CylinderGeometry(0.17, 0.08, 0.14, 28), GOLD, V(0.88, 0.35), V(0, 0, -0.95)); add(c, new THREE.TorusGeometry(0.26, 0.04, 12, 40), GOLD, V(-0.32, 0.08));
    for (let i = 0; i < 24; i++) add(s, new THREE.SphereGeometry(0.04, 12, 10), new THREE.MeshStandardMaterial({ color: 0xa8dcff, emissive: 0x3a8ad0, emissiveIntensity: 0.4 }), V(-1.02 + rnd() * 0.45 + 0.12, 0.1 - rnd() * 0.62, 0.55 + rnd() * 0.3), null, V(0.8, 1.7, 0.8));
  },
  // no success without a successor: a hand up to the next step
  successor(s, cam) {
    s.background = sky([[0, "#20397c"], [0.6, "#35589f"], [1, "#e8b765"]]); cam.position.set(-0.3, 1.5, 12); cam.lookAt(-0.1, 0.95, 0);
    [0, 1, 2, 3, 4].forEach((k) => add(s, new THREE.BoxGeometry(2.3, 1 + k * 0.95, 2.6), k === 4 ? GOLD : M(new THREE.Color(0x3a5cb0).lerp(new THREE.Color(0x7d9be0), k / 4)), V(-4.75 + k * 2.32, -2.6 + (1 + k * 0.95) / 2)));
    const top = (k) => -2.6 + 1 + k * 0.95, X = (k) => -4.75 + k * 2.32;
    // leader kneels and reaches down; the next one climbs up
    person(s, { at: V(X(3) - 0.5, top(3) + 0.02, 0.35), ry: -1.0, s: 1.28, body: CORAL, tie: GOLD, j: { hip: V(0, 0.55, -0.1), neck: V(0, 1.02, 0.18), head: V(0, 1.34, 0.32), kL: V(-0.14, 0.5, 0.32), fL: V(-0.14, 0.07, 0.24), kR: V(0.14, 0.12, 0.08), fR: V(0.14, 0.07, -0.42), eL: V(-0.3, 0.72, 0.42), hL: V(-0.2, 0.55, 0.42), eR: V(0.2, 0.76, 0.68), hR: V(0.06, 0.52, 1.2) } });
    person(s, { at: V(X(2) - 0.35, top(2) + 0.02, 0.6), ry: 1.05, s: 1.28, body: TEAL, bun: true, j: { eR: V(0.2, 1.38, 0.36), hR: V(0.02, 1.5, 0.8), kR: V(0.14, 0.58, 0.34), fR: V(0.14, 0.3, 0.3), hL: V(-0.4, 0.86, -0.18), eL: V(-0.36, 1.1, -0.12) } });
    person(s, { at: V(X(1) - 0.2, top(1) + 0.02, 0.4), ry: 0.9, s: 1.2, body: M(0x8a6fd0), j: { kR: V(0.13, 0.5, 0.24), fR: V(0.13, 0.12, 0.26), hR: V(0.34, 0.95, 0.26), hL: V(-0.36, 0.9, -0.2) } });
    person(s, { at: V(X(0), top(0) + 0.02, 0.4), ry: 0.8, s: 1.15, body: IVORY, j: { eR: V(0.42, 1.5), hR: V(0.4, 1.88) } });
    flag(s, V(X(4) + 0.2, top(4), 0.2), 1.05, CORAL); cloud(s, V(-5.4, 3.7, -5), 1); cloud(s, V(1.4, 4.5, -6), 0.95);
  },
};
window.draw = (k) => { const s = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, W / H, 0.1, 200); s.environment = env; s.environmentIntensity = 0.45; seed = 7;
  s.add(new THREE.HemisphereLight(0xcfe0ff, 0x37407a, 0.9)); const d = new THREE.DirectionalLight(0xffe9c4, 2.6); d.position.set(-4, 9, 8); d.castShadow = true; d.shadow.mapSize.set(4096, 4096); Object.assign(d.shadow.camera, { left: -9, right: 9, top: 8, bottom: -8, far: 40 }); d.shadow.bias = -0.0005; d.shadow.normalBias = 0.03; d.shadow.radius = 5; s.add(d);
  SC[k](s, cam); R.render(s, cam); };
window.ready = true;
