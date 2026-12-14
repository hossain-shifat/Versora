#!/usr/bin/env python3
"""Write the Ventoy config files that point at the generated themes.

  python build/gen_config.py

Ventoy docs (plugin_theme): with several theme files in "file", default_file 0 and "resolution_fit": 1,
Ventoy keeps only the themes whose PATH contains the current resolution ("1920x1080" ...). Every Versora
folder name ends with its size, so the right build is picked even when the screen cannot show the
resolution asked for in "gfxmode" (legacy BIOS often cannot show 1920x1080).

* ventoy/ventoy.json          default config: Fusion, all sizes. Your other keys (control, menu_alias ...) are kept.
* single-theme/<theme>/       ventoy.json            all sizes, UEFI asks 1920x1080, legacy BIOS asks 1024x768
                              ventoy-max.json        all sizes, gfxmode "max" (biggest mode the screen offers)
                              ventoy-fixed-<size>.json  one size, no automatic choice (for testing)
* single-theme/all-themes/    all six themes, three sizes; Ventoy picks one theme at random on every boot,
                              F5 > Theme Select switches. default_file is 1-based (1 = first file, 0 = random).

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
ALL_THEMES_RES = ["1920x1080", "1280x720", "1024x768"]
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


def block(themes, resolutions, gfxmode, color=None):
    """one "theme" object: every (theme, resolution) build in `file`, resolution_fit picks by path"""
    files, fonts = [], []
    for t in themes:
        for r in resolutions:
            files.append(f"/ventoy/themes/{folder(t, r)}/theme.txt")
            for f in fonts_of(t, r):
                if f not in fonts:
                    fonts.append(f)
    m = meta(themes[0], resolutions[0])
    b = {"file": files if len(files) > 1 else files[0]}
    if len(files) > 1:
        b["default_file"] = 0          # 0 = random among the themes that fit (1-based index otherwise)
        b["resolution_fit"] = 1
    b.update({"gfxmode": gfxmode, "display_mode": "GUI", "ventoy_left": m["ventoy_left"],
              "ventoy_top": m["ventoy_top"], "ventoy_color": color or m["ventoy_color"], "fonts": fonts})
    return b


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=4, ensure_ascii=False)
        f.write("\n")


def pair(themes, resolutions, uefi=UEFI_MODE, legacy=LEGACY_MODE, color=None):
    return {"theme": block(themes, resolutions, uefi, color), "theme_legacy": block(themes, resolutions, legacy, color)}


def main():
    vj = os.path.join(ROOT, "ventoy", "ventoy.json")
    cfg = json.load(open(vj, encoding="utf-8")) if os.path.exists(vj) else {}
    for k in ("theme", "theme_legacy"):
        cfg.pop(k, None)
    default = pair(["fusion"], RES)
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
        write(os.path.join(d, "ventoy.json"), pair([t], RES))
        write(os.path.join(d, "ventoy-max.json"), pair([t], RES, "max", "max"))
        for r in ("1920x1080", "1280x720", "1024x768"):
            write(os.path.join(d, f"ventoy-fixed-{r}.json"), {"theme": block([t], [r], r)})
        print("wrote single-theme/" + t)
    write(os.path.join(ROOT, "single-theme", "all-themes", "ventoy.json"), pair(ORDER, ALL_THEMES_RES, color="#8a94ad"))
    print("wrote single-theme/all-themes")


if __name__ == "__main__":
    main()
