"""Soft sound bed for the 3D academic video, timed to timeline.json:
whoosh per shot, a deep whoosh + chime per chapter gate, a soft pop per item, a quiet pad."""
import json, wave
import numpy as np
from pathlib import Path
H = Path(__file__).parent
T = json.load(open(H / "timeline.json"))["shots"]; total = T[-1]["end"]
SR = 48000; n = int(total * SR); out = np.zeros(n); rng = np.random.default_rng(5)
def lp(x, c):
    a = np.exp(-2 * np.pi * np.asarray(c) / SR) * np.ones_like(x); y = np.empty_like(x); acc = 0.0
    for k in range(len(x)): acc = (1 - a[k]) * x[k] + a[k] * acc; y[k] = acc
    return y
def whoosh(d, lo, hi):
    L = int(d * SR); t = np.linspace(0, 1, L); sw = lo + hi * np.sin(np.pi * t); w = lp(lp(rng.standard_normal(L), sw), sw * 1.2)
    return w * np.sin(np.pi * t) ** 2 / np.abs(w).max()
def place(sig, t, g):
    i = int(max(0, t) * SR); sig = sig[: max(0, n - i)]; out[i:i + len(sig)] += sig * g
W1, W2 = whoosh(0.9, 300, 2200), whoosh(1.8, 80, 900)
tt = np.arange(int(2.5 * SR)) / SR
chime = sum(a * np.sin(2 * np.pi * f * tt) for f, a in [(659.25, 1), (987.77, .6), (1318.5, .35)]) * np.exp(-tt * 2.2); chime /= np.abs(chime).max()
pt = np.arange(int(0.16 * SR)) / SR; pop = np.sin(2 * np.pi * np.cumsum(520 * np.exp(-pt * 6)) / SR) * np.exp(-pt * 38); pop /= np.abs(pop).max()
for s in T:
    if s["type"] == "gate" or s.get("k") == 5:
        place(W2, s["start"] + 0.05, 0.2); place(chime, s["start"] + 1.35, 0.08)
    else:
        place(W1, s["start"] - 0.45, 0.08)
    for it in s.get("itemTimes") or []: place(pop, s["start"] + it, 0.05)
ts = np.arange(n) / SR
pad = sum(a * np.sin(2 * np.pi * f * ts) for f, a in [(110, 1), (164.81, .6), (220, .5), (329.63, .25)]); pad /= np.abs(pad).max()
out += pad * 0.028 * np.minimum(1, np.minimum(ts / 4, (total - ts) / 4)).clip(0, 1)
out *= 0.5 / max(0.5, np.abs(out).max())
st = np.repeat((out * 32767).astype(np.int16)[:, None], 2, axis=1)
with wave.open(str(H / "sfx.wav"), "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(st.tobytes())
print("sfx", round(total, 1), "s")
