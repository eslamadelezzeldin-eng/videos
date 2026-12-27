// still pictures for the channel, one every 10 seconds: 0 cover, 1 logo (name), 2 logo with slogan, 3 small mark, 4-7 cut-outs on black and white
export const END = 90, SUMS = [];
const P = (n, p, o = {}) => ({ n, p, ...o }), G = (t, y, w, z = 0) => P("logo", [0, y, z], { o: { t, w } }), Y = (n, x, y, z, s = 1.2) => P("sym", [x, y, z], { o: { n, s } });
const NAMES = ["FaLandmark", "FaBrain", "FaGlobeAfrica", "FaBookOpen", "FaFlask", "FaBalanceScale", "FaChartLine", "FaChessKnight", "FaMicroscope", "FaPalette", "FaLightbulb", "FaAtom"], pw = (v) => Math.sign(v) * Math.abs(v) ** 0.86;
const SYM = NAMES.map((n, i) => { const t = ((165 - i * 30) * Math.PI) / 180; return Y(n, pw(Math.cos(t)) * 8.75, pw(Math.sin(t)) * 3.88, -1.62, 1); });
const cam = [[0, 0, -1.3, 15.5, 0, 1.16, 0]], R = (r) => ["rings", { rx: r, ry: r, sx: 0.75, sy: 0.75, n: 5, pow: 1 }];
const S = [
  { e: ["rings", {}], cam: [[0, 0, -1.3, 17, 0, 1.25, 0]], p: [G("line", -0.1, 11.9), P("slogan", [0, -1.56, 0.4], { o: { w: 7.4 } }), ...SYM] },
  { e: R(5.2), cam, p: [G("stack", -1.75, 7.5)] },
  { e: R(5.2), cam, p: [G("stack", -0.95, 6.7), P("slogan", [0, -3.05, 0.6], { o: { w: 6.4 } })] },
  { e: R(5.2), cam, p: [G("sh", -0.6, 5.6)] },
  ...[0, 0xffffff].map((c) => ({ e: ["flat", { c }], cam: [[0, 0, -1.3, 17, 0, 1.25, 0]], p: [G("line", 0.3, 17), P("slogan", [0, -1.9, 0.4], { o: { w: 10.5 } })] })),
  ...[0, 0xffffff].map((c) => ({ e: ["flat", { c }], cam, p: [G("stack", -1.6, 9.2)] }))];
S.forEach((q, i) => { q.at = i * 10; q.id = i; q.tr = "none"; q.dof = 0; }); export const SHOTS = S;
