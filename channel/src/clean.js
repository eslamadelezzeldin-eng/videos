// clean.js <film folder> <pixel ratio> <out prefix> t... : film frames with every caption hidden, for thumbnails
const { chromium } = require("playwright"), path = require("path");
(async () => { const [dir, pr, out, ...ts] = process.argv.slice(2), b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: +pr })).newPage(); await p.goto("file://" + path.resolve(dir, "video.html") + "?pr=" + pr); await p.waitForFunction(() => window.setTime, null, { timeout: 60000 });
  await p.addStyleTag({ content: "body *{visibility:hidden!important} canvas{visibility:visible!important}" });
  for (const t of ts) { await p.evaluate((t) => setTime(t), +t); await p.screenshot({ path: `${out}_${t}.${process.env.PNG ? "png" : "jpg"}`, ...(process.env.PNG ? {} : { type: "jpeg", quality: 94 }) }); } await b.close(); })();
