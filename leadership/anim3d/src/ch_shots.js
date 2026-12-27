// still pictures for the channel (one picture every 10 seconds): 0 banner
export const END = 40, SUMS = [];
const A = (w, x, z, r, po, m = 0.9) => ({ w: w === "h" ? undefined : w, k: [[0, x, z, r, po, m]] }), P = (n, p, o = {}) => ({ n, p, ...o }), I = (n, x, y, z, c, s = 1.2) => P(n, [x, y, z], { c, s }), B = (k, x, y, z, r = 0.4) => P("bit", [x, y, z], { o: { k, r }, r: 0.5 + x });
const S = [{ at: 0, e: ["brand"], dof: 0.00006, cam: [[0, 0, 2.6, 17, 0, 2.3, 0]],
  c: [A("h", -7.7, 1, 0.35, "present"), A("l", -9.2, 0.4, 0.5, "wave"), A("a", 7.7, 1, -0.35, "pointL"), A("y", 9.3, 0.2, -0.45, "hips"), A("d", -10.6, -0.4, 0.55, "clap"), A("e", 10.5, -0.5, -0.5, "wave")],
  p: [P("name", [0, 0, 0], { o: { w: 12.8 } }), I("FaLightbulb", -4.2, 5.2, -2, "gold", 1.5), I("FaChartBar", 4.4, 5.3, -2, "teal", 1.5), I("FaCrown", 0.1, 6.1, -2.4, "coral", 1.5), I("FaBrain", 8.6, 5, -2, "purple", 1.4), I("FaGlobe", -8.6, 5, -2, "blue", 1.4), B(0, -6.4, 4, -1), B(1, 6.6, 3.9, -1), B(2, 2.4, 4.4, -1.6), B(1, -1.9, 4.4, -1.6, 0.34), B(0, 11, 4.2, -2), B(2, -10.9, 4.2, -2)] }];
S.forEach((q, i) => { q.id = i; q.tr = "none"; }); export const SHOTS = S;
