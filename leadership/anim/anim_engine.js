// Time-driven animation engine: window.setTime(t) draws the frame at t seconds.
(function () {
  const clamp = (x) => Math.max(0, Math.min(1, x));
  const eo = (x) => 1 - Math.pow(1 - x, 3);
  const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const eb = (x) => { const c = 1.70158, c3 = c + 1; return 1 + c3 * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const fmt = (v, comma) => (comma ? Math.round(v).toLocaleString("en-US") : String(Math.round(v)));

  const S = [...document.querySelectorAll(".scene")].map((el) => {
    const items = [...el.querySelectorAll("[data-a]")].map((e) => ({
      e, a: e.dataset.a, i: +e.dataset.i, n: +(e.dataset.n || 9999),
      cx: +e.dataset.cx, cy: +e.dataset.cy, cs: +e.dataset.cs,
      path: e.dataset.path ? JSON.parse(e.dataset.path) : null,
      shine: e.querySelector(":scope > .shine"), fades: [...e.querySelectorAll("[data-fade]")],
    }));
    const heroes = items.filter((x) => x.a === "hero");
    // hero cards stand to the right, vertically centred in the free area
    heroes.forEach((h) => { h.hx = 760; h.hy = 330; });
    const counters = [...el.querySelectorAll(".cnt")].map((c) => ({ c, to: +c.dataset.to, comma: c.dataset.comma === "1", i: +c.dataset.i }));
    const actives = items.filter((x) => ["node", "eg"].some((k) => x.e.classList.contains(k)) || x.a === "hero");
    return { el, start: +el.dataset.start, dur: +el.dataset.dur, items, counters, actives, cam: el.querySelector(".cam") };
  });

  const blobs = [...document.querySelectorAll(".blob")];
  const grid = document.getElementById("grid");
  const dust = [...document.querySelectorAll(".dust")].map((d, i) => ({ d, sx: (i * 373) % 1920, sy: (i * 619) % 1080, sp: 10 + ((i * 37) % 28), ph: i * 1.7, sc: 0.5 + ((i * 53) % 10) / 10 }));
  const prog = document.getElementById("prog");

  window.setTime = function (t) {
    // living background
    blobs.forEach((b, k) => {
      const x = [200, 1300, 900][k] + Math.sin(t * 0.07 + k * 2) * 260, y = [100, 500, 800][k] + Math.cos(t * 0.05 + k) * 160;
      b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
    });
    grid.style.transform = `translate(${((-t * 6) % 80).toFixed(1)}px,${((-t * 4) % 80).toFixed(1)}px)`;
    for (const d of dust) {
      const y = (d.sy - t * d.sp) % 1080, yy = y < 0 ? y + 1080 : y, x = d.sx + Math.sin(t * 0.35 + d.ph) * 40;
      d.d.style.transform = `translate(${x.toFixed(1)}px,${yy.toFixed(1)}px) scale(${d.sc})`;
      d.d.style.opacity = (0.3 + 0.35 * Math.sin(t * 0.8 + d.ph)).toFixed(3);
    }
    prog.style.width = ((100 * t) / window.TOTAL).toFixed(3) + "%";

    for (const s of S) {
      const lt = t - s.start;
      if (lt < 0 || lt >= s.dur) { s.el.style.display = "none"; continue; }
      s.el.style.display = "block";
      // whip in, fade out
      const tin = 1 - eo(clamp(lt / 0.55)), tout = 1 - clamp((s.dur - lt) / 0.3);
      s.el.style.opacity = (1 - tout).toFixed(3);
      s.cam.style.transform = `translateX(${(tin * 150 - tout * 80).toFixed(1)}px) scale(${(1 + 0.02 * lt / s.dur).toFixed(4)})`;
      s.cam.style.filter = tin > 0.002 || tout > 0.002 ? `blur(${((tin + tout) * 14).toFixed(2)}px)` : "none";

      // the element being explained right now gets the spotlight
      let act = null;
      for (const x of s.actives) if (lt >= x.i && (!act || x.i >= act.i)) act = x;

      for (const it of s.items) {
        const raw = (lt - it.i) / 0.8, p = clamp(raw), e = eo(p), b = eb(p), st = it.e.style;
        let tf = "", op = clamp(raw * 1.8);
        switch (it.a) {
          case "up": tf = `translateY(${((1 - e) * 50).toFixed(1)}px)`; break;
          case "word": tf = `perspective(900px) translateY(${((1 - e) * 60).toFixed(1)}px) rotateX(${((1 - e) * -85).toFixed(1)}deg)`; break;
          case "left": tf = `perspective(1400px) translateX(${((1 - e) * -220).toFixed(1)}px) rotateY(${((1 - e) * 35).toFixed(1)}deg)`; break;
          case "right": tf = `perspective(1400px) translateX(${((1 - e) * 220).toFixed(1)}px) rotateY(${((1 - e) * -35).toFixed(1)}deg)`; break;
          case "pop": tf = `perspective(1400px) translateY(${((1 - e) * 80).toFixed(1)}px) rotateX(${((1 - e) * -50).toFixed(1)}deg) scale(${(0.75 + 0.25 * b).toFixed(4)})`; break;
          case "grow": tf = `scaleY(${(0.03 + 0.97 * b).toFixed(4)})`; break;
          case "spin": tf = `rotate(${((1 - e) * -540).toFixed(1)}deg) scale(${b.toFixed(4)})`; break;
          case "sweep": tf = `scaleX(${e.toFixed(4)})`; break;
          case "ring": { const q = ((lt - it.i) % 2.4) / 2.4; const d = 40 + q * 900;
            st.width = st.height = d + "px"; st.marginLeft = st.marginTop = -d / 2 + "px"; op = lt < it.i ? 0 : 0.6 * (1 - q); break; }
          case "hero": {
            // enter big on the right, then fly into its slot in the list when the next block starts
            const m = eio(clamp((lt - it.n) / 0.85));
            const x = it.hx + (it.cx - it.hx) * m, y = it.hy + (it.cy - it.hy) * m, sc = 1 + (it.cs - 1) * m;
            tf = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) perspective(1400px) translateY(${((1 - e) * 90).toFixed(1)}px) rotateX(${((1 - e) * -40).toFixed(1)}deg) scale(${(sc * (0.8 + 0.2 * b)).toFixed(4)})`;
            it.fades.forEach((f) => (f.style.opacity = (1 - m).toFixed(3)));
            break; }
          case "climb": {
            // the marker jumps onto each new step
            let k = 0; while (k + 1 < it.path.length && lt >= it.path[k + 1].t) k++;
            const a = it.path[k], bb = it.path[Math.max(0, k - 1)], j = eio(clamp((lt - a.t) / 0.7));
            const x = bb.x + (a.x - bb.x) * j, y = bb.y + (a.y - bb.y) * j - Math.sin(Math.PI * j) * (k ? 120 : 0);
            tf = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${(0.6 + 0.4 * eb(clamp((lt - it.path[0].t) / 0.6))).toFixed(3)})`;
            op = clamp((lt - it.path[0].t) / 0.4); break; }
          case "line": {
            let w = 0; for (let k = 0; k < it.path.length; k++) { const prev = it.path[Math.max(0, k - 1)];
              if (lt >= it.path[k].t - 0.6) w = prev.x + (it.path[k].x - prev.x) * eio(clamp((lt - it.path[k].t + 0.6) / 0.6)); }
            st.width = w.toFixed(1) + "px"; op = 1; break; }
        }
        st.opacity = op.toFixed(3);
        if (it.a !== "ring" && it.a !== "line") st.filter = p < 1 && it.a !== "climb" ? `blur(${((1 - e) * 12).toFixed(2)}px)` : "none";
        if (it.shine) { const sp = clamp((lt - it.i - 0.4) / 0.9); it.shine.style.opacity = (sp > 0 && sp < 1 ? Math.sin(Math.PI * sp) : 0).toFixed(3);
          it.shine.style.transform = `translateX(${(-110 + 390 * sp).toFixed(1)}%) skewX(-18deg)`; }
        // spotlight glow on the element being explained
        if (s.actives.includes(it)) {
          let hl = it === act ? clamp((lt - it.i - 0.4) / 0.4) : 0;
          if (it.a === "hero" && lt > it.n) hl = 0;
          hl *= 1 - clamp((lt - (s.dur - 1.0)) / 0.5);
          st.setProperty("--hl", hl.toFixed(3));
          const nd = it.e.querySelector(".nd"); if (nd) nd.style.setProperty("--hl", hl.toFixed(3));
        }
        st.transform = tf;
      }
      for (const c of s.counters) {
        const q = eo(clamp((lt - c.i - 0.2) / 1.4));
        c.c.textContent = fmt(c.to * q, c.comma);
      }
    }
  };
  window.setTime(0);
})();
