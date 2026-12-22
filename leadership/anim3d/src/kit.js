// story kit: materials, posable people, props, camera keys (all driven by absolute narration time)
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { SVGLoader } from "three/examples/jsm/loaders/SVGLoader.js";
export { THREE, RoundedBoxGeometry };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
export const sm = (T, a, b) => { const x = cl((T - a) / (b - a)); return x * x * (3 - 2 * x); };
export const back = (T, a, d = 0.55) => { const x = cl((T - a) / d); return x <= 0 ? 0 : 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2; };
export const bounce = (T, a, d = 0.6) => { let x = cl((T - a) / d); const n = 7.5625, k = 2.75; return x < 1 / k ? n * x * x : x < 2 / k ? n * (x -= 1.5 / k) * x + 0.75 : x < 2.5 / k ? n * (x -= 2.25 / k) * x + 0.9375 : n * (x -= 2.625 / k) * x + 0.984375; };
export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.05, ...o });
export const GOLD = mat(0xe3b23c, { metalness: 0.7, roughness: 0.32 }), IVORY = mat(0xcfc6b2), CORAL = mat(0xe8674f), TEAL = mat(0x35a99b), PURPLE = mat(0x8a6fd0), BLUE = mat(0x4f86e0), SKIN = mat(0xe9bd92), SKIN2 = mat(0xc98f63), DARK = mat(0x14203f), PANTS = mat(0x22355f), GREEN = mat(0x4fa85e), WOOD = mat(0x9a6238), ROCK = mat(0x5b6f9e, { flatShading: true, roughness: 0.9 });
let seed = 7; export const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647); export const reseed = (n) => { seed = n; };
export function add(g, geo, m, p, r, s) { const o = new THREE.Mesh(geo, m); if (p) o.position.copy(p); if (r) o.rotation.set(r.x, r.y, r.z); if (s) o.scale.copy(s); o.castShadow = o.receiveShadow = true; g.add(o); return o; }
export const ghost = (o) => { o.userData.noDepth = true; o.castShadow = o.receiveShadow = false; return o; }; // see-through things stay out of the depth-of-field pass
export function tex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export const sky = (stops) => tex(32, 1080, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); stops.forEach(([o, k]) => g.addColorStop(o, k)); x.fillStyle = g; x.fillRect(0, 0, w, h); });
export const word = (str, { w = 256, h = 256, size = 180, color = "#13203f", bg = null } = {}) => tex(w, h, (x) => { if (bg) { x.fillStyle = bg; x.fillRect(0, 0, w, h); } x.fillStyle = color; x.font = `700 ${size}px Caladea`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(str, w / 2, h * 0.54); });
const CYL = new THREE.CylinderGeometry(1, 1, 1, 22), SPH = new THREE.SphereGeometry(1, 28, 20), UP = V(0, 1), D = V();
export function stick(g, a, b, r, m) { const o = add(g, CYL, m); place(o, a, b, r); return o; }
function place(o, a, b, r) { D.copy(b).sub(a); const L = D.length() || 1e-4; o.position.copy(a).addScaledVector(D, 0.5); o.scale.set(r, L, r); o.quaternion.setFromUnitVectors(UP, D.divideScalar(L)); }
export const P0 = { hip: V(0, 0.82), neck: V(0, 1.38), head: V(0, 1.72), eL: V(-0.33, 1.05), hL: V(-0.36, 0.78, 0.08), eR: V(0.33, 1.05), hR: V(0.36, 0.78, 0.08), kL: V(-0.12, 0.44), fL: V(-0.13, 0.07), kR: V(0.12, 0.44), fR: V(0.13, 0.07) };
export const pose = (j) => ({ ...P0, ...j });
export const mix = (a, b, t) => { const o = {}; for (const k in P0) o[k] = (a[k] || P0[k]).clone().lerp(b[k] || P0[k], t); return o; };
export function walk(ph, amp = 0.5) { const o = { hip: V(0, 0.8 + Math.abs(Math.cos(ph)) * 0.03), neck: V(0, 1.37 + Math.abs(Math.cos(ph)) * 0.03, 0.03), head: V(0, 1.71 + Math.abs(Math.cos(ph)) * 0.03, 0.05) };
  for (const [s, k, f, e, h, q] of [[-1, "kL", "fL", "eL", "hL", 0], [1, "kR", "fR", "eR", "hR", Math.PI]]) { const a = Math.sin(ph + q) * amp, b = Math.max(0, Math.cos(ph + q)) * 0.9; const kn = V(s * 0.11, 0.8 - 0.38 * Math.cos(a), Math.sin(a) * 0.38);
    o[k] = kn; o[f] = kn.clone().add(V(0, -0.37 * Math.cos(a - b), 0.37 * Math.sin(a - b))); const w = -Math.sin(ph + q) * amp; o[e] = V(s * 0.31, 1.05, w * 0.35); o[h] = V(s * 0.3, 0.82, w * 0.75 + 0.1); } return o; }
// a tailored suit laid over the body: shirt front, tie, lapels, collar, buttons, pocket square, jacket hem and cuffs
const SHIRT = mat(0xf1ede4, { roughness: 0.8 }), SILK = mat(0xc9503f, { roughness: 0.45 }), BTN = mat(0x10182e);
function dress(o, m) {
  const g = new THREE.Group(), R = 0.21, lap = m.clone(); lap.color.multiplyScalar(0.72); lap.roughness = 0.35; o.add(g);
  // a strip of the chest between two angles, following the round torso and shoulder
  const patch = (y0, y1, a0, a1, r, mt, n = 14) => { const P = [], I = [], w = 8; for (let j = 0; j <= n; j++) { const y = lerp(y0, y1, j / n), q = y <= 0 ? r : Math.sqrt(Math.max(0, r * r - y * y)), l = a0(y), h = a1(y); for (let i = 0; i <= w; i++) { const a = lerp(l, h, i / w); P.push(Math.sin(a) * q, y, Math.cos(a) * q); if (j < n && i < w) { const k = j * (w + 1) + i; I.push(k, k + 1, k + w + 2, k, k + w + 2, k + w + 1); } } } const ge = new THREE.BufferGeometry(); ge.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); ge.setIndex(I); ge.computeVertexNormals(); const q = add(g, ge, mt); q.castShadow = false; return q; };
  const b = -0.2, t = 0.17, v = (y) => 0.02 + 0.5 * cl((y - b) / (t - b)) ** 0.85 * (y > 0 ? 1 + y * 3 : 1); SHIRT.side = SILK.side = lap.side = THREE.DoubleSide;
  patch(b, t, (y) => -v(y), v, R + 0.004, SHIRT); const tw = (y) => (y > 0.1 ? 0.13 + (y - 0.1) * 1.6 : lerp(0.07, 0.15, cl((0.1 - y) / 0.27)) * (y < -0.15 ? Math.max(0.05, (y - b) / 0.05) : 1)); patch(b + 0.004, 0.155, (y) => -tw(y), tw, R + 0.012, SILK);
  const lw = (y) => 0.05 + 0.27 * cl((y - b) / 0.26) * (y > 0.075 ? 0.62 : 1); for (const k of [-1, 1]) patch(b, t, (y) => k * v(y), (y) => k * (v(y) + lw(y)), R + 0.01, lap, 40);
  patch(-0.33, b, () => -0.012, () => 0.012, R + 0.006, BTN); for (const y of [-0.225, -0.3]) add(g, SPH, BTN, V(0.035, y, R + 0.004), null, V(0.013, 0.013, 0.008)); patch(-0.045, -0.012, () => 0.62, () => 0.88, R + 0.014, SHIRT, 2);
  add(g, new THREE.TorusGeometry(0.093, 0.022, 10, 32), SHIRT, V(0, 0.185, 0.004), V(Math.PI / 2 + 0.12, 0, 0)); add(g, new THREE.CylinderGeometry(0.21, 0.232, 0.17, 32, 1, true), lap === m ? m : Object.assign(m.clone(), { side: THREE.DoubleSide }), V(0, -0.345, 0));
  return { g, cuff: [0, 1].map(() => add(o, CYL, SHIRT)) };
}
export const SUIT = mat(0x27355f, { roughness: 0.7 });
export class Person {
  constructor(g, { body = CORAL, legs = PANTS, tie = null, hair = 0x2b1d16, bun = false, hijab = null, skin = SKIN, s = 1.2, suit = null } = {}) {
    if (suit) { body = legs = suit; tie = null; }
    this.o = new THREE.Group(); this.o.scale.setScalar(s); g.add(this.o); const o = this.o, S = (r, m) => { const x = add(o, SPH, m); x.scale.setScalar(r); return x; }, C = (m) => add(o, CYL, m);
    this.t = [C(body), S(0.21, body), S(0.21, body), S(0.2, legs)]; this.nk = C(skin); this.h = new THREE.Group(); o.add(this.h);
    const H = (geo, m, p, r, sc) => add(this.h, geo, m, p, r, sc);
    H(SPH, skin, null, null, V(0.235, 0.24, 0.235)); this.eyes = [-0.085, 0.085].map((x) => H(SPH, DARK, V(x, 0.02, 0.222), null, V(0.028, 0.034, 0.02)));
    this.brows = [-0.085, 0.085].map((x) => H(new THREE.CapsuleGeometry(0.011, 0.06, 4, 8), mat(hair), V(x, 0.095, 0.218), V(0, 0, Math.PI / 2)));
    this.mouth = H(new THREE.TorusGeometry(0.055, 0.0105, 8, 24, Math.PI), mat(0x8c3b34), V(0, -0.07, 0.222), V(0, 0, Math.PI)); this.mouthO = H(SPH, mat(0x7a2f2c), V(0, -0.1, 0.212), null, V(0.045, 0.05, 0.02));
    if (hijab) { H(SPH, hijab, V(0, 0.015, -0.055), null, V(0.272, 0.285, 0.262)); H(new THREE.TorusGeometry(0.225, 0.04, 12, 40), hijab, V(0, 0, 0.055), null, V(1, 1.08, 1)); H(new THREE.CylinderGeometry(0.17, 0.3, 0.26, 28), hijab, V(0, -0.29, -0.01)); this.brows.forEach((b) => (b.position.y = 0.085)); }
    else { H(new THREE.SphereGeometry(0.25, 36, 26, 0, Math.PI * 2, 0, Math.PI * 0.46), mat(hair), V(0, 0.02, -0.025), V(-0.22, 0, 0)); if (bun) { H(SPH, mat(hair), V(0, 0.2, -0.2), null, V(0.13, 0.13, 0.13)); H(SPH, mat(hair), V(0, -0.02, -0.055), null, V(0.245, 0.245, 0.245)); } }
    this.a = [0, 1].map(() => [C(body), C(body), S(0.075, body), S(0.085, body), S(0.092, skin)]); this.l = [0, 1].map(() => [C(legs), C(legs), S(0.095, legs), S(1, DARK)]);
    if (suit) this.sg = dress(o, suit);
    this.tie = tie && add(o, new THREE.ConeGeometry(0.06, 0.36, 4), tie); this.set(P0); this.mood(0.6);
  }
  set(J) { J = { ...P0, ...J }; const lo = J.hip.clone().lerp(J.neck, 0.26), hi = J.neck.clone().add(V(0, -0.14)); place(this.t[0], lo, hi, 0.21); this.t[1].position.copy(lo); this.t[2].position.copy(hi); this.t[3].position.copy(J.hip).y += 0.02;
    place(this.nk, hi, J.head, 0.085); this.h.position.copy(J.head);
    [[-0.2, J.eL, J.hL], [0.2, J.eR, J.hR]].forEach(([x, e, h], i) => { const s = J.neck.clone().add(V(x, -0.09)), a = this.a[i]; place(a[0], s, e, 0.08); place(a[1], e, h, 0.068); a[2].position.copy(e); a[3].position.copy(s); a[4].position.copy(h); });
    [[-0.1, J.kL, J.fL], [0.1, J.kR, J.fR]].forEach(([x, k, f], i) => { const s = J.hip.clone().add(V(x, -0.02)), l = this.l[i]; place(l[0], s, k, 0.1); place(l[1], k, f, 0.085); l[2].position.copy(k); l[3].position.copy(f).add(V(0, -0.01, 0.06)); l[3].scale.set(0.1, 0.072, 0.17); });
    if (this.sg) { const d = hi.clone().sub(lo).normalize(); if (this.sg.upright) d.set(d.x, 1, Math.min(0.12, d.z)).normalize(); this.sg.g.position.copy(hi); this.sg.g.quaternion.setFromUnitVectors(V(0, 1, 0), d); this.sg.cuff.forEach((c, i) => { const [e, h] = i ? [J.eR, J.hR] : [J.eL, J.hL]; place(c, e.clone().lerp(h, 0.66), e.clone().lerp(h, 0.86), 0.074); }); }
    if (this.tie) { this.tie.position.copy(J.neck).add(V(0, -0.3, 0.215)); this.tie.rotation.x = 0.06; } return this; }
  at(x, y, z, ry = 0) { this.o.position.set(x, y, z); this.o.rotation.y = ry; return this; }
  look(y = 0, x = 0, z = 0) { this.h.rotation.set(x, y, z); return this; }
  mood(m, wow = 0) { const a = Math.abs(m); this.mouth.visible = wow < 0.3; this.mouthO.visible = wow >= 0.3; this.mouth.scale.set(0.9 + 0.35 * a, Math.max(0.12, a), 1); this.mouth.rotation.z = m >= 0 ? Math.PI : 0; this.mouth.position.y = m >= 0 ? -0.065 : -0.115; this.brows.forEach((b, i) => { b.rotation.z = Math.PI / 2 + (i ? -1 : 1) * (m < 0 ? 0.35 * a : -0.08); b.position.y = 0.095 + wow * 0.03; }); return this; }
  blink(T, k = 0) { const b = (T * 0.31 + k * 0.37) % 1; this.eyes.forEach((e) => (e.scale.y = b > 0.965 ? 0.006 : 0.034)); return this; }
}
export function cloud(g, p, s, m = mat(0xc3cee2, { roughness: 1 })) { const o = new THREE.Group(); o.position.copy(p); o.scale.setScalar(s); g.add(o); [[0, 0, 0, 0.6], [0.6, -0.08, 0.1, 0.45], [-0.62, -0.1, 0, 0.47], [0.22, 0.28, -0.1, 0.45], [-0.3, 0.2, 0.1, 0.4], [1.02, -0.2, 0, 0.27], [-1.05, -0.2, 0, 0.3]].forEach(([x, y, z, r]) => { add(o, SPH, m, V(x, y, z), null, V(r, r, r)).castShadow = false; }); return o; }
export function jag(geo, k, keep = () => false) { const p = geo.attributes.position, map = {}; for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)), key = [v.x, v.y, v.z].map((a) => Math.round(a * 1000) + 0).join(); if (keep(v)) continue; map[key] ??= [rnd() - 0.5, rnd() - 0.5, rnd() - 0.5]; const d = map[key]; p.setXYZ(i, v.x + d[0] * k, v.y + d[1] * k, v.z + d[2] * k); } geo.computeVertexNormals(); return geo; }
const beamT = () => tex(128, 512, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, "rgba(255,255,255,.95)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, w, h); x.globalCompositeOperation = "destination-in"; const q = x.createLinearGradient(0, 0, w, 0); q.addColorStop(0, "rgba(0,0,0,0)"); q.addColorStop(0.5, "rgba(0,0,0,1)"); q.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = q; x.fillRect(0, 0, w, h); });
let BT; export function beam(g, p, w, h, rz, color = 0xffe2a8, op = 0.2) { BT ??= beamT(); return ghost(add(g, new THREE.PlaneGeometry(w, h).translate(0, -h / 2, 0), new THREE.MeshBasicMaterial({ map: BT, color, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }), p, V(0, 0, rz))); }
export function dust(g, n, box, color = 0xffe2a8, size = 0.05) { const b = Array.from({ length: n }, () => [(rnd() - 0.5) * box.x, rnd() * box.y, (rnd() - 0.5) * box.z, rnd() * 6]), geo = new THREE.BufferGeometry(), a = new Float32Array(n * 3); geo.setAttribute("position", new THREE.BufferAttribute(a, 3));
  const dt = tex(64, 64, (x) => { const q = x.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, "#fff"); q.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = q; x.fillRect(0, 0, 64, 64); });
  const o = ghost(new THREE.Points(geo, new THREE.PointsMaterial({ map: dt, color, size, transparent: true, opacity: 0.6, depthWrite: false, blending: THREE.AdditiveBlending }))); o.frustumCulled = false; g.add(o);
  return (T) => { b.forEach((q, i) => { a[i * 3] = q[0] + Math.sin(T * 0.4 + q[3]) * 0.3; a[i * 3 + 1] = (q[1] + T * 0.12) % box.y; a[i * 3 + 2] = q[2]; }); geo.attributes.position.needsUpdate = true; }; }
// camera keys: [t, px,py,pz, lx,ly,lz, focusDistanceOffset?, roll?]; eased between keys, with a light handheld drift
export function camera(cam, T, keys, shake = 0.5) { let a = keys[0], b = keys[0]; for (const k of keys) { if (T >= k[0]) { a = b = k; } else { b = k; break; } } const e = a === b ? 0 : sm(T, a[0], b[0]), q = a.map((v, i) => lerp(v, b[i], e));
  cam.position.set(q[1] + Math.sin(T * 0.9) * 0.05 * shake, q[2] + Math.sin(T * 1.3 + 1) * 0.035 * shake, q[3]); cam.lookAt(q[4], q[5], q[6]); cam.rotateZ((q[7] || 0) + Math.sin(T * 0.7) * 0.003 * shake); }
const IG = {}; export function ico(name, m = GOLD) { // extruded 3D icon, 1 unit tall, centred
  if (!IG[name]) { if (!window.ICONS[name]) throw new Error("no icon " + name); const g = new THREE.ExtrudeGeometry(new SVGLoader().parse(window.ICONS[name]).paths.flatMap((p) => SVGLoader.createShapes(p)), { depth: 80, bevelEnabled: true, bevelThickness: 12, bevelSize: 6, bevelSegments: 2, curveSegments: 6 }); g.computeBoundingBox(); const b = g.boundingBox, c = b.getCenter(V()), z = b.getSize(V()), k = 1 / Math.max(z.x, z.y); g.translate(-c.x, -c.y, -c.z); g.scale(k, -k, k); const ix = g.index; if (!ix) { const p = g.attributes.position.array, n = p.length / 9; for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { const u = i * 9 + 3 + j, v = i * 9 + 6 + j, t = p[u]; p[u] = p[v]; p[v] = t; } } g.computeVertexNormals(); IG[name] = g; }
  const o = new THREE.Group(); add(o, IG[name], m); return o; }
