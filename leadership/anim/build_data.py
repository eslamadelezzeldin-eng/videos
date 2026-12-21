"""Builds anim_data.json: for every slide of the group deck, its kicker, title, scene
template and parsed blocks (heading / description / number ...), plus voice timings."""
import json, re
from pathlib import Path
D = Path(__file__).parent.parent / "deck2"
blocks = json.load(open(D / "blocks.json"))
sync = json.load(open(D / "sync.json"))
text = open("/tmp/claude-0/s/046905551882/scratchpad/deck2/text.md").read()
parts = re.split(r"<!-- Slide number: (\d+) -->", text)
raw = {int(parts[i]): [l.strip() for l in parts[i + 1].strip().split("\n") if l.strip() and not l.startswith("![")] for i in range(1, len(parts), 2)}
import subprocess
N = json.loads(subprocess.check_output(["node", "-e", "console.log(JSON.stringify(require('./narration.js')))"], cwd=D))

T = {}
for s in (1, 4, 30, 57): T[s] = "opener"
T[2] = "agenda"
for s in (3, 7, 32, 41): T[s] = "stats"
for s in (6, 22, 53): T[s] = "levels"
for s in (13, 18, 25, 42): T[s] = "timeline"
for s in (26, 33, 51): T[s] = "compare"
for s in (9, 14, 19, 24, 29, 35, 40, 45, 50, 55): T[s] = "egypt"
T[43] = "table"; T[52] = "twolist"
LABEL = re.compile(r"^(\d+|LEVEL \d+|KEY IDEA|WHAT WE SEE|WHAT LEADERS CAN DO)$")

def parse(b):
    t = b["text"]; ps = [p.strip() for p in t.split(" / ")]
    out = {"raw": t}
    m = re.match(r"^(\d+)$", ps[0]) if ps else None
    if m: out["num"] = m.group(1)
    lv = re.match(r"^LEVEL (\d+)$", ps[0]) if ps else None
    if lv: out["level"] = lv.group(1)
    if "KEY IDEA" in ps: out["quote"] = True
    if "WHAT WE SEE" in ps:
        i = ps.index("WHAT WE SEE"); j = ps.index("WHAT LEADERS CAN DO") if "WHAT LEADERS CAN DO" in ps else len(ps)
        out["tag"] = ps[0]; out["see"] = " ".join(ps[i + 1:j]); out["do"] = " ".join(ps[j + 1:])
        return out
    rest = [p for p in ps if not LABEL.match(p)]
    lines = "\n".join(rest).split("\n")
    out["head"] = lines[0].strip() if lines else ""
    out["desc"] = " ".join(l.strip() for l in lines[1:]).strip()
    return out

slides = []
st = [x["start"] for x in sync["scenes"]] + [sync["total"]]
for k, s in enumerate(blocks):
    n = N[str(s["slide"])]
    bl = s["blocks"]
    if n.get("order"): bl = [bl[i - 1] for i in n["order"]]
    r = raw[s["slide"]]
    kick, title = (r[0], r[1]) if len(r) > 1 else ("", r[0])
    tmpl = T.get(s["slide"], "quote" if bl and "KEY IDEA" in bl[0]["text"] else "hero")
    sub = ""
    if tmpl in ("stats", "hero", "quote", "levels") and len(r) > 2 and len(r[2]) > 25 and r[2] not in " ".join(b["text"] for b in bl):
        sub = r[2]
    slides.append({"slide": s["slide"], "template": tmpl, "kicker": kick, "title": title, "sub": sub,
                   "start": st[k], "end": st[k + 1], "blocks": [parse(b) for b in bl[:len(n["blocks"])]],
                   "times": sync["scenes"][k]["blocks"], "lead": n["lead"]})
# openers: use the slide's own lines
for s in slides:
    if s["template"] == "opener":
        r = raw[s["slide"]]
        s["kicker"], s["title"], s["sub"] = (r[0], r[1], " ".join(r[2:])) if s["slide"] not in (1,) else ("MBA LEADERSHIP · GROUP PRESENTATION", r[0], r[1] + " — " + r[2])
json.dump({"total": sync["total"], "slides": slides}, open(Path(__file__).parent / "anim_data.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(s["template"] for s in slides))
for s in slides[:8] + slides[42:43] + slides[51:52]:
    print(s["slide"], s["template"], "|", s["kicker"][:40], "|", s["title"][:40], "|", s["sub"][:50])
    for b in s["blocks"][:2]: print("    ", {k: (v[:40] if isinstance(v, str) else v) for k, v in b.items() if k != "raw"})
