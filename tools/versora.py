#!/usr/bin/env python3
"""Versora for Ventoy - name parser + sync tool (pure Python 3, no installs needed).

  python versora.py names  <file-or-folder> [...]   preview parsed names
  python versora.py sync   <USB drive root>         parse names -> ventoy.json menu_alias,
                                                    update disk stats / image count in themes
  python versora.py theme  <name|all> <USB drive>   write the theme config for the themes on the USB:
                                                    fusion, midnight, graphite, verdant, clay, liquid or all.
                                                    "all" puts the six names into F5 > Theme Select.
      --variant standard|compact|large|xlarge       UI size for UEFI (default standard); legacy BIOS always
                                                    gets compact. large = Full HD and up, xlarge = 4K.
      --default clay                                theme that starts first when several are listed
  python versora.py selftest                        run parser tests

Options for sync: --dry-run  --order "name edition version"|"name version edition"
                  --size (append size to name)  --theme fusion (only this theme's stats)
Hand-written menu_alias entries are never touched; only entries this tool made are replaced.
Stats rings need Pillow (pip install pillow); everything else works without it.
"""
import argparse, json, os, re, shutil, sys

EXTS = (".iso", ".wim", ".img", ".vhd", ".vhdx", ".efi", ".vtoy")

# ---------------------------------------------------------------- name parser
ARCH_RE = re.compile(r"^(x64|x86|x32|amd64|i[3-6]86|arm64|aarch64|armhf|armv7|64bit|32bit|win64|win32|ia32|intel|amd)$")
NOISE = set("""dvd dvd1 dvd2 dvd9 cd bd iso img install installation media offline online release final stable latest
 en us gb english international multi intl lang x64v1 x64v2 x64v3 client consumer consumers business editions edition
 version ver v retail vl mlf mlf_x23 oem eval evaluation sw boot bootable image official updated update refresh
 u1 u2 u3 sp1 sp2 sp3 arm sha256 sum release_candidate rc live-iso""".split())
EDITIONS = {  # lowercase token -> display
    "desktop": "Desktop", "server": "Server", "netinst": "Netinst", "minimal": "Minimal", "live": "Live",
    "installer": "Installer", "workstation": "Workstation", "cinnamon": "Cinnamon", "kde": "KDE", "gnome": "GNOME",
    "xfce": "XFCE", "mate": "MATE", "lxqt": "LXQt", "lxde": "LXDE", "budgie": "Budgie", "studio": "Studio",
    "core": "Core", "lite": "Lite", "standard": "Standard", "pro": "Pro", "home": "Home", "enterprise": "Enterprise",
    "education": "Education", "ltsc": "LTSC", "ltsb": "LTSB", "iot": "IoT", "datacenter": "Datacenter",
    "plasma": "Plasma", "i3": "i3", "sway": "Sway", "cosmic": "COSMIC", "unity": "Unity", "security": "Security",
    "everything": "Everything", "boot": "Boot", "dvd-full": "Full",
}
FEATURE_RE = re.compile(r"^(\d{2}h\d)$", re.I)          # 23h2, 26h6 ...
VERSION_RE = re.compile(r"^v?(\d{1,4}(?:\.\d{1,4}){0,4})$")

DISTROS = [  # (regex on lowercase token string, canonical name)  -- first match wins
    (r"kubuntu", "Kubuntu"), (r"xubuntu", "Xubuntu"), (r"lubuntu", "Lubuntu"), (r"edubuntu", "Edubuntu"),
    (r"ubuntu ?(mate|budgie|studio|unity|cinnamon|kylin)", "Ubuntu {0}"), (r"ubuntu", "Ubuntu"),
    (r"linux ?mint|linuxmint", "Linux Mint"), (r"lmde", "LMDE"),
    (r"debian", "Debian"), (r"fedora", "Fedora"), (r"arch ?linux|archlinux", "Arch Linux"),
    (r"endeavour ?os|endeavouros", "EndeavourOS"), (r"manjaro", "Manjaro"), (r"garuda", "Garuda"),
    (r"kali ?linux|kali", "Kali Linux"), (r"parrot", "Parrot OS"), (r"tails", "Tails"),
    (r"opensuse ?(leap|tumbleweed|microos)|opensuse", "openSUSE {0}"), (r"suse ?linux|sles", "SUSE Linux"),
    (r"centos ?stream", "CentOS Stream"), (r"centos", "CentOS"), (r"rocky ?(linux)?|rockylinux", "Rocky Linux"),
    (r"alma ?(linux)?|almalinux", "AlmaLinux"), (r"rhel|red ?hat", "RHEL"), (r"oracle ?linux", "Oracle Linux"),
    (r"elementary ?(os)?|elementaryos", "elementary OS"), (r"zorin ?(os)?|zorinos", "Zorin OS"),
    (r"pop ?_?os|popos|pop!", "Pop!_OS"), (r"nixos|nix os", "NixOS"), (r"gentoo", "Gentoo"),
    (r"void ?linux|void", "Void Linux"), (r"alpine", "Alpine"), (r"slackware", "Slackware"),
    (r"mx ?linux|mx", "MX Linux"), (r"antix", "antiX"), (r"deepin", "Deepin"), (r"q4os", "Q4OS"),
    (r"proxmox ?(ve|backup|mail)?|proxmox", "Proxmox {0}"), (r"truenas ?(scale|core)?|truenas", "TrueNAS {0}"),
    (r"opnsense", "OPNsense"), (r"pfsense", "pfSense"), (r"freebsd", "FreeBSD"), (r"openbsd", "OpenBSD"),
    (r"netbsd", "NetBSD"), (r"haiku", "Haiku"), (r"reactos", "ReactOS"), (r"tiny ?core|tinycore", "Tiny Core"),
    (r"clonezilla", "Clonezilla"), (r"rescuezilla", "Rescuezilla"), (r"gparted ?(live)?|gparted", "GParted Live"),
    (r"system ?rescue(cd)?|systemrescue", "SystemRescue"), (r"memtest ?86\+?|memtest", "Memtest86+"),
    (r"hiren'?s ?boot ?cd ?(pe)?|hbcd", "Hiren's BootCD PE"), (r"sergei ?strelec", "Sergei Strelec"),
    (r"medicat", "Medicat"), (r"puppy ?(linux)?|puppy", "Puppy Linux"), (r"bodhi", "Bodhi Linux"),
    (r"solus", "Solus"), (r"nobara", "Nobara"), (r"bazzite", "Bazzite"), (r"steamos", "SteamOS"),
    (r"chimera", "Chimera"), (r"qubes", "Qubes OS"), (r"whonix", "Whonix"), (r"vyos", "VyOS"),
    (r"esxi|vmware ?vsphere", "VMware ESXi"), (r"xcp ?ng|xcp-ng", "XCP-ng"),
]
WIN_VER = {"11": "11", "10": "10", "8.1": "8.1", "81": "8.1", "8": "8", "7": "7", "xp": "XP", "vista": "Vista"}


def _title(w):
    return EDITIONS.get(w.lower(), w[:1].upper() + w[1:])


def _tokens(stem):
    s = stem
    s = re.sub(r"(?i)x86[_\-]64", "x64", s)
    s = re.sub(r"(?i)pop[!_\-]*os", "pop os", s)
    s = re.sub(r"(?i)(\d+)[_\-]bit", r"\1bit", s)
    s = re.sub(r"(?i)(windows)(\d)", r"\1 \2", s)           # Windows11 -> Windows 11
    s = re.sub(r"(?i)(?<![a-z])(win)(\d{1,2})(?!\d)", r"\1 \2", s)  # Win10 -> Win 10
    s = re.sub(r"(?i)(?<![0-9a-z])(\d{2}h\d)(?![0-9a-z])", r" \1 ", s)             # glue-proof 22H2
    s = re.sub(r"[\s_\-\[\]\(\)\{\},+]+", " ", s).strip()
    return [t for t in s.split(" ") if t]


def _is_junk(t):
    tl = t.lower()
    if ARCH_RE.match(tl) or tl in NOISE:
        return True
    if re.fullmatch(r"[0-9a-f]{8,}", tl):                    # hashes
        return True
    if re.fullmatch(r"\d{6,8}", tl):                         # dates / builds like 240113
        return True
    if re.fullmatch(r"x\d{2}-?\d{4,6}", tl):                 # X23-12345
        return True
    if re.fullmatch(r"(linux\d{2,3}|\d+\.\d+\.\d+\.\d+)", tl):
        return True
    return False


def _compose(name, edition, version, order):
    parts = [name]
    seq = order.split()
    for key in seq[1:]:
        if key == "edition" and edition:
            parts.append(" ".join(edition))
        if key == "version" and version:
            parts.append(version)
    return " ".join(parts)


def parse_name(filename, order="name edition version"):
    """'Windows11_Client_x64_26h6.iso' -> 'Windows 11 26H6'"""
    base = os.path.basename(filename.replace("\\", "/"))
    stem = base
    low = stem.lower()
    for e in EXTS:
        if low.endswith(e):
            stem = stem[: -len(e)]
            break
    toks = _tokens(stem)
    if not toks:
        return base
    lows = [t.lower() for t in toks]

    # ---------- Windows
    wi = next((i for i, t in enumerate(lows) if t in ("windows", "win")), None)
    if wi is not None:
        window = lows[wi + 1: wi + 5]
        srv = "server" in window[:1] or (window[:1] == ["server"])
        if srv:
            yr = next((t for t in lows[wi + 2: wi + 6] if re.fullmatch(r"20\d\d(r2)?", t)), None)
            name = "Windows Server" + (" " + yr.upper() if yr else "")
        else:
            wv = next((t for t in window if t in WIN_VER), None)
            if wv:
                name = "Windows " + WIN_VER[wv]
            else:
                name = None
        if name:
            edition, feature = [], None
            for t in toks[wi + 1:]:
                tl = t.lower()
                if FEATURE_RE.match(tl):
                    feature = t.upper()
                elif tl in ("pro", "home", "enterprise", "education", "ltsc", "ltsb", "iot", "datacenter", "standard"):
                    d = EDITIONS[tl]
                    if d not in edition:
                        edition.append(d)
            if not feature and not srv:
                m = next((t for t in lows if re.fullmatch(r"(1[0-9]{3}|2[0-9]h[12])", t) and t not in WIN_VER), None)
                if m and re.fullmatch(r"1[5-9]\d\d", m):
                    feature = m
                ltsc = next((t for t in lows if re.fullmatch(r"20(15|16|19|21|24)", t)), None)
                if ltsc and "ltsc" in lows:
                    feature = ltsc
            return _compose(name, edition[:2], feature, order)

    # ---------- known distributions
    joined = " ".join(lows)
    for rx, canon in DISTROS:
        m = re.match(r"(?:^|.*?\b)(" + rx + r")(?=\b|\d|$)", joined)
        if not m or m.start(1) > 6 and not re.match(r"^[\w\s]{0,6}$", joined[: m.start(1)]):
            continue
        used = m.group(1)
        grp = None
        mm = re.match(rx, used)
        if mm and mm.groups():
            grp = next((g for g in mm.groups() if g), None)
        if "{0}" in canon:
            canon = canon.format((grp or "").strip()).strip()
            canon = " ".join(w if w.isupper() else w.capitalize() if w.islower() and canon.split()[0] != w else w
                             for w in canon.split())
            canon = canon.replace("Ve", "VE").replace("Opensuse", "openSUSE").replace("Scale", "SCALE").replace("Core", "CORE") if canon.startswith(("Proxmox", "TrueNAS", "openSUSE")) else canon
        rest = joined[m.end(1):].split()
        rest_orig = toks[len(joined[: m.end(1)].split()) - (1 if joined[: m.end(1)].endswith(" ") else 0):]
        # use tokens after the consumed words
        consumed = len(joined[: m.end(1)].split())
        rest = toks[consumed:]
        version, edition = None, []
        for t in rest:
            tl = t.lower()
            if _is_junk(t):
                continue
            if version is None and VERSION_RE.match(tl):
                version = VERSION_RE.match(tl).group(1)
                continue
            if FEATURE_RE.match(tl) and version is None:
                version = t.upper()
                continue
            if tl in EDITIONS and EDITIONS[tl] not in edition:
                edition.append(EDITIONS[tl])
        if "Live" in edition and len(edition) > 1:
            edition.remove("Live")
        if canon in ("Tails",) or "Live" in canon:
            edition = [e for e in edition if e != "Live"]
        return _compose(canon, edition[:2], version, order)

    # ---------- generic fallback: keep leading words, first version
    name_parts, version, edition = [], None, []
    for t in toks:
        tl = t.lower()
        if _is_junk(t):
            continue
        if VERSION_RE.match(tl) or FEATURE_RE.match(tl):
            if version is None:
                version = VERSION_RE.match(tl).group(1) if VERSION_RE.match(tl) else t.upper()
            continue
        if tl in EDITIONS and name_parts:
            if EDITIONS[tl] not in edition:
                edition.append(EDITIONS[tl])
            continue
        if version is None and not edition and len(name_parts) < 4:
            name_parts.append(t if (t.isupper() or any(c.isupper() for c in t[1:])) else t[:1].upper() + t[1:])
    name = " ".join(name_parts) or stem
    return _compose(name, edition[:2], version, order)


def arch_of(filename):
    f = filename.lower()
    if re.search(r"arm64|aarch64", f):
        return "ARM64"
    if re.search(r"x86_64|x64|amd64|64bit|win64", f):
        return "x64"
    if re.search(r"i[3-6]86|x86|32bit|win32", f):
        return "x86"
    return ""


TESTS = [
    ("Windows11_Client_x64_26h6.iso", "Windows 11 26H6"),
    ("Win11_24H2_English_x64.iso", "Windows 11 24H2"),
    ("Win10_22H2_English_x64v1.iso", "Windows 10 22H2"),
    ("en-us_windows_11_consumer_editions_version_24h2_x64_dvd_abc123.iso", "Windows 11 24H2"),
    ("Windows_Server_2022_x64.iso", "Windows Server 2022"),
    ("SW_DVD9_Win_Pro_10_22H2_64BIT_English_Pro_Ent_EDU_N_MLF_X23-12345.ISO", "Windows 10 Pro 22H2"),
    ("ubuntu-24.04.1-desktop-amd64.iso", "Ubuntu Desktop 24.04.1"),
    ("ubuntu-22.04.3-live-server-amd64.iso", "Ubuntu Server 22.04.3"),
    ("Fedora-Workstation-Live-x86_64-40-1.14.iso", "Fedora Workstation 40"),
    ("archlinux-2025.01.01-x86_64.iso", "Arch Linux 2025.01.01"),
    ("debian-12.5.0-amd64-netinst.iso", "Debian Netinst 12.5.0"),
    ("kali-linux-2024.1-installer-amd64.iso", "Kali Linux Installer 2024.1"),
    ("kali-linux-2024.1-live-amd64.iso", "Kali Linux Live 2024.1"),
    ("linuxmint-21.3-cinnamon-64bit.iso", "Linux Mint Cinnamon 21.3"),
    ("clonezilla-live-3.1.2-9-amd64.iso", "Clonezilla Live 3.1.2"),
    ("proxmox-ve_8.2-1.iso", "Proxmox VE 8.2"),
    ("pop-os_22.04_amd64_intel_21.iso", "Pop!_OS 22.04"),
    ("manjaro-kde-23.1.3-240113-linux66.iso", "Manjaro KDE 23.1.3"),
    ("rocky-9.3-x86_64-dvd.iso", "Rocky Linux 9.3"),
    ("AlmaLinux-9.3-x86_64-dvd.iso", "AlmaLinux 9.3"),
    ("CentOS-Stream-9-latest-x86_64-dvd1.iso", "CentOS Stream 9"),
    ("Zorin-OS-17-Core-64-bit.iso", "Zorin OS Core 17"),
    ("openSUSE-Tumbleweed-DVD-x86_64-Snapshot20240101.iso", "openSUSE Tumbleweed"),
    ("Tails-amd64-6.0.img", "Tails 6.0"),
    ("gparted-live-1.5.0-6-amd64.iso", "GParted Live 1.5.0"),
    ("TrueNAS-SCALE-24.04.0.iso", "TrueNAS SCALE 24.04.0"),
]


def selftest():
    bad = 0
    for src, want in TESTS:
        got = parse_name(src)
        ok = got == want
        bad += (not ok)
        print(("ok   " if ok else "FAIL ") + f"{src}  ->  {got}" + ("" if ok else f"   (want {want})"))
    print(f"{len(TESTS) - bad}/{len(TESTS)} passed")
    return bad


# ------------------------------------------------------------------ sync
def _human(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return (f"{n:.0f} {u}" if u in ("B", "KB") else f"{n:.1f} {u}".replace(".0 ", " ") if n >= 100 * 1 and False else f"{n:.1f} {u}")
        n /= 1024


def _fstype(root):
    try:
        if os.name == "nt":
            import ctypes
            buf = ctypes.create_unicode_buffer(32)
            drv = os.path.splitdrive(os.path.abspath(root))[0] + "\\"
            ctypes.windll.kernel32.GetVolumeInformationW(drv, None, 0, None, None, None, buf, 32)
            return buf.value or "?"
        best = ("", "?")
        for line in open("/proc/mounts"):
            dev, mnt, fs = line.split()[:3]
            if os.path.abspath(root).startswith(mnt) and len(mnt) >= len(best[0]):
                best = (mnt, fs)
        return {"exfat": "exFAT", "vfat": "FAT32", "ntfs": "NTFS", "fuseblk": "NTFS"}.get(best[1], best[1])
    except Exception:
        return "?"


def scan_images(root):
    out = []
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root).replace("\\", "/")
        if rel == ".":
            rel = ""
        dn[:] = [d for d in dn if not d.startswith(".") and d.lower() not in ("ventoy", "system volume information", "$recycle.bin")]
        for f in fn:
            if f.lower().endswith(EXTS) and not f.startswith("._"):
                out.append(("/" + rel + "/" + f if rel else "/" + f, os.path.getsize(os.path.join(dp, f))))
    return sorted(out)


def build_aliases(images, order, with_size):
    rows = []
    for path, size in images:
        rows.append([path, parse_name(path, order), size])
    seen = {}
    for r in rows:
        seen.setdefault(r[1], []).append(r)
    for name, grp in seen.items():
        if len(grp) > 1:
            for i, r in enumerate(grp):
                a = arch_of(os.path.basename(r[0]))
                arches = {arch_of(os.path.basename(x[0])) for x in grp}
                r[1] = name + (f" {a}" if a and len(arches) > 1 else f" ({i + 1})")
    if with_size:
        for r in rows:
            r[1] += f" \u00b7 {_human(r[2])}"
    return rows


def update_theme_stats(tdir, used, free, total, nimg, fs):
    tf = os.path.join(tdir, "theme.txt")
    if not os.path.exists(tf):
        return False
    txt = open(tf, encoding="utf-8").read()

    def setlabel(txt, ident, value):
        value = value.replace("%", "%%").replace('"', "'")
        return re.sub(r'(id = "%s".*?text = ")[^"]*(")' % ident, lambda m: m.group(1) + value + m.group(2), txt, flags=re.S | re.M)

    pu = round(used * 100 / total) if total else 0
    vals = {"vs_used_pct": f"{pu}%", "vs_free_pct": f"{100 - pu}%", "vs_total_pct": "100%",
            "vs_used_val": _human(used), "vs_free_val": _human(free), "vs_total_val": _human(total),
            "vs_used_sub": f"{nimg} images", "vs_free_sub": fs, "vs_total_sub": "USB drive",
            "vs_count": f"{nimg} images"}
    for k, v in vals.items():
        txt = setlabel(txt, k, v)
    open(tf, "w", encoding="utf-8").write(txt)
    draw_rings(tdir, {"used": used / total if total else 0, "free": free / total if total else 0})
    return True


def draw_rings(tdir, fracs):
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError:
        print("  (Pillow missing: ring arcs not drawn - pip install pillow)")
        return
    g = json.load(open(os.path.join(tdir, "ring.json")))
    r_ = g["ratio"]; S = 4
    w, h = [round(v * r_) for v in g["size"]]
    for kind, frac in fracs.items():
        col = g["color_" + kind]
        rgb = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5))
        big = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        cx, cy, rr, wd = g["cx"] * r_ * S, g["cy"] * r_ * S, g["r"] * r_ * S, g["width"] * r_ * S
        if frac > 0.002:
            box = (cx - rr, cy - rr, cx + rr, cy + rr)
            end = -90 + 360 * min(frac, 0.9999)
            d.arc(box, -90, end, fill=rgb + (255,), width=int(wd))
            import math
            for ang in (-90, end):
                x = cx + rr * math.cos(math.radians(ang)); y = cy + rr * math.sin(math.radians(ang))
                d.ellipse((x - wd / 2, y - wd / 2, x + wd / 2, y + wd / 2), fill=rgb + (255,))
        arc = big.resize((w, h), Image.LANCZOS)
        glow = arc.filter(ImageFilter.GaussianBlur(w * 0.03))
        glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.45)))
        out = Image.alpha_composite(glow, arc)
        out.save(os.path.join(tdir, f"ring_{kind}.png"))


def sync(root, a):
    vdir = os.path.join(root, "ventoy")
    if not os.path.isdir(vdir):
        sys.exit(f"no 'ventoy' folder in {root} - pass the USB data partition root")
    jf = os.path.join(vdir, "ventoy.json")
    cfg = json.load(open(jf, encoding="utf-8")) if os.path.exists(jf) else {}
    state_f = os.path.join(vdir, "versora-aliases.json")
    mine = set(json.load(open(state_f))) if os.path.exists(state_f) else set()

    images = scan_images(root)
    rows = build_aliases(images, a.order, a.size)
    manual = [e for e in cfg.get("menu_alias", []) if e.get("image") not in mine]
    manual_paths = {e.get("image") for e in manual}
    gen = [{"image": p, "alias": n} for p, n, _ in rows if p not in manual_paths]
    cfg["menu_alias"] = manual + gen
    for p, n, _ in rows:
        print(f"  {os.path.basename(p):60.60s} -> {n}")
    total, used, free = shutil.disk_usage(root)
    print(f"{len(images)} images | used {_human(used)} free {_human(free)} total {_human(total)} | {_fstype(root)}")
    if a.dry_run:
        print("dry run: nothing written")
        return
    if os.path.exists(jf):
        shutil.copy(jf, jf + ".bak")
    json.dump(cfg, open(jf, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    json.dump(sorted(e["image"] for e in gen), open(state_f, "w"))
    troot = os.path.join(vdir, "themes")
    for d in sorted(os.listdir(troot)) if os.path.isdir(troot) else []:
        if d.startswith("versora-") and (not a.theme or d.startswith("versora-" + a.theme + "-")):
            ok = update_theme_stats(os.path.join(troot, d), used, free, total, len(images), _fstype(root))
            print("stats ->", d, "ok" if ok else "skipped")
    print("done. backup:", jf + ".bak")


# ------------------------------------------------------------------ theme config
THEME_ORDER = ["fusion", "midnight", "graphite", "verdant", "clay", "liquid"]
SUFFIX = {"compact": "-compact", "standard": "", "large": "-large", "xlarge": "-xlarge"}
GFX = {   # tried left to right by GRUB, the first mode the screen offers is used
    "compact": "1024x768,1280x1024,1280x800,1366x768,1440x900,1600x900,1920x1080",
    "standard": "1920x1080,1600x900,1440x900,1366x768,1280x1024,1280x800",
    "large": "1920x1080,2560x1440,1600x900",
    "xlarge": "3840x2160,2560x1440",
}


def scan_themes(troot):
    """{theme: {variant: folder}} for folders named versora-<theme>[-compact|-large|-xlarge][-v<version>]"""
    out = {}
    for d in sorted(os.listdir(troot)) if os.path.isdir(troot) else []:
        m = re.fullmatch(r"versora-([a-z]+?)(-compact|-large|-xlarge)?(?:-v[\d.]+)?", d)
        if m and os.path.exists(os.path.join(troot, d, "theme.txt")):
            variant = {"-compact": "compact", "-large": "large", "-xlarge": "xlarge"}.get(m.group(2), "standard")
            out.setdefault(m.group(1), {})[variant] = d
    return out


def theme_fonts(troot, folder):
    txt = open(os.path.join(troot, folder, "theme.txt"), encoding="utf-8").read()
    return [f"/ventoy/themes/fonts/{n}-{sz}.pf2" for n, sz in sorted(set(re.findall(r'"(VS\w+) \w+ (\d+)"', txt)))]


def make_theme_blocks(troot, names, variant="standard", default=None):
    """theme block (UEFI) + theme_legacy block. Each lists ONE folder per theme, so F5 > Theme Select shows names only."""
    found = scan_themes(troot)
    names = [n for n in THEME_ORDER if n in found] if names == ["all"] else names

    def blk(var):
        files, fonts, meta = [], [], None
        for n in names:
            if n not in found:
                sys.exit(f"theme '{n}' not found in {troot} (have: {', '.join(sorted(found)) or 'none'})")
            d = found[n].get(var)
            if not d:
                sys.exit(f"theme '{n}' has no '{var}' folder in {troot}")
            files.append(f"/ventoy/themes/{d}/theme.txt")
            for f in theme_fonts(troot, d):
                if f not in fonts:
                    fonts.append(f)
            mj = os.path.join(troot, d, "meta.json")
            if meta is None and os.path.exists(mj):
                meta = json.load(open(mj))
        meta = meta or {"ventoy_left": "3%", "ventoy_top": "97%", "ventoy_color": "#94a3b8"}
        b = {"file": files if len(files) > 1 else files[0]}
        if len(files) > 1:
            b["default_file"] = (names.index(default) + 1) if default in names else 1      # 1-based
        b.update({"gfxmode": GFX[var], "display_mode": "GUI", "ventoy_left": meta["ventoy_left"],
                  "ventoy_top": meta["ventoy_top"], "ventoy_color": meta["ventoy_color"], "fonts": fonts})
        return b

    return {"theme": blk(variant), "theme_legacy": blk("compact")}, names


def set_theme(root, name, variant, default, dry):
    vdir = os.path.join(root, "ventoy")
    if not os.path.isdir(vdir):
        sys.exit(f"no 'ventoy' folder in {root}")
    blocks, names = make_theme_blocks(os.path.join(vdir, "themes"), [name], variant, default)
    jf = os.path.join(vdir, "ventoy.json")
    cfg = json.load(open(jf, encoding="utf-8")) if os.path.exists(jf) else {}
    cfg.update(blocks)
    print(f"themes: {', '.join(names)}  |  UEFI: {variant}, legacy BIOS: compact  |  {len(blocks['theme']['fonts'])} fonts")
    if dry:
        print("dry run: nothing written")
        return
    if os.path.exists(jf):
        shutil.copy(jf, jf + ".bak")
    json.dump(cfg, open(jf, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    print("written:", jf, "(backup: ventoy.json.bak)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["names", "sync", "theme", "selftest"])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--order", default="name edition version")
    ap.add_argument("--size", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--theme")
    ap.add_argument("--variant", default="standard", choices=sorted(SUFFIX), help="theme command: UI size for UEFI")
    ap.add_argument("--default", help="theme command: theme that starts first, e.g. clay")
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(1 if selftest() else 0)
    if a.cmd == "names":
        for p in a.paths:
            files = [p] if os.path.isfile(p) or not os.path.isdir(p) else [x for x, _ in scan_images(p)]
            for f in files:
                print(f"{os.path.basename(f)}  ->  {parse_name(f, a.order)}")
        return
    if a.cmd == "theme":
        if len(a.paths) != 2:
            sys.exit("usage: versora.py theme <fusion|midnight|graphite|verdant|clay|liquid|all> <USB drive>")
        set_theme(a.paths[1], a.paths[0].lower(), a.variant, a.default, a.dry_run)
        return
    if len(a.paths) != 1:
        sys.exit("sync needs one argument: the USB drive root, e.g. E:\\")
    sync(a.paths[0], a)


if __name__ == "__main__":
    main()
