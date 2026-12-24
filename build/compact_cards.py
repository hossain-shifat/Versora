"""Shrink the USED / FREE / TOTAL cards to 3/4 size, anchored bottom right. Run after build.py (safe to repeat)."""
import glob, json, os, re
from PIL import Image

K = 0.75
FONT = {("value", 34): 22, ("value", 22): 17, ("value", 17): 13, ("mono", 22): 14, ("mono", 14): 11, ("mono", 11): 10,
        ("monob", 22): 14, ("monob", 14): 11, ("monob", 11): 10}
CARD = re.compile(r'id = "vs_(used|free|total)_|text = "(USED|FREE|TOTAL)"|file = "(ring_\w+|stat_card)\.png"')


def font(m):
    face, kind, weight, size = m[1], m[2], m[3], int(m[4])
    return f'"{face}{kind} {weight} {FONT.get((kind, size), size)}"'


for tdir in glob.glob(os.path.join(os.path.dirname(__file__), "..", "ventoy", "themes", "versora-*")):
    ring = os.path.join(tdir, "ring.json")
    if not os.path.exists(ring):
        continue
    g = json.load(open(ring))
    if g.get("compact_cards"):
        continue
    g.update(ratio=g["ratio"] * K, compact_cards=True)
    json.dump(g, open(ring, "w"))
    for f in glob.glob(os.path.join(tdir, "ring_*.png")) + glob.glob(os.path.join(tdir, "stat_card.png")):
        im = Image.open(f)
        im.resize((round(im.width * K), round(im.height * K)), Image.LANCZOS).save(f)
    path = os.path.join(tdir, "theme.txt")
    lines = open(path, encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines):
        if not CARD.search(line):
            continue
        line = re.sub(r"(left|top) = (\d+%)([+-]\d+)", lambda m: f"{m[1]} = {m[2]}{round(int(m[3]) * K):+d}", line)
        line = re.sub(r"(width|height) = (\d+)", lambda m: f"{m[1]} = {round(int(m[2]) * K)}", line)
        lines[i] = re.sub(r'"(VS\w{3})(value|monob|mono) (\w+) (\d+)"', font, line)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))


def flat_selection():
    """remove the faint drop shadow around the selection bar; it shows as a dirty line on real screens (safe to repeat)"""
    for tdir in glob.glob(os.path.join(os.path.dirname(__file__), "..", "ventoy", "themes", "versora-*")):
        centre = os.path.join(tdir, "sel_c.png")
        if not os.path.exists(centre):
            continue
        im = Image.open(centre).convert("RGBA")
        ref = im.getpixel((im.width // 2, im.height // 2))[:3]
        for f in glob.glob(os.path.join(tdir, "sel_*.png")):
            im = Image.open(f).convert("RGBA")
            px = [(0, 0, 0, 0) if a < 120 or abs(r - ref[0]) + abs(g - ref[1]) + abs(b - ref[2]) > 110 else (r, g, b, a)
                  for r, g, b, a in im.getdata()]
            im.putdata(px)
            im.save(f)


flat_selection()
