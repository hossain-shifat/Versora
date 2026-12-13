#!/usr/bin/env python3
"""Write the Ventoy config files that point at the generated themes.

  python build/gen_config.py

* ventoy/ventoy.json       : "theme" (UEFI, 1920x1080) and "theme_legacy" (BIOS, 1024x768) for all six
                             themes. Your other keys (control, menu_alias ...) are kept.
* single-theme/<theme>/    : ready configs for installing ONE theme
      ventoy.json             recommended: 1080p on UEFI, 1024x768 on legacy BIOS
      ventoy-1920x1080.json   one fixed resolution for every boot mode
      ventoy-1280x720.json
      ventoy-1024x768.json

Why two resolutions: legacy BIOS video (VBE) often cannot do 1920x1080. When a mode is missing GRUB
falls back to text mode and no theme is shown, so legacy BIOS gets the 1024x768 build by default.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(ROOT, "ventoy", "themes")
ORDER = ["fusion", "midnight", "graphite", "verdant", "clay", "liquid"]
RES = ["1920x1080", "1280x720", "1024x768"]
DEFAULT_RES = "1920x1080"


def folder(theme, res, version=None):
    name = f"versora-{theme}" + ("" if res == DEFAULT_RES else f"-{res}")
    return name + (f"-v{version}" if version else "")


def fonts_of(theme, res):
    txt = open(os.path.join(THEMES, folder(theme, res), "theme.txt"), encoding="utf-8").read()
    found = sorted(set(re.findall(r'"(VS\w+) \w+ (\d+)"', txt)))
    return [f"/ventoy/themes/fonts/{n}-{s}.pf2" for n, s in found]


def meta(theme, res):
    return json.load(open(os.path.join(THEMES, folder(theme, res), "meta.json")))


def block(themes, res, color=None):
    m = meta(themes[0], res)
    fonts = []
    for t in themes:
        for f in fonts_of(t, res):
            if f not in fonts:
                fonts.append(f)
    files = [f"/ventoy/themes/{folder(t, res)}/theme.txt" for t in themes]
    b = {"file": files if len(files) > 1 else files[0]}
    if len(files) > 1:
        b["default_file"] = 0
    b.update({"gfxmode": res, "display_mode": "GUI", "ventoy_left": m["ventoy_left"],
              "ventoy_top": m["ventoy_top"], "ventoy_color": color or m["ventoy_color"], "fonts": fonts})
    return b


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    open(path, "a").write("\n")


def main():
    # main config: merge into the existing ventoy.json, keep every other key
    vj = os.path.join(ROOT, "ventoy", "ventoy.json")
    cfg = json.load(open(vj, encoding="utf-8")) if os.path.exists(vj) else {}
    for k in ("theme", "theme_legacy"):
        cfg.pop(k, None)
    out = {}
    for k, v in cfg.items():
        out[k] = v
        if k == "control":
            out["theme"] = block(ORDER, "1920x1080", "#8a94ad")
            out["theme_legacy"] = block(ORDER, "1024x768", "#8a94ad")
    if "theme" not in out:
        out = {"theme": block(ORDER, "1920x1080", "#8a94ad"), "theme_legacy": block(ORDER, "1024x768", "#8a94ad"), **out}
    write(vj, out)
    print("wrote ventoy/ventoy.json")

    for t in ORDER:
        d = os.path.join(ROOT, "single-theme", t)
        write(os.path.join(d, "ventoy.json"), {"theme": block([t], "1920x1080"), "theme_legacy": block([t], "1024x768")})
        for r in RES:
            write(os.path.join(d, f"ventoy-{r}.json"), {"theme": block([t], r)})
        print("wrote single-theme/" + t)


if __name__ == "__main__":
    main()
