// Builds the slide deck: cover + 9 parts × 6 slides, Egyptian script in speaker notes.
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");
const content = require("./content.js");

const HEX = {
  bg: "FFFFFF", ink: "15171F", surface: "F2F3F7", amber: "F5A623",
  amberDeep: "B4690E", muted: "5B6275", teal: "1F8A80",
};
const THEME = {
  name: "Leadership Light",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.ink, lt1: HEX.bg, dk2: HEX.muted, lt2: HEX.surface,
    accent1: HEX.amberDeep, accent2: HEX.amber, accent3: HEX.teal, accent4: "E86A5C",
    accent5: "8E7CF0", accent6: "6FCF97", hlink: HEX.amber, folHlink: HEX.teal,
  },
};

const iconCache = {};
async function icon(name, color, size = 256) {
  const key = name + color + size;
  if (iconCache[key]) return iconCache[key];
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(fa[name], { color: "#" + color, size: String(size) })
  );
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return (iconCache[key] = "image/png;base64," + buf.toString("base64"));
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = content.title;
  pres.author = content.author;
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const W = 13.333, M = 0.6;

  // ── influence-ripple motif (concentric rings) placed on layouts
  const rings = (cx, cy, color) =>
    [1.2, 2.2, 3.2, 4.2].map((r, i) => ({
      ellipse: {
        x: cx - r, y: cy - r, w: r * 2, h: r * 2,
        fill: { type: "none" },
        line: { color, width: 1.25, transparency: 55 + i * 10 },
      },
    }));

  const footer = (dark) => [
    { placeholder: { options: { name: "part", type: "body", align: "left", x: M, y: 6.85, w: 8, h: 0.35, fontSize: 11, color: dark ? C.text1 : C.text2, margin: 0, valign: "middle" }, text: "" } },
  ];

  pres.defineSlideMaster({
    title: "COVER",
    background: { color: HEX.bg },
    objects: [
      ...rings(W - 1.2, 1.0, HEX.amber),
      { placeholder: { options: { name: "kicker", type: "body", align: "left", x: M, y: 1.6, w: 9, h: 0.45, fontSize: 16, bold: true, color: C.accent1, charSpacing: 4, margin: 0 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", align: "left", x: M, y: 2.15, w: 12, h: 2.0, fontSize: 50, bold: true, color: C.text1, margin: 0, valign: "top" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", align: "left", x: M, y: 4.3, w: 10, h: 1.6, fontSize: 22, color: C.text2, margin: 0, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: HEX.bg },
    objects: [
      ...rings(W - 0.2, 7.3, HEX.amber),
      { placeholder: { options: { name: "kicker", type: "body", align: "left", x: M, y: 0.45, w: 9, h: 0.4, fontSize: 13, bold: true, color: C.accent1, charSpacing: 3, margin: 0 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", align: "left", x: M, y: 0.85, w: 12.1, h: 0.9, fontSize: 34, bold: true, color: C.text1, margin: 0, valign: "middle" }, text: "" } },
      ...footer(false),
    ],
    slideNumber: { x: W - 1.3, y: 6.85, w: 0.7, h: 0.35, fontSize: 11, color: HEX.muted, align: "right" },
  });
  pres.defineSlideMaster({
    title: "STATEMENT",
    background: { color: HEX.bg },
    objects: [
      ...rings(W - 0.2, 7.3, HEX.amber),
      { placeholder: { options: { name: "kicker", type: "body", align: "left", x: 2.6, y: 0.95, w: 10, h: 0.4, fontSize: 14, bold: true, color: C.accent1, charSpacing: 3, margin: 0 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", align: "left", x: 2.6, y: 1.35, w: 10.1, h: 1.45, fontSize: 38, bold: true, color: C.text1, margin: 0, valign: "top" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", align: "left", x: 2.6, y: 2.95, w: 10.1, h: 1.1, fontSize: 19, color: C.text2, margin: 0, valign: "top" }, text: "" } },
      ...footer(false),
    ],
    slideNumber: { x: W - 1.3, y: 6.85, w: 0.7, h: 0.35, fontSize: 11, color: HEX.muted, align: "right" },
  });
  pres.defineSlideMaster({
    title: "STATEMENT_A",
    background: { color: HEX.amber },
    objects: [
      ...rings(W - 0.2, 7.3, HEX.ink),
      { placeholder: { options: { name: "kicker", type: "body", align: "left", x: 2.6, y: 0.95, w: 10, h: 0.4, fontSize: 14, bold: true, color: C.text1, charSpacing: 3, margin: 0 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", align: "left", x: 2.6, y: 1.35, w: 10.1, h: 1.45, fontSize: 38, bold: true, color: C.text1, margin: 0, valign: "top" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", align: "left", x: 2.6, y: 2.95, w: 10.1, h: 1.1, fontSize: 19, color: C.text1, margin: 0, valign: "top" }, text: "" } },
      ...footer(true),
    ],
    slideNumber: { x: W - 1.3, y: 6.85, w: 0.7, h: 0.35, fontSize: 11, color: HEX.ink, align: "right" },
  });

  pres.defineSlideMaster({
    title: "CONTENT_A",
    background: { color: HEX.amber },
    objects: [
      ...rings(W - 0.2, 7.3, HEX.ink),
      { placeholder: { options: { name: "kicker", type: "body", align: "left", x: M, y: 0.45, w: 9, h: 0.4, fontSize: 13, bold: true, color: C.text1, charSpacing: 3, margin: 0 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", align: "left", x: M, y: 0.85, w: 12.1, h: 0.9, fontSize: 34, bold: true, color: C.text1, margin: 0, valign: "middle" }, text: "" } },
      ...footer(true),
    ],
    slideNumber: { x: W - 1.3, y: 6.85, w: 0.7, h: 0.35, fontSize: 11, color: HEX.ink, align: "right" },
  });

  // ── cover
  {
    const s = pres.addSlide({ masterName: "COVER" });
    s.addText("JOHN C. MAXWELL · 9 PARTS", { placeholder: "kicker" });
    s.addText(content.title, { placeholder: "title" });
    s.addText(content.subtitle + "\nThe whole journey in 9 parts", { placeholder: "body" });
    s.addImage({ data: await icon("FaCrown", HEX.amberDeep), x: W - 1.8, y: 0.4, w: 1.2, h: 1.2, objectName: "Cover icon" });
    s.addNotes(content.intro.say);
  }

  const circleIcon = async (s, name, x, y, d, fill, fg) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: "Icon circle" });
    const p = d * 0.25;
    s.addImage({ data: await icon(name, fg), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, objectName: "Icon" });
  };

  const pointCards = (s, pts, x, y, w, h, onAmber) => {
    const gap = 0.3, cw = (w - gap * (pts.length - 1)) / pts.length;
    pts.forEach((pt, i) => {
      const cx = x + i * (cw + gap);
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y, w: cw, h, rectRadius: 0.12, fill: { color: onAmber ? HEX.bg : HEX.surface }, line: { type: "none" }, objectName: `Point ${i + 1}` });
      s.addText(
        [
          { text: pt.h, options: { fontSize: 17, bold: true, color: C.text1, breakLine: true } },
          { text: pt.d, options: { fontSize: 14, color: C.text2 } },
        ],
        { x: cx + 0.22, y: y + 0.18, w: cw - 0.44, h: h - 0.36, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 6 }
      );
    });
  };

  for (let pi = 0; pi < content.parts.length; pi++) {
    const part = content.parts[pi];
    const partLabel = `PART ${pi + 1} · ${part.title}  |  ${part.chapters}`;
    const section = `Part ${pi + 1}: ${part.title}`;
    pres.addSection({ title: section });

    for (const [si, sd] of part.slides.entries()) {
      const L = sd.layout;
      // first slide of every part sits on an amber background
      const op = si === 0;
      const SURF = op ? HEX.bg : HEX.surface, HIFILL = op ? HEX.ink : HEX.amber;
      const HITXT = op ? C.background1 : C.text1, NUM = op ? C.text1 : C.accent1;
      const master = (L === "statement" ? "STATEMENT" : "CONTENT") + (op ? "_A" : "");
      const s = pres.addSlide({ masterName: master, sectionTitle: section });
      s.addText(sd.kicker.toUpperCase(), { placeholder: "kicker" });
      s.addText(sd.title, { placeholder: "title" });
      s.addText(partLabel, { placeholder: "part" });
      const blocks = sd.items || sd.points || [sd.left, sd.right];
      s.addNotes([sd.lead, ...blocks.map((b) => b.say)].join("\n\n"));

      if (L === "statement") {
        s.addText(sd.body, { placeholder: "body" });
        await circleIcon(s, sd.icon, M + 0.1, 1.0, 1.5, op ? HEX.ink : HEX.amber, op ? HEX.amber : HEX.ink);
        if (sd.points) pointCards(s, sd.points, 2.6, 4.3, 10.1, 2.2, op);
        continue;
      }

      const top = 2.05, bottom = 6.55;
      if (L === "list") {
        const n = sd.items.length;
        const rowH = Math.min(1.05, (bottom - top) / n);
        for (let i = 0; i < n; i++) {
          const it = sd.items[i], y = top + i * rowH;
          s.addShape(pres.shapes.OVAL, { x: M, y: y + 0.08, w: 0.6, h: 0.6, fill: { color: SURF }, line: { color: op ? HEX.ink : HEX.amber, width: 1.5 }, objectName: `Number ${i + 1}` });
          s.addText(String(i + 1), { x: M, y: y + 0.08, w: 0.6, h: 0.6, align: "center", valign: "middle", fontSize: 18, bold: true, color: NUM, margin: 0, isTextBox: true, fontFace: THEME.headFontFace });
          const runs = [{ text: it.h, options: { bold: true, fontSize: 20, color: C.text1, breakLine: !!it.d } }];
          if (it.d) runs.push({ text: it.d, options: { fontSize: 15, color: C.text2 } });
          s.addText(runs, { x: M + 0.85, y, w: 7.9, h: rowH - 0.05, valign: "middle", margin: 0, isTextBox: true, objectName: `Item ${i + 1}` });
        }
        await circleIcon(s, sd.icon, 9.85, 2.55, 2.6, SURF, HEX.amberDeep);
      } else if (L === "steps") {
        const n = sd.items.length, gap = 0.18;
        const w = (W - 2 * M - gap * (n - 1)) / n;
        for (let i = 0; i < n; i++) {
          const it = sd.items[i];
          const h = 2.0 + (2.4 * i) / (n - 1);
          const x = M + i * (w + gap), y = bottom - h;
          const hi = i === n - 1;
          s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: hi ? HIFILL : SURF }, line: { type: "none" }, objectName: `Step ${i + 1}` });
          s.addText(
            [
              { text: String(i + 1).padStart(2, "0"), options: { fontSize: 28, bold: true, color: hi ? (op ? C.accent2 : C.text1) : C.accent1, fontFace: THEME.headFontFace, breakLine: true } },
              { text: it.h, options: { fontSize: 17, bold: true, color: hi ? HITXT : C.text1, breakLine: true } },
              { text: it.d, options: { fontSize: 13, color: hi ? HITXT : C.text2 } },
            ],
            { x: x + 0.18, y: y + 0.15, w: w - 0.36, h: h - 0.3, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 4 }
          );
        }
      } else if (L === "grid") {
        const n = sd.items.length;
        const cols = n === 4 ? 2 : n === 6 ? 3 : 5, rows = Math.ceil(n / cols), gap = 0.25;
        const cw = (W - 2 * M - gap * (cols - 1)) / cols, ch = (bottom - top - gap * (rows - 1)) / rows;
        for (let i = 0; i < n; i++) {
          const it = sd.items[i], r = Math.floor(i / cols), c = i % cols;
          const x = M + c * (cw + gap), y = top + r * (ch + gap);
          s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: cw, h: ch, rectRadius: 0.12, fill: { color: SURF }, line: { type: "none" }, objectName: `Card ${i + 1}` });
          const runs = [
            { text: String(i + 1).padStart(2, "0"), options: { fontSize: n > 6 ? 18 : 22, bold: true, color: C.accent1, fontFace: THEME.headFontFace, breakLine: true } },
            { text: it.h, options: { fontSize: n > 6 ? 17 : 20, bold: true, color: C.text1, breakLine: !!it.d } },
          ];
          if (it.d) runs.push({ text: it.d, options: { fontSize: n > 6 ? 14 : 15, color: C.text2 } });
          s.addText(runs, { x: x + 0.25, y: y + 0.2, w: cw - 0.5, h: ch - 0.4, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 4 });
        }
      } else if (L === "compare") {
        const gap = 0.9, cw = (W - 2 * M - gap) / 2, ch = bottom - top;
        const sides = [[sd.left, false], [sd.right, true]];
        for (let i = 0; i < 2; i++) {
          const [it, hi] = sides[i];
          const x = M + i * (cw + gap);
          s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: top, w: cw, h: ch, rectRadius: 0.15, fill: { color: hi ? HIFILL : SURF }, line: { type: "none" }, objectName: hi ? "Right card" : "Left card" });
          s.addText(
            [
              { text: it.h, options: { fontSize: 28, bold: true, color: hi ? HITXT : C.text1, fontFace: THEME.headFontFace, breakLine: true } },
              { text: it.d.split(" · ").join("\n"), options: { fontSize: 20, color: hi ? HITXT : C.text2 } },
            ],
            { x: x + 0.45, y: top + 0.4, w: cw - 0.9, h: ch - 0.8, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 10 }
          );
        }
        const vx = M + cw + gap / 2 - 0.45;
        s.addShape(pres.shapes.OVAL, { x: vx, y: top + ch / 2 - 0.45, w: 0.9, h: 0.9, fill: { color: HEX.bg }, line: { color: HEX.amber, width: 2 }, objectName: "VS badge" });
        s.addText("VS", { x: vx, y: top + ch / 2 - 0.45, w: 0.9, h: 0.9, align: "center", valign: "middle", fontSize: 18, bold: true, color: C.accent1, margin: 0, isTextBox: true });
      } else if (L === "stat") {
        const long = sd.stat.length > 6;
        s.addText(sd.stat, { x: M, y: top - 0.1, w: 9.5, h: 1.6, fontSize: long ? 60 : 100, bold: true, color: op ? C.text1 : C.accent1, fontFace: THEME.headFontFace, margin: 0, valign: "middle", isTextBox: true, objectName: "Big stat" });
        s.addText(sd.body, { x: M, y: top + 1.6, w: 9.3, h: 0.95, fontSize: 18, color: C.text1, margin: 0, valign: "top", isTextBox: true });
        await circleIcon(s, sd.icon, 10.6, 1.9, 2.0, op ? HEX.ink : HEX.surface, op ? HEX.amber : HEX.amberDeep);
        if (sd.points) pointCards(s, sd.points, M, top + 2.7, 12.1, 1.8, op);
      }
    }
  }

  const out = process.argv[2] || "Leadership_9_Parts.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
