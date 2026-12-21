// renders short windows at every frame and reports the brightest value of the icon corner and frame mean: flashtest.js from:to ...
const { chromium } = require("playwright"), path = require("path");
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on("pageerror", (e) => console.error("PAGE ERROR", e.message));
  await p.goto("file://" + path.join(process.env.VIDEO_DIR, "video.html")); await p.waitForFunction(() => typeof window.setTime === "function");
  for (const w of process.argv.slice(2)) { const [f, t] = w.split(":").map(Number);
    const r = await p.evaluate(([f, t]) => { const c = document.createElement("canvas"); c.width = 192; c.height = 108; const x = c.getContext("2d", { willReadFrequently: true }), out = [];
      for (let k = Math.round(f * 25); k <= t * 25; k++) { setTime(k / 25); x.drawImage(document.querySelector("canvas"), 0, 0, 192, 108); const d = x.getImageData(0, 0, 192, 108).data; let s = 0, hot = 0; for (let i = 0; i < d.length; i += 4) { const y = 0.3 * d[i] + 0.59 * d[i + 1] + 0.11 * d[i + 2]; s += y; if (y > 235) hot++; } out.push([k / 25, +(s / (192 * 108)).toFixed(1), hot]); } return out; }, [f, t]);
    const m = r.map((a) => a[1]); console.log(w, "mean", Math.min(...m), "-", Math.max(...m), "| biggest jump in 3 frames", Math.max(...m.slice(3).map((v, i) => Math.abs(v - m[i]))).toFixed(1), "| most blown-out px", Math.max(...r.map((a) => a[2])), "of 20736"); }
  await b.close();
})();
