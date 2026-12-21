"""Aligns every narration line of the academic script to the recording and writes the
3D timeline (shots with start/end and item times) into video.html."""
import difflib, json, re, sys
from pathlib import Path
H = Path(__file__).parent
asr, total = sys.argv[1], float(sys.argv[2])
D = json.load(open(H / "beats.json")); B = D["beats"]; NARR = [x or "" for x in D["narration"]]

def norm(t):
    t = re.sub(r"[\u064B-\u0652\u0640]", "", t); t = re.sub("[إأآ]", "ا", t).replace("ة", "ه").replace("ى", "ي")
    t = re.sub(r"[٠-٩]", lambda m: str("٠١٢٣٤٥٦٧٨٩".index(m.group())), t)
    return re.sub(r"[^\w\s]", "", t).strip().lower()
if asr == "EST":  # no recording yet: synthesize word times at a normal pace
    W, t = [], 0.5
    for x in NARR:
        for w in x.split(): W.append((norm(w), t)); t += 1 / 2.45
        t += 0.7
else:
    W = [(norm(w["word"]), w["start"]) for s in json.load(open(asr)) for w in s.get("words", [])]
W = [w for w in W if w[0]]
tot = sum(len(x.split()) for x in NARR); on, pos, spoken = [], 0, 0
for text in NARR:
    toks = [x for x in (norm(y) for y in text.split()[:6]) if x]; target = " ".join(toks)
    if not toks: on.append(None); continue
    exp = len(W) * spoken / tot; best = (0, None)
    for i in range(pos, min(len(W), pos + 240)):
        r = difflib.SequenceMatcher(None, target, " ".join(w[0] for w in W[i:i + len(toks)])).ratio() - 0.0004 * abs(i - exp)
        if r > best[0]: best = (r, i)
    if best[1] is not None and best[0] >= 0.5: on.append(W[best[1]][1]); pos = best[1] + 1
    else: on.append(None)
    spoken += len(text.split())
cum = []; a = 0
for x in NARR: cum.append(a); a += len(x.split())
known = [i for i, o in enumerate(on) if o is not None]
for i, o in enumerate(on):
    if o is None:
        lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
        on[i] = 0.0 if lo is None else on[lo] + (cum[i] - cum[lo]) / 2.45 if hi is None else on[lo] + (on[hi] - on[lo]) * (cum[i] - cum[lo]) / (cum[hi] - cum[lo])
print(f"lines {len(NARR)}, matched {len(known)}", file=sys.stderr)

# Egypt panels from the group deck (its own English text), in order
deck = json.load(open(H.parent.parent / "anim" / "anim_data.json"))
panels = [b for s in deck["slides"] if s["template"] == "egypt" for b in s["blocks"]]
NAMES = {1: "LEADERSHIP = INFLUENCE", 2: "PRIORITIES", 3: "INTEGRITY & CHANGE", 4: "PROBLEM SOLVING & ATTITUDE", 5: "PEOPLE & VISION",
         6: "SELF-DISCIPLINE & STAFF DEVELOPMENT", 7: "RAISING LEADERS & CLIMATE", 8: "IDENTIFYING & NURTURING", 9: "EQUIPPING & DEVELOPING", 10: "DREAM TEAM, VALUE & LEGACY"}
GATE = 3.2
shots, pi, egypt_seen = [], 0, {}
intro_set = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 6, 6: 7}   # narration line -> intro set piece
k = 0
while k < len(B):
    b = B[k]
    if b["kind"] == "gate":
        nxt = B[k + 1]; t0 = (on[nxt["line"]] if NARR[nxt["line"]] else on[nxt["items"][0]["line"]]) - 0.3
        sp = {"type": "gate", "num": "PART 2" if b["axis"] == "part2" else f"{b['axis']:02d}", "title": "DEVELOPING THE LEADERS AROUND YOU" if b["axis"] == "part2" else NAMES[b["axis"]], "big": b["axis"] == "part2", "start": t0}
        if b["axis"] == 1: sp = {"type": "set", "k": 5, "start": t0}
        shots.append(sp); k += 1; continue
    start = (on[b["line"]] if NARR[b["line"]] else on[b["items"][0]["line"]] - 0.4) - 0.25
    if b["line"] in intro_set: sp = {"type": "set", "k": intro_set[b["line"]]}
    else:
        sp = {"type": b["tmpl"], "phrases": b["phrases"], "items": b["items"]}
        if b["line"] == 248: b["tmpl"] = "twolist"; sp["type"] = "twolist"
        if b["tmpl"] == "egypt":
            if b["axis"] == 2 and not egypt_seen.get(2): egypt_seen[2] = True; sp["panel"] = None
            else: sp["panel"] = panels[pi]; pi += 1
        if b["line"] == 34: sp.update(type="phrase", phrases=["Image: built fast", "Reputation: earned slowly"])
        if b["line"] == 248: sp["type"] = "twolist"
        if b["line"] == 190: sp["override"] = ["10% hear", "50% see", "70% say", "90% hear, see, say & do"]
        if b["line"] == 142: sp["override"] = ["4,500 one horse", "4,400 the other", "12,000+ together"]
        if b["line"] == 7: sp["override"] = ["10,000 people influenced"]
    sp["start"] = start
    if shots and shots[-1]["type"] in ("gate",) or (shots and shots[-1].get("k") == 5):
        sp["start"] = max(start, shots[-1]["start"] + GATE)
    shots.append(sp); k += 1
for i, sp in enumerate(shots):
    sp["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else total
    if sp.get("items") is not None and sp["type"] not in ("set",):
        sp["itemTimes"] = [round(max(0.4, on[it["line"]] - sp["start"] - 0.1), 2) for it in sp["items"]]
    if sp["type"] == "egypt" and sp.get("panel"):
        sp["doAt"] = round((sp["end"] - sp["start"]) * 0.47, 2)
    sp["start"], sp["end"] = round(sp["start"], 2), round(sp["end"], 2)
# illustrative 3D icons: one per idea, appearing with it and leaving with the next
from icon_map import pick
for sp in shots:
    if sp["type"] in ("set", "gate"): continue
    if sp.get("items") and sp.get("itemTimes"):
        sp["icons"] = [{"name": pick(it["label"]), "t": sp["itemTimes"][k]} for k, it in enumerate(sp["items"])]
    elif sp["type"] == "egypt" and sp.get("panel"):
        sp["icons"] = [{"name": pick(sp["panel"]["tag"]), "t": 0.4}, {"name": "FaLightbulb", "t": sp["doAt"]}]
    else:
        sp["icons"] = [{"name": pick(" ".join(sp.get("phrases") or []) + " " + " ".join(sp.get("override") or [])), "t": 0.5}]
bad = [(i, s["type"], s["start"], s["end"]) for i, s in enumerate(shots) if s["end"] - s["start"] < 1.5]
print("shots", len(shots), "short:", bad, "egypt panels used", pi, file=sys.stderr)
# guard: nothing Arabic may reach the screen (narration stays Arabic, the screen is English only)
AR = re.compile(r"[\u0600-\u06FF]")
def onscreen(sp):
    out = list(sp.get("phrases") or []) + [it["label"] for it in sp.get("items") or []] + list(sp.get("override") or [])
    if sp.get("panel"): out += [sp["panel"].get("tag", ""), sp["panel"].get("see", ""), sp["panel"].get("do", "")]
    if sp.get("title"): out.append(sp["title"])
    return out
arabic = [(i, x) for i, sp in enumerate(shots) for x in onscreen(sp) if AR.search(str(x))]
if arabic:
    print("ARABIC ON SCREEN:", arabic, file=sys.stderr); sys.exit(1)
print("on-screen text check: English only", file=sys.stderr)
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{{margin:0;width:1920px;height:1080px;overflow:hidden}}canvas{{display:block}}</style></head><body>
<span style="font-family:Caladea;position:absolute;opacity:0">.</span><span style="font-family:Inter;position:absolute;opacity:0">.</span>
<script>window.ICONS={open(H / "icons.json").read()};window.TOTAL={total};window.SHOTS={json.dumps(shots, ensure_ascii=False)};</script><script src="bundle.js"></script></body></html>'''
open(H / "video.html", "w").write(html)
json.dump({"shots": shots, "onsets": on}, open(H / "timeline.json", "w"), ensure_ascii=False, indent=1)
