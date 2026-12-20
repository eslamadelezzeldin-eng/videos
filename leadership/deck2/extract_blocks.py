"""Finds the "blocks" (cards, steps, stat boxes, tables) on every slide of a deck.

A block is a filled shape big enough to be a card, plus every shape that sits inside it
(text, icons, numbers). Shapes outside any card that line up directly above or below
one (e.g. numbered circles over timeline cards) are attached to that card.
Everything else (titles, kickers, footers, connector lines) stays on the slide's base.
Output: blocks.json  [{slide, w, h, blocks: [{ids, box:[x,y,w,h], text}]}]
Usage: python3 extract_blocks.py deck.pptx out_dir
"""
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

deck, out = sys.argv[1], Path(sys.argv[2])
prs = Presentation(deck)
SW, SH = prs.slide_width, prs.slide_height


def flatten(shapes, ox=0, oy=0, sx=1.0, sy=1.0):
    for sh in shapes:
        x = ox + (sh.left or 0) * sx
        y = oy + (sh.top or 0) * sy
        w = (sh.width or 0) * sx
        h = (sh.height or 0) * sy
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            # child coordinates live in the group's own coordinate space
            xfrm = sh._element.grpSpPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}xfrm")
            ch_off = xfrm.find("{http://schemas.openxmlformats.org/drawingml/2006/main}chOff")
            ch_ext = xfrm.find("{http://schemas.openxmlformats.org/drawingml/2006/main}chExt")
            cx, cy = int(ch_off.get("x")), int(ch_off.get("y"))
            cw, chh = int(ch_ext.get("cx")) or 1, int(ch_ext.get("cy")) or 1
            gsx, gsy = w / cw, h / chh
            yield from flatten(sh.shapes, x - cx * gsx, y - cy * gsy, gsx, gsy)
        else:
            yield sh, (x, y, w, h)


def filled(sh):
    try:
        return sh.fill.type is not None and sh.fill.type != 5  # 5 = background/none
    except Exception:
        return False


def text_of(sh):
    if sh.has_text_frame:
        return sh.text_frame.text.strip()
    if sh.has_table:
        return " | ".join(c.text for r in sh.table.rows for c in r.cells)
    return ""


slides = []
for si, slide in enumerate(prs.slides, start=1):
    items = []
    for k, (sh, box) in enumerate(flatten(slide.shapes)):
        items.append({"id": sh.shape_id, "box": box, "text": text_of(sh),
                      "filled": filled(sh) or sh.has_table if hasattr(sh, "has_table") else filled(sh),
                      "table": getattr(sh, "has_table", False),
                      "line": sh.shape_type == MSO_SHAPE_TYPE.LINE or getattr(sh, "is_connector", False)})
    area = lambda b: b[2] * b[3]
    inside = lambda a, b: a[0] >= b[0] - 2e4 and a[1] >= b[1] - 2e4 and a[0] + a[2] <= b[0] + b[2] + 2e4 and a[1] + a[3] <= b[1] + b[3] + 2e4
    big = [it for it in items if (it["filled"] or it["table"]) and 0.008 * SW * SH < area(it["box"]) < 0.6 * SW * SH]
    # top-level containers only
    conts = [c for c in big if not any(o is not c and area(o["box"]) > area(c["box"]) and inside(c["box"], o["box"]) for o in big)]
    blocks = [{"ids": [c["id"]], "box": list(c["box"]), "text": [c["text"]] if c["text"] else []} for c in conts]
    for it in items:
        if any(it is c for c in conts) or it["line"]:
            continue
        for b in blocks:
            if inside(it["box"], b["box"]):
                b["ids"].append(it["id"])
                if it["text"]:
                    b["text"].append(it["text"])
                break
        else:
            # attach a small shape that sits right above/below a card and lines up with it
            cxm = it["box"][0] + it["box"][2] / 2
            cands = [b for b in blocks if b["box"][0] <= cxm <= b["box"][0] + b["box"][2]
                     and area(it["box"]) < 0.05 * SW * SH
                     and (0 <= b["box"][1] - (it["box"][1] + it["box"][3]) < 0.08 * SH)]
            if cands:
                b = cands[0]
                b["ids"].append(it["id"])
                x0, y0 = min(b["box"][0], it["box"][0]), min(b["box"][1], it["box"][1])
                x1 = max(b["box"][0] + b["box"][2], it["box"][0] + it["box"][2])
                y1 = max(b["box"][1] + b["box"][3], it["box"][1] + it["box"][3])
                b["box"] = [x0, y0, x1 - x0, y1 - y0]
                if it["text"]:
                    b["text"].insert(0, it["text"])
    # reading order: rows top to bottom, then left to right
    blocks = [b for b in blocks if b["text"] or b["box"][2] * b["box"][3] > 0.02 * SW * SH]
    import re as _re0
    blocks.sort(key=lambda b: (round((b["box"][1] + b["box"][3] / 2) / (SH * 0.12)), b["box"][0]))
    # a tall "key idea" card on the side is read first
    tall = [b for b in blocks if b["box"][3] > 0.45 * SH and len(blocks) > 1 and not _re0.match(r"^LEVEL", " / ".join(b["text"])) if True]
    blocks = tall + [b for b in blocks if b not in tall]
    # staircases ("LEVEL n") read from level 1 upwards
    import re as _re0
    lv = [_re0.match(r"^LEVEL (\d+)", " / ".join(b["text"])) for b in blocks]
    if blocks and all(lv):
        blocks.sort(key=lambda b: int(_re0.match(r"^LEVEL (\d+)", " / ".join(b["text"])).group(1)))
    # numbered lists laid out in two columns read 1, 2, 3 ... not row by row
    import re as _re
    nums = [_re.match(r"^(\d+)\s*/", " / ".join(b["text"])) for b in blocks]
    if len(blocks) > 2 and all(nums):
        blocks.sort(key=lambda b: int(_re.match(r"^(\d+)", " / ".join(b["text"])).group(1)))
    # comparison tables made of many small cells: one block per row
    if len(blocks) >= 10 and not all(nums):
        rows = {}
        for b in blocks:
            rows.setdefault(round(b["box"][1] / (SH * 0.03)), []).append(b)
        if len(rows) <= len(blocks) / 2:
            merged = []
            for k in sorted(rows):
                r = sorted(rows[k], key=lambda b: b["box"][0])
                x0 = min(b["box"][0] for b in r); y0 = min(b["box"][1] for b in r)
                x1 = max(b["box"][0] + b["box"][2] for b in r); y1 = max(b["box"][1] + b["box"][3] for b in r)
                merged.append({"ids": sum((b["ids"] for b in r), []), "box": [x0, y0, x1 - x0, y1 - y0], "text": [" ↔ ".join(" ".join(b["text"]) for b in r)]})
            blocks = merged
    rel = lambda b: [b[0] / SW, b[1] / SH, b[2] / SW, b[3] / SH]
    slides.append({"slide": si, "blocks": [{"ids": b["ids"], "box": rel(b["box"]), "text": " / ".join(b["text"])} for b in blocks]})

out.mkdir(parents=True, exist_ok=True)
json.dump(slides, open(out / "blocks.json", "w"), ensure_ascii=False, indent=1)
for s in slides:
    print(s["slide"], len(s["blocks"]), " || ".join(b["text"][:38] for b in s["blocks"]))
