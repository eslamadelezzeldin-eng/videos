// Renders build/video.html to MP4 frame by frame (deterministic, 25 fps).
//   node render.js stills t1 t2 ...        → build/still_<t>.jpg (QA)
//   node render.js segment <i> <n>          → build/seg_<i>.mp4 (frames split across n workers)
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const path = require("path");

const FPS = 25;
const B = process.env.VIDEO_DIR || path.join(__dirname, "build");

async function open() {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto("file://" + path.join(B, "video.html"));
  await page.evaluate(() => document.fonts.ready);
  const total = await page.evaluate(() => window.TOTAL);
  return { browser, page, total };
}

(async () => {
  const [mode, ...args] = process.argv.slice(2);
  const { browser, page, total } = await open();
  if (mode === "stills") {
    for (const a of args) {
      await page.evaluate((t) => setTime(t), +a);
      await page.screenshot({ path: path.join(B, `still_${a}.jpg`), type: "jpeg", quality: 85 });
    }
  } else if (mode === "segment" || mode === "range") {
    // segment <i> <n>: i-th of n equal parts; range <i> <from_s> <to_s>: a time window
    const i = +args[0];
    const frames = Math.round(total * FPS);
    let f0, f1;
    if (mode === "segment") { const per = Math.ceil(frames / +args[1]); f0 = i * per; f1 = Math.min(frames, f0 + per); }
    else { f0 = Math.round(+args[1] * FPS); f1 = Math.min(frames, Math.round(+args[2] * FPS)); }
    const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-",
      "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", String(FPS), path.join(B, `seg_${i}.mp4`)],
      { stdio: ["pipe", "inherit", "inherit"] });
    for (let f = f0; f < f1; f++) {
      await page.evaluate((t) => setTime(t), f / FPS);
      const buf = await page.screenshot({ type: "jpeg", quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
      if ((f - f0) % 500 === 0) console.log(`seg ${i}: ${f - f0}/${f1 - f0}`);
    }
    ff.stdin.end();
    await new Promise((r) => ff.on("close", r));
    console.log(`seg ${i} done`);
  }
  await browser.close();
})();
