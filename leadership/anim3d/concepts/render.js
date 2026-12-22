const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => { const out = process.argv[2], b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on("pageerror", (e) => console.error("PAGE ERROR", e.message));
  fs.writeFileSync(path.join(out, "c.html"), '<body style="margin:0"><script src="concepts.js"></script>'); await p.goto("file://" + path.join(out, "c.html")); await p.waitForFunction(() => window.ready);
  for (const k of process.argv.slice(3)) { await p.evaluate((k) => draw(k), k); await p.screenshot({ path: path.join(out, `c_${k}.png`) }); } await b.close(); })();
