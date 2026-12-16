#!/usr/bin/env python3
"""Build Versora Ventoy themes from the exported design assets.

usage (from repo root):  python build/build.py [--res 1920x1080] [--themes fusion,midnight,...]
defaults: assets=build/assets  fonts=build/fonts  out=ventoy/themes  mkfont=grub-mkfont from PATH
needs: Pillow, and grub-mkfont (apt install grub-common / dnf install grub2-tools-extra)
"""
import argparse, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageFilter

PALETTE = {  # text, muted, ink-on-accent, accent, glow/warn
    "midnight": dict(text="#e8ecf4", muted="#9aa6ba", ink="#0b0e14", accent="#4f8cff", ui="spacegrotesk", ui_name="Space Grotesk"),
    "graphite": dict(text="#eeebf7", muted="#aba7bc", ink="#140f24", accent="#a78bfa", ui="spacegrotesk", ui_name="Space Grotesk"),
    "verdant":  dict(text="#e4f2ea", muted="#9db8ab", ink="#07140d", accent="#3ddc84", ui="spacegrotesk", ui_name="Space Grotesk"),
    "clay":     dict(text="#2b2540", muted="#645d85", ink="#ffffff", accent="#6d4fec", ui="nunito", ui_name="Nunito"),
    "liquid":   dict(text="#ffffff", muted="#b5b9cd", ink="#ffffff", accent="#488be0", ui="inter", ui_name="Inter"),
    "fusion":   dict(text="#f1f5f9", muted="#94a3b8", ink="#04141a", accent="#38bdf8", ui="chakra", ui_name="Chakra Petch"),
}
TITLES = {"midnight": "Midnight", "graphite": "Graphite", "verdant": "Verdant",
          "clay": "Clay", "liquid": "Liquid Glass", "fusion": "Fusion"}
SLICES = ["nw", "n", "ne", "w", "c", "e", "sw", "s", "se"]
RANGES = ["-r", "0x20-0x7e,0xa0-0x17f,0x2014-0x2014,0x2022-0x2022,0x2026-0x2026,0x203a-0x203a,0x2190-0x2193,0x25b8-0x25b8"]


class Ctx:
    pass


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def load_manifest(assets):
    return json.load(open(os.path.join(assets, "manifest.json")))


def comp_map(man, theme):
    return {c["name"]: c for c in man["themes"][theme]["components"]}


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)


def scaled(img, ratio):
    w, h = img.size
    return img.resize((max(1, round(w * ratio)), max(1, round(h * ratio))), Image.LANCZOS)


OFF = [0, 0]  # letterbox offset in px (x, y) for screens that are not 16:9


def ui_factor(w):
    """share of the screen-fitting scale the UI really uses: big screens get a smaller, centred UI with margins"""
    for limit, f in ((800, 0.94), (1024, 0.92), (1366, 0.86), (1680, 0.83)):
        if w <= limit:
            return f
    return 0.80


def X(v, ts):
    return int(round(v * ts)) + OFF[0]


ZOFF = {"h": 0, "m": 0, "b": 0}   # vertical offset per zone: header (top), menu box (centre), bottom bar


def zone(cy):
    """which of the three zones a design y belongs to: header < 76, bottom bar >= 606, the box in between"""
    return "h" if cy < 76 else ("b" if cy >= 606 else "m")


def Y(v, ts, cy=None):
    return int(round(v * ts)) + ZOFF[zone(v if cy is None else cy)]


_PF2 = {}


def pf2_width(path, text):
    """advance width (px) of text in a .pf2 font (used to place text runs exactly)"""
    import struct
    if path not in _PF2:
        d = open(path, "rb").read()
        p = 0
        secs = {}
        while p < len(d):
            t = d[p:p + 4]
            n = struct.unpack(">I", d[p + 4:p + 8])[0]
            secs[t] = (p + 8, n)
            p += 8 + (n if n != 0xFFFFFFFF else 0)
            if t == b"DATA":
                break
        cs, cn = secs[b"CHIX"]
        tab = {}
        for k in range(cn // 9):
            cp, fl, o = struct.unpack(">IBI", d[cs + k * 9:cs + k * 9 + 9])
            tab[cp] = struct.unpack(">h", d[o + 8:o + 10])[0]
        _PF2[path] = tab
    tab = _PF2[path]
    return sum(tab.get(ord(c), 8) for c in text)


def pf2_name(path):
    import struct
    d = open(path, "rb").read()
    p = 0
    while p < len(d):
        t = d[p:p + 4]
        n = struct.unpack(">I", d[p + 4:p + 8])[0]
        if t == b"NAME":
            return d[p + 8:p + 8 + n].split(b"\x00")[0].decode()
        p += 8 + (n if n != 0xFFFFFFFF else 0)
    raise ValueError("no NAME in " + path)


def pf2_vmetrics(path):
    """(ascent, descent) in px of a .pf2 font"""
    import struct
    d = open(path, "rb").read()
    p, out = 0, {}
    while p < len(d):
        t = d[p:p + 4]
        n = struct.unpack(">I", d[p + 4:p + 8])[0]
        if t in (b"ASCE", b"DESC"):
            out[t] = struct.unpack(">H", d[p + 8:p + 10])[0]
        if t == b"DATA":
            break
        p += 8 + (n if n != 0xFFFFFFFF else 0)
    return out[b"ASCE"], out[b"DESC"]


def px(v, ts):
    return int(round(v * ts))


def nine_compose(sdir, prefix, inset_px, w_px, h_px):
    """stitch a 9-slice set (3x assets) to an arbitrary pixel size"""
    t = {p: Image.open(os.path.join(sdir, f"{prefix}_{p}.png")).convert("RGBA") for p in SLICES}
    cw, ch = t["nw"].size
    out = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    out.alpha_composite(t["nw"], (0, 0))
    out.alpha_composite(t["ne"], (w_px - t["ne"].width, 0))
    out.alpha_composite(t["sw"], (0, h_px - t["sw"].height))
    out.alpha_composite(t["se"], (w_px - t["se"].width, h_px - t["se"].height))
    mw = w_px - t["nw"].width - t["ne"].width
    mh = h_px - t["nw"].height - t["sw"].height
    if mw > 0:
        out.alpha_composite(t["n"].resize((mw, t["n"].height), Image.LANCZOS), (t["nw"].width, 0))
        out.alpha_composite(t["s"].resize((mw, t["s"].height), Image.LANCZOS), (t["sw"].width, h_px - t["s"].height))
    if mh > 0:
        out.alpha_composite(t["w"].resize((t["w"].width, mh), Image.LANCZOS), (0, t["nw"].height))
        out.alpha_composite(t["e"].resize((t["e"].width, mh), Image.LANCZOS), (w_px - t["e"].width, t["nw"].height))
    if mw > 0 and mh > 0:
        out.alpha_composite(t["c"].resize((mw, mh), Image.LANCZOS), (t["nw"].width, t["nw"].height))
    return out


def export_slices(sdir, prefix, ratio, outdir, outprefix):
    for p in SLICES:
        f = os.path.join(sdir, f"{prefix}_{p}.png")
        if os.path.exists(f):
            save(scaled(Image.open(f).convert("RGBA"), ratio), os.path.join(outdir, f"{outprefix}_{p}.png"))
            continue
        return False
    return True


def recut(full_png, ratio, c, outdir, prefix):
    """scale a full row image and cut 9 slices with fixed small corners c (px)"""
    im = scaled(Image.open(full_png).convert("RGBA"), ratio)
    W, H = im.size
    xs = [0, c, W - c, W]
    ys = [0, c, H - c, H]
    names = [["nw", "n", "ne"], ["w", "c", "e"], ["sw", "s", "se"]]
    for r in range(3):
        for k in range(3):
            save(im.crop((xs[k], ys[r], xs[k + 1], ys[r + 1])), os.path.join(outdir, f"{prefix}_{names[r][k]}.png"))
    return H


def make_fonts(ctx, theme, outdir):
    """returns dict role -> grub font name"""
    pal = PALETTE[theme]
    ts = ctx.ts
    specs = {  # role: (ttf, design px)
        "row":      (f"{pal['ui']}-500.ttf", 16),
        "rowsel":   (f"{pal['ui']}-700.ttf", 16),
        "crumb":    (f"{pal['ui']}-600.ttf", 15),
        "value":    (f"{pal['ui']}-700.ttf", 17),
        "mono":     ("jbmono-400.ttf", 11),
        "monob":    ("jbmono-700.ttf", 11),
        "monol":    ("jbmono-500.ttf", 12),
        "btn":      (f"{pal['ui']}-600.ttf", 12.4),
    }
    names = {}
    os.makedirs(outdir, exist_ok=True)
    for role, (ttf, dsz) in specs.items():
        size = max(10, px(dsz, ts))
        fam = f"VS{theme[:3]}{role}"
        fname = f"{fam}-{size}.pf2"
        subprocess.check_call([ctx.mkfont, "-s", str(size), "-n", fam, *RANGES,
                               "-o", os.path.join(outdir, fname), os.path.join(ctx.fonts, ttf)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # grub-mkfont names the font "<family> <style from the TTF> <size>" (Bold, Medium ...):
        # read the real name back so theme.txt asks for exactly that font
        names[role] = pf2_name(os.path.join(outdir, fname))
        ctx.fontfiles.append(fname)
    return names


def ring_geometry(path_total, path_used, path_free, ratio):
    """measure ring centre, radii and colours from the assets (for sync-time arcs)"""
    tot = Image.open(path_total).convert("RGBA")
    w, h = tot.size
    cy = h // 2
    row = [tot.getpixel((x, cy)) for x in range(w)]
    left = []
    for thr in (120, 70, 30):  # strongest colour band first (light themes have bright tracks)
        sat = [i for i, p in enumerate(row) if p[3] > 200 and (max(p[:3]) - min(p[:3])) > thr]
        left = [i for i in sat if i < w // 2]
        if left:
            break
    if not left:
        left = [int(w * 0.17), int(w * 0.27)]
    outer, inner = min(left), max(left)
    cx = w / 2.0
    ro, ri = cx - outer, cx - inner
    col = lambda im: tuple(int(v) for v in Image.open(im).convert("RGBA").getpixel((w // 2 + int((ro + ri) / 2) - 1, cy)) [:3]) \
        if False else None
    def peak(pth):
        im = Image.open(pth).convert("RGBA")
        best = (0, (255, 255, 255))
        for y in range(0, h, 3):
            for x in range(0, w, 3):
                p = im.getpixel((x, y))
                s = (max(p[:3]) - min(p[:3])) * p[3] / 255
                if s > best[0]:
                    best = (s, p[:3])
        return "#%02x%02x%02x" % best[1]
    return dict(size=[w, h], cx=w / 2.0, cy=h / 2.0, r=(ro + ri) / 2.0, width=(ri * -1 + ro) if False else (ro - ri),
                color_used=peak(path_used), color_free=peak(path_free), color_total=peak(path_total))


def build_theme(ctx, theme, outroot):
    man = comp_map(ctx.man, theme)
    pal = PALETTE[theme]
    ts, ratio = ctx.ts, ctx.ts / 3.0
    adir = os.path.join(ctx.assets, theme)
    sdir = os.path.join(adir, "slices")
    tdir = os.path.join(outroot, f"versora-{theme}{ctx.suffix}")
    keep = {}
    if os.path.exists(tdir):  # preview.png is not generated, keep it across rebuilds
        for fn in ("preview.png",):
            fp = os.path.join(tdir, fn)
            if os.path.exists(fp):
                keep[fn] = open(fp, "rb").read()
        shutil.rmtree(tdir)
    os.makedirs(tdir)
    for fn, data in keep.items():
        open(os.path.join(tdir, fn), "wb").write(data)
    L = []  # theme.txt lines
    P = lambda s="": L.append(s)

    def place(name):
        c = man[name]
        return X(c["place"]["x"], ts), Y(c["place"]["y"], ts, c["place"]["y"] + c["design"].get("margin", 0)), c

    def put(name, outname=None, dx=0, dy=0):
        """copy+scale a component, emit +image"""
        if name not in man:
            return None
        c = man[name]
        f = os.path.join(adir, c["file"])
        if not os.path.exists(f):
            return None
        img = scaled(Image.open(f).convert("RGBA"), ratio)
        outname = (outname or name) + ".png"
        x, y, _ = place(name)
        x, y = x + dx, y + dy
        # GRUB clamps negative positions to 0 (glass/clay main boxes carry shadow margin above the screen):
        # cut the off-screen part away instead
        if x < 0 or y < 0:
            img = img.crop((max(0, -x), max(0, -y), img.width, img.height))
            x, y = max(0, x), max(0, y)
        if x + img.width > ctx.w or y + img.height > ctx.h:
            img = img.crop((0, 0, min(img.width, ctx.w - x), min(img.height, ctx.h - y)))
        save(img, os.path.join(tdir, outname))
        P(f'+ image {{ left = {x} top = {y} file = "{outname}" }}')
        return c

    def put_stretch(name, outname, w_design, h_design=None, x_design=None, y_design=None):
        """9-slice stretch of a component to a design width"""
        c = man[name]
        m = c["design"]["margin"]
        h_design = h_design or c["design"]["h"]
        wpx = round((w_design + 2 * m) * 3)
        hpx = round((h_design + 2 * m) * 3)
        pre = c["nine_slice"]["prefix"].replace("slices/", "").replace("_*.png", "")
        img = scaled(nine_compose(sdir, pre, c["nine_slice"]["inset_px"], wpx, hpx), ratio)
        save(img, os.path.join(tdir, outname + ".png"))
        cx = (x_design if x_design is not None else c["place"]["x"] + m) - m
        cyc = y_design if y_design is not None else c["place"]["y"] + m
        cy = cyc - m
        P(f'+ image {{ left = {X(cx, ts)} top = {Y(cy, ts, cyc)} file = "{outname}.png" }}')

    def label(x, y, w, h, text, font, color, align="left", ident=None):
        """GRUB draws label text from the TOP of the box, so centre the line box vertically in (y, h)"""
        idp = f'id = "{ident}" ' if ident else ""
        fam, size = font.split(" ")[0], font.split(" ")[-1]
        asc, desc = pf2_vmetrics(os.path.join(ctx.fontdir, f"{fam}-{size}.pf2"))
        lh = (asc + desc) / ts
        ytop = y + (h - lh) / 2.0
        P(f'+ label {{ {idp}left = {X(x, ts)} top = {Y(ytop, ts, y + h / 2.0)} width = {px(w, ts)} height = {px(lh, ts)} '
          f'text = "{text}" font = "{font}" color = "{color}" align = "{align}" }}')

    fonts = make_fonts(ctx, theme, os.path.join(ctx.fontdir))
    ctx.fontnames[theme] = fonts

    # ---- global properties
    glass = "canvas-glass" in man
    bg = Image.open(os.path.join(adir, man["canvas-glass" if glass else "canvas"]["file"])).convert("RGB")
    sc_ = max(ctx.w / bg.width, ctx.h / bg.height) * 1.06
    bgr = bg.resize((round(bg.width * sc_), round(bg.height * sc_)), Image.LANCZOS)
    l_ = (bgr.width - ctx.w) // 2
    t_ = int(round(bgr.height * 336.0 / 720.0 - ctx.box_center))      # canvas box centre -> screen box centre
    t_ = max(0, min(bgr.height - ctx.h, t_))
    bgr.crop((l_, t_, l_ + ctx.w, t_ + ctx.h)).convert("RGB").save(os.path.join(tdir, "background.jpg"), quality=92, optimize=True)
    P(f"# Versora / {TITLES[theme]} - Ventoy GRUB theme ({ctx.w}x{ctx.h})")
    P("# generated by build.py - edit src/ and rebuild, or run tools/versora.py sync for live stats")
    P('title-text: ""')
    P('desktop-image: "background.jpg"')
    P(f'desktop-color: "{"#101018" if theme != "clay" else "#efeafa"}"')
    P('terminal-box: "dialog_*.png"')
    dl = man.get("dialog-box")
    if dl and export_slices(sdir, f"{theme}_24_dialog-box", ratio, tdir, "dialog"):
        dx, dy = 330 + 24, 80 + 24
        P(f"terminal-left = {px(dx, ts)}") if False else None
        P(f'terminal-left: "{X(400, ts)}"')
        P(f'terminal-top: "{Y(170, ts)}"')
        P(f'terminal-width: "{px(480, ts)}"')
        P(f'terminal-height: "{px(340, ts)}"')
        P(f'terminal-border: "{px(18, ts)}"')
    else:
        P('terminal-box: ""') if False else None
    P()

    # ---- static chrome (order = z-order)
    put("main-box")
    put("box-header")
    put("box-footer")
    put("column-header")
    put("path-bar")
    put("count-pill")
    put("brand-lockup")
    put("theme-icon")

    # status chips (x/width measured from the design render)
    put_stretch("status-chip-ready", "chip_ready", 75, x_design=902, y_design=21)
    put_stretch("status-chip", "chip_mode", 80, x_design=987, y_design=21)
    put_stretch("status-chip", "chip_ver", 118, x_design=1078, y_design=21)

    # list-row / selected-row slices for boot_menu
    selfile = "/tmp/_sel.png"
    sim = Image.open(os.path.join(adir, f"{theme}_13_selected-row.png")).convert("RGBA")
    msel = man["selected-row"]["design"]["margin"]
    cr = max(0, round((msel - 2) * 3))   # drop wide glow, keep 2 design units like Fusion
    if cr:
        sim = sim.crop((cr, cr, sim.width - cr, sim.height - cr))
    sim.save(selfile)
    Hsel = round(sim.height * ratio)
    cpad = int(Hsel * 0.29)
    recut(selfile, ratio, cpad, tdir, "sel")
    # list-row image is 46 high (no shadow margin); stretch to the same 50 high box
    rowim = Image.open(os.path.join(adir, f"{theme}_12_list-row.png")).convert("RGBA")
    rowim = rowim.resize((rowim.width, round(rowim.height * 50 / 46)), Image.LANCZOS)
    rowim.save("/tmp/_row.png")
    recut("/tmp/_row.png", ratio, cpad, tdir, "row")

    # icons (Ventoy menu_class icons live in <theme>/icons)
    icons = os.path.join(tdir, "icons")
    os.makedirs(icons)
    isz = px(36, ts)
    def icon(src, dest):
        f = os.path.join(adir, f"{theme}_14_row-icon-{src}.png")
        img = Image.open(f).convert("RGBA").resize((isz, isz), Image.LANCZOS)
        save(img, os.path.join(icons, dest + ".png"))
    icon("folder", "vtoydir")
    icon("back", "vtoyret")
    for k in ("vtoyiso", "vtoywim", "vtoyimg", "vtoyefi", "vtoyvhd", "vtoyvtoy", "F4boot", "F5tool", "F6ext", "F2power"):
        icon("iso", k)

    # scrollbar (flat, accent coloured)
    acc = hex2rgb(pal["accent"])
    sb = px(6, ts)
    for p in SLICES:
        im = Image.new("RGBA", (sb // 2 if p in ("nw", "ne", "sw", "se") else sb // 2, sb // 2), (0, 0, 0, 0))
        save(im, os.path.join(tdir, f"sbframe_{p}.png"))
    r = max(2, sb // 2)
    base = Image.new("RGBA", (r * 3, r * 3), (0, 0, 0, 0))
    from PIL import ImageDraw
    ImageDraw.Draw(base).rounded_rectangle((0, 0, r * 3 - 1, r * 3 - 1), radius=r, fill=acc + (230,))
    parts = {"nw": (0, 0, r, r), "n": (r, 0, 2 * r, r), "ne": (2 * r, 0, 3 * r, r),
             "w": (0, r, r, 2 * r), "c": (r, r, 2 * r, 2 * r), "e": (2 * r, r, 3 * r, 2 * r),
             "sw": (0, 2 * r, r, 3 * r), "s": (r, 2 * r, 2 * r, 3 * r), "se": (2 * r, 2 * r, 3 * r, 3 * r)}
    for p, box in parts.items():
        save(base.crop(box), os.path.join(tdir, f"sbthumb_{p}.png"))

    # ---- header text
    mono, monob, monol = fonts["mono"], fonts["monob"], fonts["monol"]
    ct = pal["text"]; cm = pal["muted"]; ca = pal["accent"]

    def fontfile(name):
        return os.path.join(ctx.fontdir, f"{name.split(' ')[0]}-{name.split(' ')[-1]}.pf2")

    # brand sub-title: "|  BOOT MANAGER" after the wordmark
    lk = Image.open(os.path.join(adir, man["brand-lockup"]["file"])).convert("RGBA")
    bb = lk.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    sep_x = man["brand-lockup"]["place"]["x"] + bb[2] / 3.0 + 14
    label(sep_x, 24, 6, 24, "|", mono, cm)
    label(sep_x + 13, 24, 160, 24, "BOOT MANAGER", mono, cm)
    label(902 + 27, 21, 44, 29, "Ready", monol, ct)
    label(987, 21, 80, 29, "Ventoy", monol, ct, "center")
    label(1078, 21, 118, 29, "F6 \u00b7 BIOS", monol, ct, "center")     # F6 opens ventoy_grub.cfg: restart to BIOS / UEFI setup

    # ---- main box texts
    cf = fontfile(fonts["crumb"])
    x0 = 346.0
    gap = 8.0
    w_drive = pf2_width(cf, "Drive") / ts
    w_sep = pf2_width(cf, "\u203a") / ts
    label(x0, 90, w_drive + 4, 44, "Drive", fonts["crumb"], cm)
    label(x0 + w_drive + gap, 90, w_sep + 4, 44, "\u203a", fonts["crumb"], cm)
    label(x0 + w_drive + w_sep + 2 * gap, 90, 300, 44, "Boot images", fonts["crumb"], ct)
    label(892, 97, 88, 29, "images", monol, ca, "center", "vs_count")  # replaced by sync with the real count
    label(356, 156, 120, 24, "NAME", mono, cm)
    label(300, 554, 690, 40, "@VTOY_HOTKEY_TIP@", mono, cm)

    # Ventoy mode flags (empty unless active)
    for i, tag in enumerate(("@VTOY_MEM_DISK@", "@VTOY_ISO_RAW@", "@VTOY_GRUB2_MODE@", "@VTOY_WIMBOOT_MODE@", "@VTOY_ISO_UEFI_DRV@")):
        label(300 + i * 114, 21, 112, 29, tag, monob, "#fbbf24" if theme != "clay" else "#b45309", "center")

    # ---- control bar : buttons + keycaps (x / width measured from the design render)
    keys = [("Enter", "Boot", True), ("\u2191 \u2193", "Move", False), ("Esc", "Back", False),
            ("F2", "Browse", False), ("F5", "Tools", False), ("F7", "Mode", False)]
    BTN = [(42, 109.3, 53, 12), (162, 97.3, 40, 10.7), (270, 96, 40, 10.7), (377.3, 102, 32, 10.7), (490, 96, 32, 10.7), (597.3, 91, 32, 10.7)]
    for i, ((k, lab, primary), (bx, bw, kw, gp)) in enumerate(zip(keys, BTN)):
        nm = "button-primary" if primary else "button"
        plate = nm in man and "file" in man[nm]
        if plate:
            put_stretch(nm, f"btn{i}", bw, 40, x_design=bx, y_design=639)
        put_stretch("keycap-primary" if primary else "keycap", f"key{i}", kw, 26, x_design=bx + 6, y_design=646)
        label(bx + 6, 646, kw, 26, k, fonts["monob"], pal["ink"] if primary else ca, "center")
        label(bx + 6 + kw + gp, 638, bw - kw - gp - 8, 40, lab, fonts["btn"], (pal["ink"] if plate else ct) if primary else ct)

    # ---- stat rings + text
    rings = {n: man.get(f"stat-ring-{n}") for n in ("used", "free", "total", "track")}
    if all(rings.values()):
        for n in ("track", "used", "free", "total"):
            f = os.path.join(adir, rings[n]["file"])
            save(scaled(Image.open(f).convert("RGBA"), ratio), os.path.join(tdir, f"ring_{n}.png"))
        # initial arcs are empty until `versora.py sync` draws real values
        geo = ring_geometry(os.path.join(adir, rings["total"]["file"]), os.path.join(adir, rings["used"]["file"]),
                            os.path.join(adir, rings["free"]["file"]), ratio)
        geo["ratio"] = ratio
        geo["theme"] = theme
        json.dump(geo, open(os.path.join(tdir, "ring.json"), "w"))
        empty = Image.new("RGBA", tuple(scaled(Image.open(os.path.join(adir, rings["used"]["file"])), ratio).size), (0, 0, 0, 0))
        save(empty, os.path.join(tdir, "ring_used.png"))
        save(empty, os.path.join(tdir, "ring_free.png"))
        sc = man.get("stat-card")
        names = [("used", "USED"), ("free", "FREE"), ("total", "TOTAL")]
        for n, title in names:
            c = rings[n]
            m = c["design"]["margin"]
            ox, oy = c["place"]["x"], c["place"]["y"]
            if sc:
                pitch = {"used": 0, "free": 1, "total": 2}[n]
                f = os.path.join(adir, sc["file"])
                cim = scaled(Image.open(f).convert("RGBA"), ratio)
                save(cim, os.path.join(tdir, "stat_card.png"))
                P(f'+ image {{ left = {X(698 + 184 * pitch - 2, ts)} top = {Y(sc["place"]["y"], ts, 616)} file = "stat_card.png" }}')
            P(f'+ image {{ left = {X(ox, ts)} top = {Y(oy, ts, oy + m)} file = "ring_track.png" }}')
            if n != "track":
                P(f'+ image {{ left = {X(ox, ts)} top = {Y(oy, ts, oy + m)} file = "ring_{n}.png" }}')
            cx, cy = ox + m, oy + m
            label(cx, cy, 54, 54, "--%%" if n != "total" else "100%%", fonts["monob"], ct, "center", f"vs_{n}_pct")
            label(cx + 66, cy, 88, 14, title, mono, cm)
            label(cx + 66, cy + 15, 120, 24, "--", fonts["value"], ct, "left", f"vs_{n}_val")
            label(cx + 66, cy + 41, 120, 12, "run sync" if n != "total" else "USB drive", mono, cm, "left", f"vs_{n}_sub")
        ctx.statpos[theme] = {n: dict(ox=rings[n]["place"]["x"], oy=rings[n]["place"]["y"], m=rings[n]["design"]["margin"]) for n in ("used", "free", "total")}

    # ---- boot menu (must come last so it draws above static chrome)
    P()
    mx, my, mw, mh = 292, 186, 700, 350
    P("+ boot_menu {")
    P(f"  left = {X(mx, ts)}")
    P(f"  top = {Y(my, ts)}")
    P(f"  width = {px(mw, ts)}")
    P(f"  height = {px(mh, ts)}")
    P(f'  item_font = "{fonts["row"]}"')
    P(f'  selected_item_font = "{fonts["rowsel"]}"')
    P(f'  item_color = "{ct}"')
    P(f'  selected_item_color = "{pal["ink"]}"')
    P(f"  icon_width = {isz}")
    P(f"  icon_height = {isz}")
    nwh = cpad
    P(f"  item_height = {Hsel - 2 * nwh}")
    P("  item_padding = 0")
    P(f"  item_icon_space = {px(14, ts)}")
    P(f"  item_spacing = {2 * nwh}")
    P('  item_pixmap_style = "row_*.png"')
    P('  selected_item_pixmap_style = "sel_*.png"')
    P("  scrollbar = true")
    P(f"  scrollbar_width = {sb}")
    P('  scrollbar_frame = "sbframe_*.png"')
    P('  scrollbar_thumb = "sbthumb_*.png"')
    P("}")
    P()
    # timeout (only visible while a timeout runs)
    P("+ label {")
    P('  id = "__timeout__"')
    P(f"  left = {X(276, ts)} top = {Y(598, ts)} width = {px(728, ts)} height = {px(20, ts)}")
    P('  text = "@TIMEOUT_NOTIFICATION_MIDDLE@"')
    P(f'  font = "{mono}" color = "{ca}" align = "center"')
    P("}")

    # GRUB paints the FIRST defined component on top, so emit components in reverse
    head, blocks = [], []
    for ln in L:
        if ln.startswith("+ "):
            blocks.append([ln])
        elif blocks and ln.strip():
            blocks[-1].append(ln)
        elif not blocks and ln.strip():
            head.append(ln)
    out = head + [""] + ["\n".join(b) for b in reversed(blocks)]
    open(os.path.join(tdir, "theme.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    # where Ventoy should print its own version text (bottom-left strip) + resolution, for ventoy.json
    json.dump({"res": f"{ctx.w}x{ctx.h}",
               "ventoy_left": "3%",      # INTEGER percent only: Ventoy's GRUB aborts on values like "3.12%"
               "ventoy_top": "97%",
               "ventoy_color": pal["muted"]}, open(os.path.join(tdir, "meta.json"), "w"), indent=1)
    return tdir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=os.path.join(ROOT, "build", "assets"))
    ap.add_argument("--fonts", default=os.path.join(ROOT, "build", "fonts"))
    ap.add_argument("--mkfont", default=shutil.which("grub-mkfont") or shutil.which("grub2-mkfont") or "grub-mkfont")
    ap.add_argument("--out", default=os.path.join(ROOT, "ventoy", "themes"))
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--suffix", default="", help="folder suffix (default: -<res>, e.g. -1280x720)")
    ap.add_argument("--themes", default="fusion,midnight,graphite,verdant,clay,liquid")
    a = ap.parse_args()
    ctx = Ctx()
    ctx.assets, ctx.fonts, ctx.mkfont = a.assets, a.fonts, a.mkfont
    ctx.w, ctx.h = [int(v) for v in a.res.split("x")]
    ctx.ts = min(ctx.w / 1280.0, ctx.h / 720.0) * ui_factor(ctx.w)
    ctx.suffix = a.suffix or f"-{a.res}"     # every folder name carries its size: Ventoy resolution_fit matches AxB in the path
    OFF[0] = int(round((ctx.w - 1280 * ctx.ts) / 2))
    # three zones: header pinned to the top, bottom bar pinned to the bottom, menu box centred in the space between
    mg = max(20, round(0.045 * ctx.h))
    header_bottom = mg + 48 * ctx.ts
    bottom_top = ctx.h - mg - 70 * ctx.ts
    ctx.box_center = (header_bottom + bottom_top) / 2.0
    ZOFF["h"] = int(round(mg - 12 * ctx.ts))
    ZOFF["b"] = int(round((ctx.h - mg) - 686 * ctx.ts))
    ZOFF["m"] = int(round(ctx.box_center - 336 * ctx.ts))
    ctx.man = load_manifest(a.assets)
    ctx.fontdir = os.path.join(a.out, "fonts")
    ctx.fontfiles, ctx.fontnames, ctx.statpos = [], {}, {}
    os.makedirs(a.out, exist_ok=True)
    for t in a.themes.split(","):
        print("building", t, flush=True)
        build_theme(ctx, t, a.out)



if __name__ == "__main__":
    main()
