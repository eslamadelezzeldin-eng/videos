"""Aligns the recorded deck narration to the script, slide by slide and block by block.
Writes sync.json for build_deck_video.js:
  {"scenes": [{"start": s, "blocks": [t, ...]}, ...], "total": T}  (block times scene-local)
Usage: python3 align_deck.py asr.json duration_seconds
"""
import difflib, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
asr_path, total = sys.argv[1], float(sys.argv[2])
N = json.loads(subprocess.check_output(["node", "-e", "console.log(JSON.stringify(require('./narration.js')))"], cwd=HERE))
slides = sorted(N, key=int)


def norm(t):
    t = re.sub(r"[\u064B-\u0652\u0640]", "", t)
    t = re.sub("[إأآ]", "ا", t).replace("ة", "ه").replace("ى", "ي")
    t = re.sub(r"[٠-٩]", lambda m: str("٠١٢٣٤٥٦٧٨٩".index(m.group())), t)
    return re.sub(r"[^\w\s]", "", t).strip().lower()


words = [(norm(w["word"]), w["start"]) for s in json.load(open(asr_path)) for w in s.get("words", [])]
words = [w for w in words if w[0]]
segs = []
for si, k in enumerate(slides):
    segs.append((si, -1, N[k]["lead"]))
    for bi, x in enumerate(N[k]["blocks"]):
        segs.append((si, bi, x))
total_words = sum(len(s[2].split()) for s in segs)
onsets, pos, spoken = [], 0, 0
for si, bi, text in segs:
    toks = [x for x in (norm(y) for y in text.split()[:6]) if x]
    target = " ".join(toks)
    expected = len(words) * spoken / total_words
    best = (0.0, None)
    for i in range(pos, min(len(words), pos + 260)):
        cand = " ".join(w[0] for w in words[i:i + len(toks)])
        r = difflib.SequenceMatcher(None, target, cand).ratio() - 0.0004 * abs(i - expected)
        if r > best[0]:
            best = (r, i)
    if best[1] is not None and best[0] >= 0.5:
        onsets.append(words[best[1]][1]); pos = best[1] + 1
    else:
        onsets.append(None)
    spoken += len(text.split())
cum, acc = [], 0
for s in segs:
    cum.append(acc); acc += len(s[2].split())
known = [i for i, o in enumerate(onsets) if o is not None]
for i, o in enumerate(onsets):
    if o is None:
        a = max([k for k in known if k < i], default=None); b = min([k for k in known if k > i], default=None)
        if a is None: onsets[i] = 0.0
        elif b is None: onsets[i] = onsets[a] + (cum[i] - cum[a]) / 2.45
        else: onsets[i] = onsets[a] + (onsets[b] - onsets[a]) * (cum[i] - cum[a]) / (cum[b] - cum[a])
scenes = [{"start": None, "blocks": []} for _ in slides]
for (si, bi, _), o in zip(segs, onsets):
    if bi == -1: scenes[si]["start"] = 0.0 if si == 0 else round(o - 0.4, 2)
    else: scenes[si]["blocks"].append(o)
for s in scenes:
    s["blocks"] = [round(max(0.7, b - s["start"] - 0.15), 2) for b in s["blocks"]]
json.dump({"scenes": scenes, "total": round(total, 2)}, open(HERE / "sync.json", "w"), indent=1)
print(f"segments {len(segs)}, matched {len(known)}, slides {len(scenes)}")
