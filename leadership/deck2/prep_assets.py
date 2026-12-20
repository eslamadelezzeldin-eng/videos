"""Turns the deck into video layers.

For every slide it renders:
  full/NN.png  the slide exactly as designed (1920x1080)
  base/NN.png  the same slide with its blocks removed (titles, background stay)
  blk/NN_K.png each block cut out of the full slide
and writes layers.json with every block's pixel box.
Usage: python3 prep_assets.py deck.pptx
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation

HERE = Path(__file__).parent
OUT = HERE / "build"
SOFFICE = "/root/.claude/skills/synced/fcf63a22-0fc3-4a8e-9574-5a49f238d407_bf4221d9-09d4-41bc-bd91-29e050200f2d/pptx/scripts/office/soffice.py"
W, H = 1920, 1080
deck = Path(sys.argv[1])
blocks = json.load(open(HERE / "blocks.json"))
narr = json.loads(subprocess.check_output(["node", "-e", "console.log(JSON.stringify(require('./narration.js')))"], cwd=HERE))


def render(pptx, folder):
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", str(folder), str(pptx)],
                   check=True, capture_output=True)
    pdf = folder / (pptx.stem + ".pdf")
    subprocess.run(["pdftoppm", "-png", "-scale-to-x", str(W), "-scale-to-y", str(H), str(pdf), str(folder / "p")], check=True)
    pages = sorted(folder.glob("p-*.png"))
    for i, p in enumerate(pages, start=1):
        p.rename(folder / f"{i:02d}.png")
    pdf.unlink()


# 1) the slides as designed
render(deck, OUT / "full")

# 2) the slides with every block shape removed
prs = Presentation(deck)
for s, slide in zip(blocks, prs.slides):
    ids = {i for b in s["blocks"] for i in b["ids"]}
    for el in list(slide.shapes._spTree.iter()):
        if el.tag.endswith("}cNvPr") and int(el.get("id", -1)) in ids:
            shape_el = el.getparent().getparent()
            if shape_el.getparent() is not None:
                shape_el.getparent().remove(shape_el)
tmp = OUT / "nobl.pptx"
prs.save(tmp)
render(tmp, OUT / "base")
tmp.unlink()

# 3) block cut-outs (in narration order)
(OUT / "blk").mkdir(exist_ok=True)
layers = []
for s in blocks:
    n = narr[str(s["slide"])]
    bl = s["blocks"]
    if n.get("order"):
        bl = [bl[i - 1] for i in n["order"]]
    full = Image.open(OUT / "full" / f"{s['slide']:02d}.png").convert("RGB")
    out = []
    for k, b in enumerate(bl):
        pad = 6
        x0 = max(0, int(b["box"][0] * W) - pad)
        y0 = max(0, int(b["box"][1] * H) - pad)
        x1 = min(W, int((b["box"][0] + b["box"][2]) * W) + pad)
        y1 = min(H, int((b["box"][1] + b["box"][3]) * H) + pad)
        if len(bl) == 1 and n["blocks"]:
            # a single big block (e.g. a table) can render larger than its frame: use the real drawn area
            from PIL import ImageChops
            base = Image.open(OUT / "base" / f"{s['slide']:02d}.png").convert("RGB")
            bb = ImageChops.difference(full, base).point(lambda v: 255 if v > 12 else 0).getbbox()
            if bb:
                x0, y0, x1, y1 = max(0, bb[0] - 8), max(0, bb[1] - 8), min(W, bb[2] + 8), min(H, bb[3] + 8)
        full.crop((x0, y0, x1, y1)).save(OUT / "blk" / f"{s['slide']:02d}_{k}.png")
        out.append({"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0})
    layers.append({"slide": s["slide"], "blocks": out})
json.dump(layers, open(OUT / "layers.json", "w"), indent=1)
print("slides", len(layers), "blocks", sum(len(l["blocks"]) for l in layers))
