#!/usr/bin/env python3
"""Write the Ventoy config files that point at the generated themes.

  python build/gen_config.py

Ventoy's F5 > Theme Select lists every path in "file". So the default configs list ONE build per theme
(six entries, one per theme) and give each boot mode its own block:
    "theme"        UEFI (and anything else):  the 1920x1080 builds, gfxmode 1920x1080
    "theme_legacy" legacy BIOS:               the 1024x768 builds,  gfxmode 1024x768
default_file is 1-based (1 = Fusion, 2 = Midnight ...; 0 would be random).

* ventoy/ventoy.json            all six themes, the default config
* single-theme/<theme>/         ventoy.json              this theme only (same two blocks)
                                ventoy-auto-size.json    this theme, 7 sizes + "resolution_fit": 1 for odd screens
                                ventoy-fixed-<size>.json one size for every boot mode (testing)

IMPORTANT: ventoy_left / ventoy_top must be whole percents ("3%", "97%"). A decimal like "96.94%" makes
Ventoy's GRUB abort ("unaligned pointer") and no theme is shown.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(ROOT, "ventoy", "themes")
ORDER = ["fusion", "midnight", "graphite", "verdant", "clay", "liquid"]
RES = ["1920x1080", "1600x900", "1366x768", "1280x720", "1024x768", "800x600", "2560x1440"]
UEFI_MODE, LEGACY_MODE = "1920x1080", "1024x768"


def folder(theme, res, version=None):
    return f"versora-{theme}-{res}" + (f"-v{version}" if version else "")


def fonts_of(theme, res):
    txt = open(os.path.join(THEMES, folder(theme, res), "theme.txt"), encoding="utf-8").read()
    found = sorted(set(re.findall(r'"(VS\w+) \w+ (\d+)"', txt)))
    return [f"/ventoy/themes/fonts/{n}-{s}.pf2" for n, s in found]


def meta(theme, res):
    m = json.load(open(os.path.join(THEMES, folder(theme, res), "meta.json")))
    for k in ("ventoy_left", "ventoy_top"):
        assert re.fullmatch(r"\d+%", m[k]), f"{k} must be a whole percent, got {m[k]}"
    return m


def block(themes, resolutions, gfxmode, fit=False, color=None):
    """one "theme" object listing every (theme, resolution) build"""
    files, fonts = [], []
    for t in themes:
        for r in resolutions:
            files.append(f"/ventoy/themes/{folder(t, r)}/theme.txt")
            for f in fonts_of(t, r):
                if f not in fonts:
                    fonts.append(f)
    m = meta(themes[0], resolutions[0])
    b = {"file": files if len(files) > 1 else files[0]}
    if fit:
        b["default_file"] = 0          # 0 = random among the builds that fit the screen
        b["resolution_fit"] = 1
    elif len(files) > 1:
        b["default_file"] = 1          # 1-based: the first theme in the list
    b.update({"gfxmode": gfxmode, "display_mode": "GUI", "ventoy_left": m["ventoy_left"],
              "ventoy_top": m["ventoy_top"], "ventoy_color": color or m["ventoy_color"], "fonts": fonts})
    return b


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=4, ensure_ascii=False)
        f.write("\n")


def default_pair(themes, color=None):
    return {"theme": block(themes, [UEFI_MODE], UEFI_MODE, color=color),
            "theme_legacy": block(themes, [LEGACY_MODE], LEGACY_MODE, color=color)}


def main():
    vj = os.path.join(ROOT, "ventoy", "ventoy.json")
    cfg = json.load(open(vj, encoding="utf-8")) if os.path.exists(vj) else {}
    for k in ("theme", "theme_legacy"):
        cfg.pop(k, None)
    default = default_pair(ORDER, "#8a94ad")
    out = {}
    for k, v in cfg.items():
        out[k] = v
        if k == "control":
            out.update(default)
    if "theme" not in out:
        out = {**default, **out}
    write(vj, out)
    print("wrote ventoy/ventoy.json")

    for t in ORDER:
        d = os.path.join(ROOT, "single-theme", t)
        write(os.path.join(d, "ventoy.json"), default_pair([t]))
        write(os.path.join(d, "ventoy-auto-size.json"),
              {"theme": block([t], RES, UEFI_MODE, fit=True), "theme_legacy": block([t], RES, LEGACY_MODE, fit=True)})
        for r in ("1920x1080", "1280x720", "1024x768"):
            write(os.path.join(d, f"ventoy-fixed-{r}.json"), {"theme": block([t], [r], r)})
        print("wrote single-theme/" + t)


if __name__ == "__main__":
    main()
