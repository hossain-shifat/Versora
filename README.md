<div align="center">

<img src="assets/banner/versora-banner.png" alt="Versora: a Ventoy GRUB theme collection with six themes" width="100%">

<br>

<p align="center"><a href="https://github.com/hossain-shifat/Versora/releases/latest"><img src="https://img.shields.io/github/v/release/hossain-shifat/Versora?style=for-the-badge&color=4F8CFF&labelColor=0B0E14" alt="Latest release"></a> <a href="https://github.com/hossain-shifat/Versora/releases"><img src="https://img.shields.io/github/downloads/hossain-shifat/Versora/total?style=for-the-badge&color=34D399&labelColor=0B0E14" alt="Downloads"></a> <a href="https://github.com/hossain-shifat/Versora/stargazers"><img src="https://img.shields.io/github/stars/hossain-shifat/Versora?style=for-the-badge&color=FBBF24&labelColor=0B0E14" alt="Stars"></a> <a href="LICENSE"><img src="https://img.shields.io/github/license/hossain-shifat/Versora?style=for-the-badge&color=A78BFA&labelColor=0B0E14" alt="License"></a> <a href="#-the-six-themes"><img src="https://img.shields.io/badge/themes-6-38BDF8?style=for-the-badge&labelColor=0B0E14" alt="Themes"></a> <a href="https://www.ventoy.net"><img src="https://img.shields.io/badge/Ventoy-GRUB%20GUI%20theme-4F8CFF?style=for-the-badge&labelColor=0B0E14" alt="Ventoy"></a> <a href="#-bios-and-uefi-support"><img src="https://img.shields.io/badge/boot-Legacy%20BIOS%20%C2%B7%20UEFI-3DDC84?style=for-the-badge&labelColor=0B0E14" alt="Boot"></a> <a href="#choosing-a-resolution"><img src="https://img.shields.io/badge/menu-1920%C3%971080-FBBF24?style=for-the-badge&labelColor=0B0E14" alt="Resolution"></a> <a href="#-clean-os-names-name-parser"><img src="https://img.shields.io/badge/name%20parser-Python%203-A78BFA?style=for-the-badge&labelColor=0B0E14" alt="Python"></a></p>

**Six complete themes for the Ventoy boot menu. One layout, six personalities.**

[Download](https://github.com/hossain-shifat/Versora/releases/latest) · [Themes](#-the-six-themes) · [Install](#-installation) · [Asset system](#-asset-system) · [Branding](#-brand) · [FAQ](#-faq)

</div>

---

## ✨ Overview

**Versora** is a collection of GRUB2 themes for [Ventoy](https://www.ventoy.net). The name comes from *versatile*: every theme shares the same layout, the same hotkeys and the same drive stats, and only the look changes. Pick the one that matches your desk, your laptop or your mood.

Your USB stays organized the way you already use it. Operating systems live in one folder, tools in another, and the menu shows them as folders you open with **Enter**.

<p align="center">
  <img src="assets/mockups/devices.png" alt="Versora on a monitor and a laptop with a Versora USB drive" width="100%">
</p>

> **Note**
> The previews in this README are renders built from the theme's own PNG assets. GRUB draws text with `.pf2` fonts and cannot blur live, so on real hardware the text rendering and anti-aliasing can differ slightly from these images.

---

## 🎨 The six themes

<p align="center">
  <img src="assets/mockups/all-themes-grid.png" alt="All six Versora themes side by side" width="100%">
</p>

<div align="center">

| Theme | Style | Accent | Typeface |
|:---:|:---:|:---:|:---:|
| **Midnight** | Flat dark, hairline borders | ![4F8CFF](https://img.shields.io/badge/-4F8CFF-4F8CFF?style=flat-square) | Space Grotesk |
| **Graphite** | Dark neomorphic, soft extruded shadows | ![A78BFA](https://img.shields.io/badge/-A78BFA-A78BFA?style=flat-square) | Space Grotesk |
| **Verdant** | Neomorphic plus frosted glass | ![3DDC84](https://img.shields.io/badge/-3DDC84-3DDC84?style=flat-square) | Space Grotesk |
| **Clay** | Soft, puffy claymorphism (light) | ![6C4CF1](https://img.shields.io/badge/-6C4CF1-6C4CF1?style=flat-square) | Nunito |
| **Liquid glass** | macOS-inspired glass, system blue | ![0A84FF](https://img.shields.io/badge/-0A84FF-0A84FF?style=flat-square) | Inter |
| **Fusion** | Neomorphic sci-fi with glass | ![38BDF8](https://img.shields.io/badge/-38BDF8-38BDF8?style=flat-square) | Chakra Petch |

</div>

All themes use **JetBrains Mono** for sizes, paths and key labels.

### Midnight

A calm, flat dark theme. Hairline borders do the structure work, one cobalt accent marks the selection, and the buttons are ghosts: just a keycap and a label.

<p align="center"><img src="assets/mockups/laptop-midnight.png" alt="Midnight theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-midnight/preview.png" alt="Midnight rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy `ventoy/themes/versora-midnight/` and use [`single-theme/ventoy-midnight.json`](single-theme/ventoy-midnight.json). Steps are in [Install a single theme](#install-a-single-theme).

### Graphite

Dark neomorphism in charcoal. Surfaces and shadows share one hue, light comes from the top-left, and raised parts are the ones you can press. The violet accent is reserved for selection and the primary key.

<p align="center"><img src="assets/mockups/laptop-graphite.png" alt="Graphite theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-graphite/preview.png" alt="Graphite rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy `ventoy/themes/versora-graphite/` and use [`single-theme/ventoy-graphite.json`](single-theme/ventoy-graphite.json). Steps are in [Install a single theme](#install-a-single-theme).

### Verdant

Graphite's depth system in deep forest green, with a frosted glass main panel over soft green glows. The blur is baked into the background, so it looks right on every machine.

<p align="center"><img src="assets/mockups/laptop-verdant.png" alt="Verdant theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-verdant/preview.png" alt="Verdant rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy `ventoy/themes/versora-verdant/` and use [`single-theme/ventoy-verdant.json`](single-theme/ventoy-verdant.json). Steps are in [Install a single theme](#install-a-single-theme).

### Clay

The only light theme. Everything is inflated: large radii, a tinted drop shadow, a white inner highlight and a lilac inner shade on every raised surface. The selected row is a puffy violet pill.

<p align="center"><img src="assets/mockups/laptop-clay.png" alt="Clay theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-clay/preview.png" alt="Clay rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy `ventoy/themes/versora-clay/` and use [`single-theme/ventoy-clay.json`](single-theme/ventoy-clay.json). Steps are in [Install a single theme](#install-a-single-theme).

### Liquid glass

A macOS dark-appearance look: heavy blur, a bright rim light on the top edge, system blue selection, window dots and Inter type. A dark layer sits under the glass so text stays readable.

<p align="center"><img src="assets/mockups/laptop-liquid.png" alt="Liquid glass theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-liquid/preview.png" alt="Liquid glass rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy `ventoy/themes/versora-liquid/` and use [`single-theme/ventoy-liquid.json`](single-theme/ventoy-liquid.json). Steps are in [Install a single theme](#install-a-single-theme).

### Fusion

Neomorphic keys and wells combined with sci-fi details: a cut-corner main panel, corner brackets, tick-mark rings, a faint grid and scanlines, and a single sky-blue accent.

<p align="center"><img src="assets/mockups/laptop-fusion.png" alt="Fusion theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-fusion/preview.png" alt="Fusion rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy `ventoy/themes/versora-fusion/` and use [`single-theme/ventoy-fusion.json`](single-theme/ventoy-fusion.json). Steps are in [Install a single theme](#install-a-single-theme).

---

## 🧭 How the menu works

1. **Pick a folder.** The first screen lists your folders, such as *Operating Systems*, *Tools*, *Recovery* and *Backups*, with item counts and sizes.
2. **Choose an image.** Inside a folder you see every ISO with its size and type tag. A *Back to all folders* row is always on top.
3. **Pick a boot mode.** A dialog offers Normal, Memdisk, GRUB2, WIMBOOT and checksum.

The same flow works in all six themes.

---

## 🚀 Features

- **Six themes, one layout.** Switch themes without relearning the menu.
- **Folders for your OS and your tools.** Keep *Operating Systems* and *Tools* separate and open them from the main list.
- **Path bar and counts.** A breadcrumb (`Drive › Operating Systems`) and an item count pill show where you are.
- **Clear list rows.** Name, size and a type tag (ISO, EFI) on every row, with a strong selected state that never relies on color alone.
- **Boot-mode dialog.** A dedicated dialog for Normal, Memdisk, GRUB2, WIMBOOT and checksum.
- **Hotkey bar.** Enter, arrow keys, Esc and the function-key hints sit bottom-left, always visible.
- **Drive stats.** Used, free and total space shown as ring gauges bottom-right, never as long bars.
- **Theme icon.** A small palette icon in the header marks the theme area.
- **High-resolution assets.** Every part is a separate PNG at 3x (3840 x 2160 backgrounds).
- **Baked blur.** Glass themes include a pre-blurred background, because GRUB cannot blur live.
- **9-slice ready.** Panels, rows, buttons and tags come pre-cut into nine pieces for any size.
- **Consistent branding.** A custom Versora mark with a matching logo and icon for every theme.
- **Name parser.** `tools/versora.py` turns long ISO file names into clean menu names, for example `Windows11_Client_x64_26h6.iso` becomes `Windows 11 26H6`.
- **Live drive stats.** `versora.py sync` writes real used, free and total space, the image count and the file system into the theme and redraws the ring gauges.
- **Switch themes in the menu.** All six themes can be installed at once and changed from the Ventoy menu.

---

## 📦 Installation

### What you need

- A USB drive with [Ventoy](https://www.ventoy.net/en/doc_start.html) already installed
- A Versora release from the [**Releases**](https://github.com/hossain-shifat/Versora/releases/latest) page

### Steps

1. **Download** the latest release from the [Releases](https://github.com/hossain-shifat/Versora/releases/latest) page and unzip it.
2. **Copy the theme folder** you like into the `ventoy/themes/` folder on your Ventoy USB. Create `themes` if it does not exist.
3. **Edit `ventoy/ventoy.json`** on the USB and point it at the theme:

```json
{
    "control": [
        { "VTOY_DEFAULT_MENU_MODE": "1" }
    ],
    "theme": {
        "file": "/ventoy/themes/versora-midnight/theme.txt",
        "gfxmode": "1920x1080",
        "display_mode": "GUI"
    }
}
```

4. **Organize your files.** Put operating systems and tools in separate folders:

```text
USB drive
├── ventoy/
│   ├── ventoy.json
│   └── themes/
│       ├── versora-midnight/
│       ├── versora-graphite/
│       ├── versora-verdant/
│       ├── versora-clay/
│       ├── versora-liquid/
│       └── versora-fusion/
├── Operating Systems/
│   ├── ubuntu-24.04-desktop-amd64.iso
│   └── debian-12-netinst.iso
└── Tools/
    ├── gparted-live.iso
    └── memtest86plus.iso
```

5. **Boot** the USB. The folders appear in the menu. If you see a flat list instead, press **F3** to switch to tree view.

> **Note**
> Theme folder and file names above are examples. Use the names inside the release you downloaded. `"VTOY_DEFAULT_MENU_MODE": "1"` makes Ventoy start in tree view, which is how the folders are shown in the previews.

> **Important**
> Versora themes use their own GRUB fonts (`.pf2`). Ventoy only loads fonts listed in a `"fonts"` array inside the `theme` block, so the short example above also needs that array and the font files in `ventoy/themes/fonts/`. The ready-made files in [`single-theme/`](single-theme) and the sections below include it.

### Choosing a resolution

`gfxmode` sets the menu resolution. The assets are drawn at 3x, so any value scales cleanly:

<div align="center">

| Screen | Suggested `gfxmode` |
|:---:|:---:|
| Small laptops | `1366x768` |
| Most laptops and monitors | `1920x1080` |
| QHD | `2560x1440` |
| 4K | `3840x2160` |
| Let GRUB decide | `max` |

</div>

If a theme does not appear, check that the JSON is valid, that the `file` path matches the folder on the USB, and that the resolution is one your screen supports. See Ventoy's official [theme plugin documentation](https://www.ventoy.net/en/plugin_theme.html) for every option, including multiple themes and per-firmware settings.

> **Important**
> The theme folders in `ventoy/themes/` are generated for a **1920 x 1080** menu, with every position fixed for that size. Set `gfxmode` to `1920x1080` (or `max` on a Full HD screen). For another resolution, rebuild the themes, for example `python build/build.py --res 1366x768`, and set the same `gfxmode`. If the screen cannot show the mode, Ventoy falls back to 800 x 600 and the layout will not fit.

### Install all six themes

This is the easiest way and lets you switch themes from the boot menu.

1. Download the release (or clone the repository) and unzip it.
2. Copy the contents of the repository's `ventoy/` folder into the `ventoy/` folder on your USB. The result must look like this:

```text
USB drive
└── ventoy/
    ├── ventoy.json
    └── themes/
        ├── fonts/                  <- all .pf2 fonts, shared by the themes
        ├── versora-fusion/
        ├── versora-midnight/
        ├── versora-graphite/
        ├── versora-verdant/
        ├── versora-clay/
        └── versora-liquid/
```

3. **Already have a `ventoy.json`?** Do not overwrite it. Copy only the `"theme"` block from the repository's `ventoy/ventoy.json` into yours, and keep your other sections (`control`, `menu_alias`, `auto_install` and so on).
4. Boot the USB. The first theme in the list (Fusion) is used. Change `"default_file"` to pick another one: `0` Fusion, `1` Midnight, `2` Graphite, `3` Verdant, `4` Clay, `5` Liquid glass.

### Install a single theme

Use this when you want only one look and a smaller USB folder.

1. Copy the theme folder, for example `ventoy/themes/versora-midnight/`, to `ventoy/themes/` on the USB.
2. Copy that theme's fonts from `ventoy/themes/fonts/` to `ventoy/themes/fonts/` on the USB. Each theme has 8 font files that start with its own prefix:

<div align="center">

| Theme | Folder | Font files start with | Ready-made config |
|:---:|:---:|:---:|:---:|
| Fusion | `versora-fusion` | `VSfus` | [`single-theme/ventoy-fusion.json`](single-theme/ventoy-fusion.json) |
| Midnight | `versora-midnight` | `VSmid` | [`single-theme/ventoy-midnight.json`](single-theme/ventoy-midnight.json) |
| Graphite | `versora-graphite` | `VSgra` | [`single-theme/ventoy-graphite.json`](single-theme/ventoy-graphite.json) |
| Verdant | `versora-verdant` | `VSver` | [`single-theme/ventoy-verdant.json`](single-theme/ventoy-verdant.json) |
| Clay | `versora-clay` | `VScla` | [`single-theme/ventoy-clay.json`](single-theme/ventoy-clay.json) |
| Liquid glass | `versora-liquid` | `VSliq` | [`single-theme/ventoy-liquid.json`](single-theme/ventoy-liquid.json) |

</div>

3. Use the matching example as your `ventoy/ventoy.json`, or merge its `"theme"` block into yours. Midnight looks like this:

```json
{
    "theme": {
        "file": "/ventoy/themes/versora-midnight/theme.txt",
        "gfxmode": "1920x1080",
        "display_mode": "GUI",
        "ventoy_left": "84%",
        "ventoy_top": "3.6%",
        "ventoy_color": "#94a3b8",
        "fonts": [
            "/ventoy/themes/fonts/VSmidcrumb-22.pf2",
            "/ventoy/themes/fonts/VSmidmono-16.pf2",
            "/ventoy/themes/fonts/VSmidmonob-16.pf2",
            "/ventoy/themes/fonts/VSmidmonol-18.pf2",
            "/ventoy/themes/fonts/VSmidring-14.pf2",
            "/ventoy/themes/fonts/VSmidrow-24.pf2",
            "/ventoy/themes/fonts/VSmidrowsel-24.pf2",
            "/ventoy/themes/fonts/VSmidvalue-26.pf2"
        ]
    }
}
```

4. Boot the USB. If the menu looks like plain Ventoy, check that the `file` path matches the folder name and that every font in the list exists on the USB.

### Switch themes from the menu

With more than one path in `"file"`, press **F5** in the Ventoy menu and choose **Theme Select** to change theme without editing any file. `"default_file"` decides which one starts first.

---

## 🖥 BIOS and UEFI support

The themes are ordinary GRUB themes (PNG images, `.pf2` fonts and a `theme.txt`), so they do not depend on the firmware type. Ventoy's `theme` block applies to every mode. Here is what has actually been checked:

<div align="center">

| Boot mode | Ventoy key | Status |
|:---:|:---:|:---:|
| Legacy BIOS (x86) | `theme_legacy` | Rendered in real GRUB under QEMU (BIOS) |
| UEFI x64 | `theme_uefi` | Rendered in real GRUB under QEMU (OVMF UEFI) |
| UEFI IA32 (32-bit) | `theme_ia32` | Not tested |
| UEFI ARM64 | `theme_aa64` | Not tested |
| UEFI MIPS64EL | `theme_mips` | Not tested |

</div>

Notes:

- The tests used plain GRUB with the theme files. They were **not** run through a complete Ventoy install, so confirm the result on your own machine.
- Every mode needs a screen that can show 1920 x 1080. Old BIOS machines may not offer it. To use a different setup for one mode only, add that mode's key next to `theme`. For example, to keep the Versora look on UEFI and use Ventoy's text menu on Legacy BIOS:

```json
{
    "theme_uefi": {
        "file": "/ventoy/themes/versora-fusion/theme.txt",
        "gfxmode": "1920x1080",
        "display_mode": "GUI"
    },
    "theme_legacy": {
        "display_mode": "CLI"
    }
}
```

See Ventoy's [dual option documentation](https://www.ventoy.net/en/plugin_dual_option.html) for the full rules. A `theme_xxx` block replaces `theme` for that mode, so repeat the `fonts` list inside it when you use one.

---

## 🏷 Clean OS names (name parser)

Ventoy shows the file name of every image. `tools/versora.py` reads the names on your USB and writes short menu names into `ventoy.json` (`menu_alias`). It runs on your computer, not in the boot menu, and needs only Python 3.

<div align="center">

| File name | Menu name |
|:---:|:---:|
| `Windows11_Client_x64_26h6.iso` | Windows 11 26H6 |
| `Win10_22H2_English_x64v1.iso` | Windows 10 22H2 |
| `ubuntu-24.04.1-desktop-amd64.iso` | Ubuntu Desktop 24.04.1 |
| `Fedora-Workstation-Live-x86_64-40-1.14.iso` | Fedora Workstation 40 |
| `debian-12.5.0-amd64-netinst.iso` | Debian Netinst 12.5.0 |
| `kali-linux-2024.1-live-amd64.iso` | Kali Linux Live 2024.1 |

</div>

```bash
# preview names, nothing is written
python tools/versora.py names "Windows11_Client_x64_26h6.iso"

# rename everything on the USB (use your own drive letter or mount point)
python tools/versora.py sync E:\
python tools/versora.py sync /media/you/Ventoy
```

`sync` does the following:

- Scans the USB for `.iso`, `.wim`, `.img`, `.vhd(x)`, `.efi` and `.vtoy` files and writes a `menu_alias` entry for each one.
- Keeps every alias you wrote by hand and saves a `ventoy.json.bak` backup before it writes.
- Updates **used, free, total, image count and file system** in every installed Versora theme and redraws the ring gauges (rings need `pip install pillow`). Run it again after adding images, because GRUB cannot read the disk by itself.

<div align="center">

| Option | Effect |
|:---:|:---:|
| `--dry-run` | Show the result and write nothing |
| `--order "name version edition"` | `Ubuntu 24.04.1 Desktop` instead of `Ubuntu Desktop 24.04.1` |
| `--size` | Add the file size to each name |
| `--theme fusion` | Update the stats of one theme only |

</div>

Run the parser tests with `python -m unittest discover -s tools/tests`. Names it does not know are cleaned with generic rules (architecture, language and build tags removed), so unusual files still get a readable name.

> **Note**
> Ventoy menu rows contain only an icon and a name, so the per-row size and type columns of the design are not shown in the boot menu. The breadcrumb text and the first look of the stat rings are static until you run `sync`.

### Rebuild the themes

The files in `ventoy/themes/` are generated from `build/assets` by `build/build.py`.

```bash
pip install -r build/requirements.txt          # Pillow
python build/build.py                           # all six themes, 1920x1080
python build/build.py --themes fusion --res 1366x768 --out /tmp/themes
```

`build.py` needs `grub-mkfont` (`grub-common` on Debian and Ubuntu, `grub2-tools-extra` on Fedora). `build/qemu/preview.sh <theme> <out.png>` renders a theme in real GRUB under QEMU, in BIOS or UEFI mode, which is how the preview images were made.

---

## 🧩 Asset system

Versora is built from small, separate images so you can change any one part without touching the rest.

<p align="center">
  <img src="assets/mockups/component-library.png" alt="Each Versora component shown as its own PNG across all six themes" width="100%">
</p>

### Naming

```text
<theme>_<number>_<component>.png
fusion_13_selected-row.png
```

The number matches the component list below. Stretchable parts also come as nine slices named per GRUB's convention:

```text
<theme>_<number>_<component>_{nw,n,ne,w,c,e,sw,s,se}.png
```

<div align="center">

| Piece | Behavior |
|:---:|:---:|
| `nw` `ne` `sw` `se` | Corners, never stretched |
| `n` `s` | Top and bottom edges, stretch left-right |
| `w` `e` | Left and right edges, stretch up-down |
| `c` | Center, stretches both ways |

</div>

### Components

<div align="center">

| # | Component | # | Component |
|:---:|:---:|:---:|:---:|
| 01 | Canvas (and canvas-glass) | 14 | Row icon (folder, ISO, back) |
| 02 | Header bar | 15 | Size column (text) |
| 03 | Brand lockup and mark | 16 | Type tag |
| 04 | Status chips | 17 | Box footer |
| 05 | Theme icon | 18 | Control bar (layout) |
| 06 | Main box | 19 | Button and primary button |
| 07 | Box header | 20 | Keycap and primary keycap |
| 08 | Path bar | 21 | Stat card |
| 09 | Count pill | 22 | Stat ring (used, free, total, track) |
| 10 | Column header | 23 | Stat text |
| 11 | Back row | 24 | Dialog box |
| 12 | List row | 25 | Dialog scrim |
| 13 | Selected row | 26 | Window dots (Liquid glass) |

</div>

Text parts (15, 18, 23) are drawn by GRUB labels. Some parts are intentionally transparent in certain themes, for example Midnight's ghost buttons.

### Resolution and blur

- **Design size** is 1280 x 720. **Exports are 3x**, so backgrounds are 3840 x 2160.
- GRUB cannot blur what is behind a panel. The glass themes (Verdant, Liquid glass, Fusion) include a `canvas-glass` background with the blur baked in at the main-box position. Use it as the desktop image and place the main box on top.
- A `manifest.json` lists every file's pixel size, position and 9-slice inset.

---

## 🖼 Brand

<p align="center">
  <img src="assets/brand/brand-overview.png" alt="Versora logo and icon for each theme" width="100%">
</p>

The mark is a **V built from two facets** that meet at one point: one boot system with a skin on top. Each theme gets its own finish of the same mark: flat, raised, frosted, inflated, glossy or cut-corner. Logo and icon PNGs for every theme are in [`assets/brand`](assets/brand).

---

## ❓ FAQ

**Does it work with the Ventoy text mode?**
No. Versora is a GUI (GRUB graphics) theme. Text mode shows Ventoy's default menu.

**Why is the blur not live?**
GRUB cannot blur what is behind a panel. The blur is baked into the background image instead.

**The menu looks small or large on my screen.**
Change `gfxmode` in `ventoy.json`. The assets are 3x, so any resolution scales cleanly.

**My folders show as a flat list.**
Press **F3** in the menu to switch to tree view, or set `VTOY_DEFAULT_MENU_MODE` to `1` as shown above.

**Can I change a color or a component?**
Yes. Replace the matching PNG and keep its file name. Stretchable parts need all nine slices.

---

## 🛣 Roadmap

- [ ] More themes
- [ ] Optional light variants of the dark themes
- [ ] Per-distro row icons

Ideas and requests are welcome in [Issues](https://github.com/hossain-shifat/Versora/issues).

---

## 🤝 Contributing

1. Fork the repository
2. Create a branch: `git checkout -b feature/my-theme`
3. Commit your changes and open a pull request

Please keep the same layout and component names so new themes stay swappable.

---

## 📄 License

Released under the MIT License. See [LICENSE](LICENSE) for details.

## 🏅 Credits

- [Ventoy](https://www.ventoy.net) by longpanda, the bootable USB solution these themes are made for
- [GNU GRUB](https://www.gnu.org/software/grub/), which draws the menu
- Fonts, all under the SIL Open Font License: [Space Grotesk](https://fonts.google.com/specimen/Space+Grotesk), [Nunito](https://fonts.google.com/specimen/Nunito), [Inter](https://rsms.me/inter/), [Chakra Petch](https://fonts.google.com/specimen/Chakra+Petch) and [JetBrains Mono](https://www.jetbrains.com/lp/mono/)

---

<div align="center">

**Made by [@hossain-shifat](https://github.com/hossain-shifat)**

If Versora makes your boot menu better, consider giving it a ⭐

[**Download the latest release**](https://github.com/hossain-shifat/Versora/releases/latest)

</div>
