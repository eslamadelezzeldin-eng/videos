"""Synthesizes a soft sound bed for the video, timed to the animation in build/video.html.

- very quiet ambient pad under the whole video (fades in/out)
- gentle airy "whoosh" on each scene change, a little fuller on part cards
- soft low "pop" when a main item (list row, card, step, point, icon) appears
Everything is kept well below speech level so a voice-over sits clearly on top.
Output: build/sfx.wav (48 kHz stereo).
"""
import re
import wave
from pathlib import Path

import numpy as np

SR = 48000
import sys
B = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "build"
html = (B / "video.html").read_text()

# ── collect timing events from the page
sections = re.findall(r'<section class="scene([^"]*)" data-start="([\d.]+)" data-dur="([\d.]+)"[^>]*>(.*?)</section>', html, re.S)
total = max(float(s) + float(d) for _, s, d, _ in sections)
whooshes, pops = [], []
MAIN = ("row", "gcard", "step", "pt", "cside", "bigicon", "sideicon", "vs", "bignum", "crown", "tok")
for kind, start, dur, body in sections:
    start = float(start)
    whooshes.append((start, 1.0 if "k-card" in kind or "k-intro" in kind or "k-outro" in kind else 0.6))
    for cls, i in re.findall(r'class="([^"]*)" data-a="[^"]*" data-i="([\d.]+)"', body):
        if cls.split()[0] in MAIN:
            pops.append(start + float(i))

n = int(total * SR) + SR
out = np.zeros((n, 2), dtype=np.float64)
rng = np.random.default_rng(7)


def place(sig, t, gain, pan=0.0):
    i = int(t * SR)
    if i >= n:
        return
    sig = sig[: n - i]
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    out[i : i + len(sig), 0] += sig * gain * l
    out[i : i + len(sig), 1] += sig * gain * r


def lowpass(x, cutoff):
    # one-pole low-pass (cutoff may be an array for sweeps)
    a = np.exp(-2 * np.pi * np.asarray(cutoff) / SR) * np.ones_like(x)
    y = np.empty_like(x)
    acc = 0.0
    for k in range(len(x)):
        acc = (1 - a[k]) * x[k] + a[k] * acc
        y[k] = acc
    return y


# whoosh: filtered noise with a rising-then-falling cutoff, slow bell envelope
wl = int(0.9 * SR)
tt = np.linspace(0, 1, wl)
env = np.sin(np.pi * tt) ** 2
sweep = 300 + 2200 * np.sin(np.pi * tt)
whoosh = lowpass(rng.standard_normal(wl), sweep)
whoosh = lowpass(whoosh, sweep * 1.2)
whoosh *= env / (np.abs(whoosh).max() + 1e-9)

# pop: short, warm sine blip with a little pitch drop and fast decay
pl = int(0.16 * SR)
pt = np.arange(pl) / SR
freq = 520 * np.exp(-pt * 6)
pop = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-pt * 38)
pop[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))  # soft attack, no click
pop /= np.abs(pop).max()

for t, g in whooshes:
    place(whoosh, max(0.0, t - 0.45), 0.10 * g, pan=rng.uniform(-0.3, 0.3))
for t in pops:
    place(pop, t, 0.07, pan=rng.uniform(-0.25, 0.25))

# ambient pad: soft sine chord (A minor add9 voicing) with slow swells, very quiet
ts = np.arange(n) / SR
pad = np.zeros(n)
for f, a in [(110.0, 1.0), (164.81, 0.6), (220.0, 0.5), (261.63, 0.35), (329.63, 0.25), (493.88, 0.12)]:
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * ts / (23 + f % 7) + f)
    pad += a * lfo * np.sin(2 * np.pi * f * ts + 0.3 * np.sin(2 * np.pi * 0.07 * ts))
pad /= np.abs(pad).max()
fade = np.minimum(1, np.minimum(ts / 4, (total - ts) / 4)).clip(0, 1)
pad *= 0.035 * fade
out[:, 0] += pad
out[:, 1] += pad

out = out[: int(total * SR)]
peak = np.abs(out).max()
if peak > 0.5:
    out *= 0.5 / peak
pcm = (out * 32767).astype(np.int16)
with wave.open(str(B / "sfx.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"{len(whooshes)} whooshes, {len(pops)} pops, {total:.1f}s, peak {20*np.log10(np.abs(out).max()):.1f} dBFS")
