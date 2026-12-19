#!/usr/bin/env python3
"""Write the Ventoy config files that point at the generated themes.

  python build/gen_config.py

Every theme is ONE folder per UI scale (variant). The layout is anchored to the screen edges, so a folder
works on any resolution; the variant only decides how big the controls are:

    compact   0.78  screens from 1024 px wide   (default for legacy BIOS, "theme_legacy")
    standard  1.0   screens from 1366 px wide   (default for UEFI, "theme")
    large     1.3   Full HD and up
    xlarge    2.0   4K / HiDPI

Ventoy's F5 > Theme Select lists every path in "file", so each block lists exactly the six theme folders:
the select menu shows theme names only. The screen size is changed on F5 > Resolution Configuration.

* ventoy/ventoy.json          all six themes (UEFI: standard, legacy BIOS: compact). Other keys are kept.
* single-theme/<theme>/       ventoy.json for one theme only
* configs/                    ventoy-compact.json, ventoy-large.json, ventoy-xlarge.json (all six themes,
                              that scale for every boot mode)

default_file is 1-based (1 = Fusion, 2 = Midnight ...). ventoy_left / ventoy_top must be whole percents
("3%", "97%"): a decimal like "96.94%" makes Ventoy's GRUB abort and no theme is shown.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(ROOT, "ventoy", "themes")
ORDER = ["fusion", "midnight", "graphite", "verdant", "clay", "liquid"]
SUFFIX = {"compact": "-compact", "standard": "", "large": "-large", "xlarge": "-xlarge"}
# gfxmode lists are tried left to right by GRUB; the first mode the screen offers is used
GFX = {
    "compact": "1024x768,1280x1024,1280x800,1366x768,1440x900,1600x900,1920x1080",
    "standard": "1920x1080,1600x900,1440x900,1366x768,1280x1024,1280x800",
    "large": "1920x1080,2560x1440,1600x900",
    "xlarge": "3840x2160,2560x1440",
}


def folder(theme, variant, version=None):
    return f"versora-{theme}{SUFFIX[variant]}" + (f"-v{version}" if version else "")


def fonts_of(theme, variant):
    txt = open(os.path.join(THEMES, folder(theme, variant), "theme.txt"), encoding="utf-8").read()
    found = sorted(set(re.findall(r'"(VS\w+) \w+ (\d+)"', txt)))
    return [f"/ventoy/themes/fonts/{n}-{s}.pf2" for n, s in found]


def meta(theme, variant):
    m = json.load(open(os.path.join(THEMES, folder(theme, variant), "meta.json")))
    for k in ("ventoy_left", "ventoy_top"):
        assert re.fullmatch(r"\d+%", m[k]), f"{k} must be a whole percent, got {m[k]}"
    return m


def block(themes, variant, color=None):
    files, fonts = [], []
    for t in themes:
        files.append(f"/ventoy/themes/{folder(t, variant)}/theme.txt")
        for f in fonts_of(t, variant):
            if f not in fonts:
                fonts.append(f)
    m = meta(themes[0], variant)
    b = {"file": files if len(files) > 1 else files[0]}
    if len(files) > 1:
        b["default_file"] = 1                      # 1-based: Fusion first
    b.update({"gfxmode": GFX[variant], "display_mode": "GUI", "ventoy_left": m["ventoy_left"],
              "ventoy_top": m["ventoy_top"], "ventoy_color": color or m["ventoy_color"], "fonts": fonts})
    return b


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=4, ensure_ascii=False)
        f.write("\n")


def pair(themes, uefi="standard", legacy="compact", color=None):
    return {"theme": block(themes, uefi, color), "theme_legacy": block(themes, legacy, color)}


def main():
    vj = os.path.join(ROOT, "ventoy", "ventoy.json")
    cfg = json.load(open(vj, encoding="utf-8")) if os.path.exists(vj) else {}
    for k in ("theme", "theme_legacy"):
        cfg.pop(k, None)
    default = pair(ORDER, color="#8a94ad")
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
        write(os.path.join(ROOT, "single-theme", t, "ventoy.json"), pair([t]))
        print("wrote single-theme/" + t)
    for v in ("compact", "large", "xlarge"):
        write(os.path.join(ROOT, "configs", f"ventoy-{v}.json"), pair(ORDER, v, v, "#8a94ad"))
        print(f"wrote configs/ventoy-{v}.json")


if __name__ == "__main__":
    main()
