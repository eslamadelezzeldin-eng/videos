// still pictures for the channel, one every 10 seconds: 0 cover, 1 logo, 2 logo with the slogan
export const END = 40, SUMS = [];
const P = (n, p, o = {}) => ({ n, p, ...o }), I = (n, x, y, z, c, s = 1.4, rz = 0) => P(n, [x, y, z], { c, s, rz }), B = (k, x, y, z, r = 0.4) => P("bit", [x, y, z], { o: { k, r }, r: k === 2 ? 0.35 : 0.6 + x, rx: k === 1 ? 0.5 : 0, rz: k === 2 ? x * 0.14 : 0 }), AMB = 0xe79a35;
// symbols burst out from behind the name
const COVER = [I("FaCrown", 0, 7.1, -3, "gold", 2), I("FaLightbulb", -3.9, 6.4, -3, "yel", 1.9, 0.18), I("FaChartBar", 3.9, 6.4, -3, "teal", 1.9, -0.14), I("FaRocket", -8, 5.9, -3, "coral", 1.9, 0.2), I("FaPalette", 8, 5.9, -3, "purple", 1.9, -0.2),
  I("FaBrain", -8.4, 3, 0, "purple", 1.7, 0.12), I("FaGlobe", 8.4, 3, 0, "blue", 1.7, -0.1), I("FaBook", -9.75, 1.0, 0.2, "teal", 1.35, 0.16), I("FaCog", 9.75, 1.0, 0.2, "gold", 1.4), I("FaCoins", -7.5, 0.7, 1.4, "gold", 1.1, 0.1), I("FaFlask", 7.5, 0.8, 1.4, "coral", 1.2, -0.12),
  B(0, -6, 4.8, -2, 0.42), B(1, 6, 4.8, -2, 0.42), B(2, -2, 5.1, -2, 0.42), B(0, 2, 5.1, -2, 0.36), B(1, -10.9, 4.4, -1, 0.42), B(2, 10.9, 4.4, -1, 0.42), B(2, -10, 7.6, -3, 0.5), B(0, 10.6, 7.6, -3, 0.5), B(1, -5.9, 8.1, -4, 0.46), B(2, 5.9, 8.1, -4, 0.46),
  B(0, -5.6, 0.45, 5, 0.4), B(1, 5.6, 0.45, 5, 0.4), B(2, -2.6, 0.4, 7.4, 0.34), B(0, 2.6, 0.35, 7.4, 0.3)];
const RING = (y) => [I("FaLightbulb", -3.5, y, -2, "yel", 1.55, 0.28), I("FaCrown", 0, y + 1.05, -2, "gold", 1.7), I("FaChartBar", 3.6, y, -2, "teal", 1.5, -0.25)];
const S = [
  { at: 0, e: ["brand", { cy: 0.48 }], cam: [[0, 0, 2.7, 17, 0, 2.32, 0]], p: [P("word", [3.95, 0.55, 0], { o: { t: "a", w: 4.55, c: AMB } }), P("word", [-2.55, 0.55, 0], { o: { t: "b", w: 7.75, c: AMB } }), P("slogan", [0, -0.1 + 0.12, 2.1], { o: { w: 7.9 } }), ...COVER] },
  { at: 10, e: ["brand", { cy: 0.5 }], cam: [[0, 0, 3.2, 15.5, 0, 4.35, 0]], p: [P("word", [0, 2.75, 0], { o: { t: "a", w: 6.7, c: AMB } }), P("word", [0, 0.3, 0.5], { o: { t: "b", w: 9, c: AMB } }), ...RING(7.35)] },
  { at: 20, e: ["brand", { cy: 0.5 }], cam: [[0, 0, 3.2, 15.5, 0, 4.2, 0]], p: [P("word", [0, 3.45, 0], { o: { t: "a", w: 6, c: AMB } }), P("word", [0, 1.35, 0.5], { o: { t: "b", w: 8.2, c: AMB } }), P("slogan", [0, 0.02, 1.4], { o: { w: 7 } }), ...RING(7.45)] }];
S.forEach((q, i) => { q.id = i; q.tr = "none"; q.dof = 0.00005; }); export const SHOTS = S;
