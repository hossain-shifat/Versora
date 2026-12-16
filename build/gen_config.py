#!/usr/bin/env python3
"""Write the Ventoy config files that point at the generated themes.

  python build/gen_config.py

Auto size (the whole point): every theme exists in many screen sizes and every folder name ends with its
size ("versora-fusion-1440x900"). With "resolution_fit": 1 and "default_file": 0 Ventoy keeps only the builds
whose PATH contains the resolution it is really using and shows one of them (docs: plugin_theme). So the
layout always matches the screen, even when the monitor cannot do the mode asked for in "gfxmode".

* ventoy/ventoy.json          Fusion, all sizes. Your other keys (control, menu_alias ...) are kept.
* single-theme/<theme>/       the same for one theme. To mix themes or limit the sizes use:
                                python tools/versora.py theme <name|all> <USB drive> [--sizes 1440x900,1920x1080]

IMPORTANT: ventoy_left / ventoy_top must be whole percents ("3%", "97%"). A decimal like "96.94%" makes
Ventoy's GRUB abort ("unaligned pointer") and no theme is shown.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(ROOT, "ventoy", "themes")
ORDER = ["fusion", "midnight", "graphite", "verdant", "clay", "liquid"]
RES = ["1920x1080", "3840x2160", "2560x1600", "2560x1440", "2048x1152", "1920x1200", "1680x1050", "1600x1200", "1600x900",
       "1440x900", "1400x1050", "1366x768", "1360x768", "1280x1024", "1280x960", "1280x800", "1280x768", "1280x720",
       "1152x864", "1024x768", "800x600"]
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
    """one "theme" object: every (theme, size) build in `file`; resolution_fit keeps the ones that match the screen"""
    files, fonts = [], []
    for t in themes:
        for r in resolutions:
            files.append(f"/ventoy/themes/{folder(t, r)}/theme.txt")
            for f in fonts_of(t, r):
                if f not in fonts:
                    fonts.append(f)
    m = meta(themes[0], resolutions[0])
    return {"file": files, "default_file": 0, "resolution_fit": 1, "gfxmode": gfxmode, "display_mode": "GUI",
            "ventoy_left": m["ventoy_left"], "ventoy_top": m["ventoy_top"],
            "ventoy_color": color or m["ventoy_color"], "fonts": fonts}


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=4, ensure_ascii=False)
        f.write("\n")


def fit_pair(themes, color=None):
    return {"theme": block(themes, RES, UEFI_MODE, color), "theme_legacy": block(themes, RES, LEGACY_MODE, color)}


def main():
    vj = os.path.join(ROOT, "ventoy", "ventoy.json")
    cfg = json.load(open(vj, encoding="utf-8")) if os.path.exists(vj) else {}
    for k in ("theme", "theme_legacy"):
        cfg.pop(k, None)
    default = fit_pair(["fusion"])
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
        write(os.path.join(ROOT, "single-theme", t, "ventoy.json"), fit_pair([t]))
        print("wrote single-theme/" + t)


if __name__ == "__main__":
    main()
