"""Aligns a recorded voice-over to the script, block by block.

Input : a whisper transcript with word timestamps (asr.json) and content.js
Output: sync.json for build_video.js:
          { "scenes": [ { "start": s, "blocks": [t, ...] }, ... ], "total": T }
        where scene starts are absolute and block times are scene-local.
Every spoken segment (intro, part card, slide lead, each block, outro) is located by
fuzzy-matching its first words in the transcript, moving strictly forward in time.
Usage: python3 align_voice.py asr.json duration_seconds
"""
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
asr_path, total = sys.argv[1], float(sys.argv[2])

content = json.loads(subprocess.check_output(["node", "-e", "console.log(JSON.stringify(require('./content.js')))"], cwd=HERE))


def norm(t):
    t = re.sub(r"[\u064B-\u0652\u0640]", "", t)
    t = re.sub("[إأآ]", "ا", t).replace("ة", "ه").replace("ى", "ي")
    t = re.sub(r"[٠-٩]", lambda m: str("٠١٢٣٤٥٦٧٨٩".index(m.group())), t)
    return re.sub(r"[^\w\s]", "", t).strip().lower()


words = [(norm(w["word"]), w["start"], w["end"]) for s in json.load(open(asr_path)) for w in s.get("words", [])]
words = [w for w in words if w[0]]

# ordered spoken segments: (scene index, block index or -1 for the scene's start)
segs = [(0, -1, content["intro"]["say"])]
scene = 1
for part in content["parts"]:
    segs.append((scene, -1, part["say"]))
    scene += 1
    for sd in part["slides"]:
        segs.append((scene, -1, sd["lead"]))
        blocks = sd.get("items") or sd.get("points") or [sd["left"], sd["right"]]
        for bi, b in enumerate(blocks):
            segs.append((scene, bi, b["say"]))
        scene += 1
segs.append((scene, -1, content["outro"]["say"]))
n_scenes = scene + 1

total_words = sum(len(s[2].split()) for s in segs)
onsets, pos, spoken = [], 0, 0
for sc, bi, text in segs:
    toks = [norm(x) for x in text.split()][:6]
    toks = [x for x in toks if x]
    target = " ".join(toks)
    expected = len(words) * spoken / total_words
    best = (0.0, None)
    lo, hi = pos, min(len(words), pos + 260)
    for i in range(lo, hi):
        cand = " ".join(w[0] for w in words[i : i + len(toks)])
        r = difflib.SequenceMatcher(None, target, cand).ratio() - 0.0004 * abs(i - expected)
        if r > best[0]:
            best = (r, i)
    if best[1] is not None and best[0] >= 0.5:
        onsets.append(words[best[1]][1])
        pos = best[1] + 1
    else:
        onsets.append(None)
    spoken += len(text.split())

# fill gaps by interpolating between reliable neighbours (by word position)
cum, acc = [], 0
for s in segs:
    cum.append(acc)
    acc += len(s[2].split())
known = [i for i, o in enumerate(onsets) if o is not None]
for i, o in enumerate(onsets):
    if o is None:
        a = max([k for k in known if k < i], default=None)
        b = min([k for k in known if k > i], default=None)
        if a is None:
            onsets[i] = 0.0
        elif b is None:
            onsets[i] = onsets[a] + (cum[i] - cum[a]) / 2.45
        else:
            onsets[i] = onsets[a] + (onsets[b] - onsets[a]) * (cum[i] - cum[a]) / (cum[b] - cum[a])

scenes = [{"start": None, "blocks": []} for _ in range(n_scenes)]
for (sc, bi, _), o in zip(segs, onsets):
    if bi == -1:
        scenes[sc]["start"] = 0.0 if sc == 0 else round(o - 0.3, 2)
    else:
        scenes[sc]["blocks"].append(o)
for s in scenes:
    s["blocks"] = [round(max(0.6, b - s["start"] - 0.15), 2) for b in s["blocks"]]

json.dump({"scenes": scenes, "total": round(total, 2)}, open(HERE / "sync.json", "w"), indent=1)
miss = sum(o is None for o in onsets)
print(f"segments {len(segs)}, matched {len(segs) - len([1 for k in range(len(segs)) if k not in known])}, scenes {n_scenes}")
