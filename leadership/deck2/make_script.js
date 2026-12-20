// Checks narration against the detected blocks and writes the timed recording script.
const fs = require("fs");
const N = require("./narration.js");
const B = JSON.parse(fs.readFileSync(__dirname + "/blocks.json", "utf8"));
const RATE = 2.45, GAP = 0.7;
const segDur = (t) => t.split(/\s+/).length / RATE + GAP;
const fmt = (s) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
let t = 0, md = "", bad = [], words = 0;
md += "# سكريبت فيديو: Developing the Leader Within You (بريزنتيشن الجروب)\n\n";
for (const s of B) {
  const n = N[s.slide];
  let blocks = s.blocks;
  if (n.order) blocks = n.order.map((i) => s.blocks[i - 1]);
  if (n.blocks.length !== blocks.length) bad.push(`slide ${s.slide}: ${n.blocks.length} lines for ${blocks.length} blocks`);
  md += `### [${fmt(t)}] Slide ${s.slide}\n\n- **[${fmt(t)}] بداية السلايد:** ${n.lead}\n`;
  t += segDur(n.lead) + 0.6; words += n.lead.split(/\s+/).length;
  n.blocks.forEach((x, i) => {
    // the block's English heading: first line of its first real text part, never cut mid-word
    const parts = (blocks[i] ? blocks[i].text : "").split(" / ").map((p) => p.trim())
      .filter((p) => p && !/^(\d+|LEVEL \d+|KEY IDEA|WHAT WE SEE|WHAT LEADERS CAN DO)$/.test(p));
    let label = n.labels ? n.labels[i] : (parts[0] || "").split("\n")[0].split(" ↔ ")[0].trim();
    if (label.length > 70) label = label.slice(0, label.lastIndexOf(" ", 70)) + " …";
    md += `- **[${fmt(t)}] ${label}:** ${x}\n`;
    t += segDur(x); words += x.split(/\s+/).length;
  });
  md += "\n";
}
const head = `**المدة المتوقعة:** حوالي ${Math.round(t / 60)} دقيقة · **الكتابة على الشاشة:** إنجليزي (البريزنتيشن زي ما هو) · **التعليق:** مصري\n\n` +
  "> كل سلايد بيبدأ بفقرة، وبعدها كل فقرة بتتقال وقت ما البلوك المكتوب اسمه قدامها بيظهر.\n" +
  "> سجّل بنفس الترتيب، وسيب سكتة صغيرة بين كل فقرة والتانية. التوقيتات تقريبية، وأنا هظبط ظهور كل بلوك على صوتك.\n\n";
md = md.replace("\n\n", "\n\n" + head);
fs.writeFileSync(__dirname + "/Script_Deck_AR.md", md);
console.log(bad.length ? bad.join("\n") : "all slides match", "| words", words, "| est", fmt(t));
