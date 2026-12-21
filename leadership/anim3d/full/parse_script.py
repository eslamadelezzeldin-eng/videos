"""Turns Script_V3_Academic.md into beats for the 3D engine.
A beat = one [على الشاشة] paragraph (+ its narration); bullets under it become the beat's items.
Output: beats.json  [{axis, kind, title, phrases, items:[{label, line}], line}]  (line = narration index)"""
import json, re
from pathlib import Path
S = Path(__file__).parent.parent.parent / "anim" / "Script_V3_Academic.md"
txt = S.read_text()
lines = txt.split("\n")
beats, axis, narr = [], "intro", []
AX = {"المقدمة": "intro", "الجزء التاني": "part2", "الخاتمة": "outro"}
q = lambda s: re.findall(r'\*\*"?([^*]+?)"?\*\*', s)
i = 0
while i < len(lines):
    l = lines[i].strip()
    m = re.match(r"^## (.+)$", l)
    if m:
        h = m.group(1); n = re.match(r"المحور (\d+)", h)
        axis = int(n.group(1)) if n else next((v for k, v in AX.items() if h.startswith(k)), axis)
        if n or axis == "part2": beats.append({"axis": axis, "kind": "gate", "items": [], "line": None})
        i += 1; continue
    if l.startswith("**[على الشاشة]**"):
        desc = l[len("**[على الشاشة]**"):].strip()
        say = None
        j = i + 1
        while j < len(lines) and not lines[j].strip(): j += 1
        if j < len(lines) and lines[j].startswith("> "): say = lines[j][2:].strip(); i = j
        narr.append(say)
        beats.append({"axis": axis, "kind": "beat", "desc": desc, "phrases": [p for p in q(desc) if p not in ("[على الشاشة]",)], "items": [], "line": len(narr) - 1})
    elif l.startswith("- **[على الشاشة]"):
        m2 = re.match(r'- \*\*\[على الشاشة\] (.+?)\*\*(.*?)> (.+)$', l)
        if m2:
            label = m2.group(1).strip(); extra = m2.group(2)
            narr.append(m2.group(3).strip())
            beats[-1]["items"].append({"label": label, "extra": extra.strip(), "line": len(narr) - 1})
    i += 1
# ── clean labels: keep only the English on-screen text
def clean_side(l):
    qs = re.findall(r'"([^"]+)"', l)
    pre = l.split('"')[0]
    s = qs[0] if qs else l.strip().strip('"')
    lv = re.search(r"LEVEL \d", l)
    if lv and not s.startswith("LEVEL"): s = lv.group(0) + " · " + s
    m = re.match(r"^الطبقة (\d)", pre.strip())
    if m and not s.startswith("LEVEL"): s = f"LEVEL {m.group(1)} · " + s
    nums = re.findall(r"\d+%|[\d,]{3,}\+?", pre)
    if nums and not re.match(r"^\d", s): s = nums[0] + " · " + s
    if re.search(r"[\u0600-\u06FF]", s): s = " ".join(w for w in s.split() if not re.search(r"[\u0600-\u06FF]", w))
    return s.strip(" ·:")
def clean(l):
    if "↔" in l: return " ↔ ".join(clean_side(x) for x in l.split("↔"))
    return clean_side(l)
eg, ax = False, None
for b in beats:
    if b["kind"] == "gate": eg = False; continue
    if b["axis"] != ax: ax = b["axis"]; eg = False
    for it in b["items"]: it["label"] = clean(it["label"])
    labs = [it["label"] for it in b["items"]]
    # each Egypt section = marker paragraph + next paragraph (axis 2 opens with an extra intro line)
    if "EGYPT & MENA LENS" in b.get("desc", ""): eg = (3 if b["axis"] == 2 else 2) if not labs else 0
    if eg and not labs: b["tmpl"] = "egypt"; eg -= 1
    elif any("LEVEL" in x for x in labs): b["tmpl"] = "steps"
    elif any("↔" in x for x in labs): b["tmpl"] = "compare"
    elif labs and all(re.match(r"^\d+ ", x) for x in labs): b["tmpl"] = "path"
    elif len(labs) >= 7: b["tmpl"] = "grid"
    elif labs: b["tmpl"] = "arc"
    elif any(re.search(r"^\d|\d[\d,]*(%|\+)?$", p) for p in b["phrases"]): b["tmpl"] = "counter"
    else: b["tmpl"] = "phrase"
    if b["axis"] == 2 and "Egypt" not in b.get("desc", "") and b.get("tmpl") == "egypt" and b["line"] == 28: pass
for b in beats:  # a bullet whose direction had no quoted English
    for it in b["items"]:
        if it["label"] == "80% · 80%": it["label"] = '80% · of your "people time" should go to the top 20%'
json.dump({"beats": beats, "narration": narr}, open(Path(__file__).parent / "beats.json", "w"), ensure_ascii=False, indent=1)
print("beats", len(beats), "narration lines", len(narr), "gates", sum(b["kind"] == "gate" for b in beats))
for b in beats[:0]: print(b["axis"], b["kind"], b.get("line"), (b.get("phrases") or [])[:3], [x["label"][:30] for x in b["items"]][:6])
