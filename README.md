<div align="center">

<img src="assets/banner/versora-banner.png" alt="Versora: a Ventoy GRUB theme collection with six themes" width="100%">

<br>
<br>

<p align="center"><a href="https://github.com/hossain-shifat/Versora/releases/latest"><img src="https://img.shields.io/github/v/release/hossain-shifat/Versora?style=for-the-badge&color=4F8CFF&labelColor=0B0E14" alt="Latest release"></a> <a href="https://github.com/hossain-shifat/Versora/releases"><img src="https://img.shields.io/github/downloads/hossain-shifat/Versora/total?style=for-the-badge&color=34D399&labelColor=0B0E14" alt="Downloads"></a> <a href="https://github.com/hossain-shifat/Versora/stargazers"><img src="https://img.shields.io/github/stars/hossain-shifat/Versora?style=for-the-badge&color=FBBF24&labelColor=0B0E14" alt="Stars"></a> <a href="LICENSE"><img src="https://img.shields.io/github/license/hossain-shifat/Versora?style=for-the-badge&color=A78BFA&labelColor=0B0E14" alt="License"></a> <a href="#-the-six-themes"><img src="https://img.shields.io/badge/themes-6-38BDF8?style=for-the-badge&labelColor=0B0E14" alt="Themes"></a> <a href="https://www.ventoy.net"><img src="https://img.shields.io/badge/Ventoy-GRUB%20GUI%20theme-4F8CFF?style=for-the-badge&labelColor=0B0E14" alt="Ventoy"></a> <a href="#-bios-and-uefi-support"><img src="https://img.shields.io/badge/boot-Legacy%20BIOS%20%C2%B7%20UEFI-3DDC84?style=for-the-badge&labelColor=0B0E14" alt="Boot"></a> <a href="#screen-layout-and-resolution"><img src="https://img.shields.io/badge/layout-any%20resolution-FBBF24?style=for-the-badge&labelColor=0B0E14" alt="Any resolution"></a> <a href="#-clean-os-names-name-parser"><img src="https://img.shields.io/badge/name%20parser-Python%203-A78BFA?style=for-the-badge&labelColor=0B0E14" alt="Python"></a></p>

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

**Install only this theme:** copy the `versora-midnight-*` folders from `ventoy/themes/` and use [`single-theme/midnight/ventoy.json`](single-theme/midnight/ventoy.json). Steps are in [Install a single theme](#install-a-single-theme).

### Graphite

Dark neomorphism in charcoal. Surfaces and shadows share one hue, light comes from the top-left, and raised parts are the ones you can press. The violet accent is reserved for selection and the primary key.

<p align="center"><img src="assets/mockups/laptop-graphite.png" alt="Graphite theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-graphite/preview.png" alt="Graphite rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-graphite-*` folders from `ventoy/themes/` and use [`single-theme/graphite/ventoy.json`](single-theme/graphite/ventoy.json). Steps are in [Install a single theme](#install-a-single-theme).

### Verdant

Graphite's depth system in deep forest green, with a frosted glass main panel over soft green glows. The blur is baked into the background, so it looks right on every machine.

<p align="center"><img src="assets/mockups/laptop-verdant.png" alt="Verdant theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-verdant/preview.png" alt="Verdant rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-verdant-*` folders from `ventoy/themes/` and use [`single-theme/verdant/ventoy.json`](single-theme/verdant/ventoy.json). Steps are in [Install a single theme](#install-a-single-theme).

### Clay

The only light theme. Everything is inflated: large radii, a tinted drop shadow, a white inner highlight and a lilac inner shade on every raised surface. The selected row is a puffy violet pill.

<p align="center"><img src="assets/mockups/laptop-clay.png" alt="Clay theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-clay/preview.png" alt="Clay rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-clay-*` folders from `ventoy/themes/` and use [`single-theme/clay/ventoy.json`](single-theme/clay/ventoy.json). Steps are in [Install a single theme](#install-a-single-theme).

### Liquid glass

A macOS dark-appearance look: heavy blur, a bright rim light on the top edge, system blue selection, window dots and Inter type. A dark layer sits under the glass so text stays readable.

<p align="center"><img src="assets/mockups/laptop-liquid.png" alt="Liquid glass theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-liquid/preview.png" alt="Liquid glass rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-liquid-*` folders from `ventoy/themes/` and use [`single-theme/liquid/ventoy.json`](single-theme/liquid/ventoy.json). Steps are in [Install a single theme](#install-a-single-theme).

### Fusion

Neomorphic keys and wells combined with sci-fi details: a cut-corner main panel, corner brackets, tick-mark rings, a faint grid and scanlines, and a single sky-blue accent.

<p align="center"><img src="assets/mockups/laptop-fusion.png" alt="Fusion theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-fusion/preview.png" alt="Fusion rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-fusion-*` folders from `ventoy/themes/` and use [`single-theme/fusion/ventoy.json`](single-theme/fusion/ventoy.json). Steps are in [Install a single theme](#install-a-single-theme).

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
- **AutoSync.** Run `python ventoy/versora-tools/versora.py autostart on` once. After that, files you copy into `ISO` and `Tools` sort and name themselves. See [Setup](#-setup-in-5-minutes).
- **Automatic folders.** Drop every ISO loose into `ISO` and every tool loose into `Tools`; `versora.py sync` sorts them into `Linux`, `Windows`, `BSD`, `Other` and `Live OS`, `Applications`, `Other`, and the menu shows **Operating Systems**, **Linux**, **Windows**, **Live OS** and so on. See [Automatic folders](#-automatic-folders-operating-systems-and-tools).
- **Settings that stay.** `versora.py settings` saves theme, resolution, menu mode, language, keyboard and timeout for every next boot. See [Save your settings](#-save-your-settings-for-every-boot).
- **Live drive stats.** `versora.py sync` writes real used, free and total space, the image count and the file system into the theme and redraws the ring gauges.
- **One layout for every resolution.** Components are anchored to the screen edges and centre, so a single theme folder fits 1024x768 up to 4K. The header sits in the top corners, the controls and the drive stats in the bottom corners, and the menu box in the centre.
- **Clean theme picker.** All six themes are installed together. **F5 > Theme Select** is the first F5 entry. It lists the six theme *names* (not file paths) and marks the active one with `[*]`; the screen size is changed on Ventoy's own **F5 > Resolution Configuration** page, which marks the current mode with `[*]`.
- **Switch theme with one command.** `python tools/versora.py theme clay E:\` (or `all`, with `--default clay`).
- **Restart to BIOS from the menu.** The top-right chip **F6 · BIOS** opens a small menu: restart to BIOS / UEFI setup, restart, shut down.

---

## 📦 Installation

### What you need

- A USB drive with [Ventoy](https://www.ventoy.net/en/doc_start.html) already installed
- A Versora release from the [**Releases**](https://github.com/hossain-shifat/Versora/releases/latest) page

### Steps

1. **Download** the latest release from the [Releases](https://github.com/hossain-shifat/Versora/releases/latest) page and unzip it.
2. **Copy the theme folders** you like (`versora-<theme>`, plus `-compact`, `-large` or `-xlarge` for other control sizes) and the `fonts` folder into the `ventoy/themes/` folder on your Ventoy USB. Create `themes` if it does not exist. The simplest choice is to copy the whole `ventoy/` folder: it holds all six themes.
3. **Use the matching config.** `ventoy/ventoy.json` lists all six themes; [`single-theme/`](single-theme) has one config per theme. Use it as `ventoy/ventoy.json` on the USB, or merge its `"theme"` and `"theme_legacy"` blocks into yours. See [Install](#install) and [Choose a theme](#choose-a-theme).

4. **Organize your files.** Put operating systems and tools in separate folders:

```text
USB drive
├── ventoy/
│   ├── ventoy.json
│   └── themes/
│       ├── fonts/
│       ├── versora-fusion/        (+ -compact, -large, -xlarge)
│       ├── versora-midnight/
│       ├── versora-graphite/
│       ├── versora-verdant/
│       ├── versora-clay/
│       └── versora-liquid/
├── ISO/                           (shown as "Operating Systems")
│   ├── Linux/
│   │   ├── ubuntu-24.04-desktop-amd64.iso
│   │   └── debian-12-netinst.iso
│   └── Windows/
│       └── Win11_24H2_English_x64.iso
└── Tools/
    ├── Live OS/
    │   └── hirenpe.iso
    └── Applications/
        ├── gparted-live.iso
        └── memtest86plus.iso
```

You do not have to create the sub-folders yourself: copy the files loose into `ISO` and `Tools`, then run `versora.py sync` once. See [Automatic folders](#-automatic-folders-operating-systems-and-tools).

5. **Boot** the USB. The folders appear in the menu. If you see a flat list instead, press **F3** to switch to tree view.

> **Note**
> Theme folder and file names above are examples. Use the names inside the release you downloaded. `"VTOY_DEFAULT_MENU_MODE": "1"` makes Ventoy start in tree view, which is how the folders are shown in the previews.

> **Important**
> Versora themes use their own GRUB fonts (`.pf2`). Ventoy only loads fonts listed in a `"fonts"` array inside the `theme` block, so a config also needs that array and the font files in `ventoy/themes/fonts/`. The ready-made files in [`single-theme/`](single-theme) include it.

### Screen layout and resolution

Versora does not depend on one screen size. Every component is anchored to a screen edge or to the centre using GRUB's *percent plus pixels* positions, so the same `theme.txt` is correct on any resolution:

<div align="center">

| Zone | Anchored to | Contents |
|:---:|:---:|:---|
| Header | top edge, left and right corners | brand and *Boot Manager* on the left, status chips and the `F6 · BIOS` chip on the right |
| Menu box | centre of the space between header and bottom bar | breadcrumb, image list, hotkey tips |
| Bottom bar | bottom edge, left and right corners | key controls on the left, drive stats on the right |

</div>

The header and the bottom bar spread to the two edges like CSS `justify-content: space-between`, and the menu box stays in the middle with clear space above and below.

The size of the controls is chosen by the **UI scale**. Each theme ships in four scales; pick the one that matches your screen:

<div align="center">

| Scale | Folder | Screen width | Used by default for |
|:---:|:---:|:---:|:---:|
| compact | `versora-<theme>-compact` | 1024 px and up | legacy BIOS (`theme_legacy`) |
| standard | `versora-<theme>` | 1366 px and up | UEFI (`theme`) |
| large | `versora-<theme>-large` | 1750 px and up (Full HD) | `configs/ventoy-large.json` |
| xlarge | `versora-<theme>-xlarge` | 2650 px and up (4K) | `configs/ventoy-xlarge.json` |

</div>

`gfxmode` is a list such as `1920x1080,1600x900,1440x900,...`: GRUB uses the first mode the screen offers. To change the resolution while the menu is open press **F5 > Resolution Configuration**; the theme re-flows by itself.

> **Important**
> `ventoy_left` and `ventoy_top` must be **whole percents** (`"3%"`, `"97%"`). A decimal such as `"96.94%"` makes Ventoy's GRUB abort with `unaligned pointer` and you only see the plain text menu. The shipped configs are already correct.
> `default_file` is **1-based** in Ventoy: `1` is the first theme in the list, `2` the second, and `0` would mean random.

### Install

1. Copy the contents of the repository's `ventoy/` folder into the `ventoy/` folder on the **first (big) partition of your USB**, next to your `ISO` folder. Not inside `ISO`, and not into the small VTOYEFI partition.

```text
USB drive (first partition)
├── ISO/                         <- your images
└── ventoy/
    ├── ventoy.json              <- lists all six themes
    ├── ventoy_grub.cfg          <- the F6 menu (restart to BIOS / UEFI setup)
    └── themes/
        ├── fonts/               <- the .pf2 fonts
        ├── versora-fusion/      <- standard scale (+ -compact, -large, -xlarge)
        ├── versora-midnight/
        ├── versora-graphite/
        ├── versora-verdant/
        ├── versora-clay/
        └── versora-liquid/
```

2. **Already have a `ventoy.json`?** Do not overwrite it. Copy only the `"theme"` and `"theme_legacy"` blocks from the repository's `ventoy/ventoy.json` into yours and keep your other sections (`control`, `menu_alias`, `auto_install` and so on). The folder `ventoy` and the file `ventoy.json` must be all lowercase. Same for `ventoy_grub.cfg`: merge it if you already have one.
3. Boot the USB. Fusion starts first.

### Choose a theme

Press **F5** (Tools) in the Ventoy menu and open **Theme Select**. It lists the six theme names; pick one. The choice applies at once, but only for that boot: Ventoy forgets everything chosen in the F5 menu when the PC restarts (see [Save your settings](#-save-your-settings-for-every-boot)). To make a theme start every time, use `versora.py settings --theme clay`, set `"default_file"` in both blocks, or use the command line:

```bash
python tools/versora.py theme all E:\ --default clay     # all six listed, Clay starts first
python tools/versora.py theme midnight E:\               # only Midnight
python tools/versora.py theme all E:\ --variant large    # Full HD and up
```

The command rewrites the `"theme"` and `"theme_legacy"` blocks of the USB's `ventoy.json` and keeps a backup. `default_file` numbers: `1` Fusion, `2` Midnight, `3` Graphite, `4` Verdant, `5` Clay, `6` Liquid glass.

### Restart to BIOS (F6)

The chip **F6 · BIOS** in the top right is a reminder: press **F6** in the Ventoy menu to open Versora's extension menu with **Restart to BIOS / UEFI setup**, **Restart** and **Shut down**. It is the file `ventoy/ventoy_grub.cfg`. On legacy BIOS the first entry simply restarts, because GRUB cannot open a legacy BIOS setup (press Del / F2 at power-on).

### Install a single theme

Use this to keep only one look, or to keep the USB folder small.

1. Copy that theme's folders from `ventoy/themes/` (`versora-<theme>` and the scales you need) to `ventoy/themes/` on the USB.
2. Copy that theme's fonts from `ventoy/themes/fonts/` to the same place on the USB. They are the files that start with the theme's prefix:

<div align="center">

| Theme | Folders | Font files start with | Ready-made config |
|:---:|:---:|:---:|:---:|
| Fusion | `versora-fusion*` | `VSfus` | [`single-theme/fusion/ventoy.json`](single-theme/fusion/ventoy.json) |
| Midnight | `versora-midnight*` | `VSmid` | [`single-theme/midnight/ventoy.json`](single-theme/midnight/ventoy.json) |
| Graphite | `versora-graphite*` | `VSgra` | [`single-theme/graphite/ventoy.json`](single-theme/graphite/ventoy.json) |
| Verdant | `versora-verdant*` | `VSver` | [`single-theme/verdant/ventoy.json`](single-theme/verdant/ventoy.json) |
| Clay | `versora-clay*` | `VScla` | [`single-theme/clay/ventoy.json`](single-theme/clay/ventoy.json) |
| Liquid glass | `versora-liquid*` | `VSliq` | [`single-theme/liquid/ventoy.json`](single-theme/liquid/ventoy.json) |

</div>

3. Use that config as your `ventoy/ventoy.json`, or merge its two blocks into yours:

```json
{
    "theme": {
        "file": "/ventoy/themes/versora-midnight/theme.txt",
        "gfxmode": "1920x1080,1600x900,1440x900,1366x768,1280x1024,1280x800",
        "display_mode": "GUI",
        "ventoy_left": "3%",
        "ventoy_top": "97%",
        "ventoy_color": "#9aa6ba",
        "fonts": ["/ventoy/themes/fonts/VSmidrow-16.pf2", "..."]
    },
    "theme_legacy": {
        "file": "/ventoy/themes/versora-midnight-compact/theme.txt",
        "gfxmode": "1024x768,1280x1024,1280x800,1366x768,1440x900,1600x900,1920x1080",
        "display_mode": "GUI",
        "ventoy_left": "3%",
        "ventoy_top": "97%",
        "ventoy_color": "#9aa6ba",
        "fonts": ["/ventoy/themes/fonts/VSmidrow-12.pf2", "..."]
    }
}
```

4. Boot the USB. If the menu looks like plain Ventoy, see [Troubleshooting](#-troubleshooting).

---

## 🖥 BIOS and UEFI support

Ventoy lets you set a different theme per firmware with `theme` (default), `theme_legacy`, `theme_uefi`, `theme_ia32`, `theme_aa64` and `theme_mips` ([multi-mode docs](https://www.ventoy.net/en/plugin_dual_option.html)). A block for one mode replaces `theme` for that mode, so repeat the `fonts` list inside it. What has actually been checked:

<div align="center">

| Boot mode | Ventoy key | Status |
|:---:|:---:|:---:|
| Legacy BIOS (x86) | `theme_legacy` | Genuine Ventoy 1.1.19 booted in QEMU (BIOS): theme shown |
| UEFI x64 | `theme` / `theme_uefi` | Genuine Ventoy 1.1.19 booted in QEMU (UEFI) at 1920x1080 and 1440x900: theme shown |
| UEFI IA32 (32-bit) | `theme_ia32` | Not tested |
| UEFI ARM64 | `theme_aa64` | Not tested |
| UEFI MIPS64EL | `theme_mips` | Not tested |

</div>

These are emulator runs of a real Ventoy install (MBR layout), not real hardware, so confirm the result on your own machine.

---

## 🛠 Troubleshooting

- **The menu is plain text, no Versora UI.** First check `ventoy_left` and `ventoy_top`: they must be whole percents (see the note above). Then check that `ventoy/` and `ventoy.json` are lowercase and sit on the **first partition** (not in VTOYEFI), that the JSON is valid, that the `file` paths match the folders on the USB and that every file in `"fonts"` exists.
- **"ventoy_grub.cfg NOT exist" appears.** That is Ventoy's own message for the **F6** key (Ext menu). It only means you have no optional `ventoy/ventoy_grub.cfg`. It is not an error of the theme and can be ignored.
- **The controls overlap or look cramped.** The screen is narrower than the UI scale allows (for example `standard` on 1280x720). Use `--variant compact`, or open **F5 > Resolution Configuration** and pick a bigger resolution.
- **The controls look small on a Full HD or 4K screen.** Use a bigger scale: `python tools/versora.py theme all E:\ --variant large` (`xlarge` for 4K).
- **My F5 changes (theme, resolution) are gone after a restart.** That is how Ventoy works: the F5 menu only changes the current boot and Ventoy's GRUB cannot write to the USB. Save them once on the PC with `python tools/versora.py settings <USB drive>`, see [Save your settings](#-save-your-settings-for-every-boot).
- **Files are not in folders / the folder shows as `[ISO]`.** Run `python tools/versora.py sync <USB drive>`. Folder names and sorting are done there, see [Automatic folders](#-automatic-folders-operating-systems-and-tools).
- **Menu names are the long file names.** Run `python tools/versora.py sync <USB drive>`, see [Clean OS names](#-clean-os-names-name-parser).
- **Used / free numbers show `--` and "run sync".** GRUB cannot read the disk, so `sync` writes the numbers into the themes. Double-click `ventoy/versora-tools/versora.py` and choose **1** (or run `python versora.py sync`). It finds the USB by itself. With AutoSync on you never have to do this by hand.

---

## 🏷 Clean OS names (name parser)

Ventoy shows the file name of every image. `tools/versora.py` reads the names on your USB and writes short menu names into `ventoy.json` (`menu_alias`). It runs on your computer, not in the boot menu, and needs only Python 3.

<div align="center">

| File name | Menu name |
|:---:|:---:|
| `Windows11_Client_x64_26h6.iso` | Windows, 11 26H6, 6.4 GB |
| `Win10_22H2_English_x64v1.iso` | Windows, 10 22H2, 5.8 GB |
| `ubuntu-24.04.1-desktop-amd64.iso` | Ubuntu, 24.04.1, Desktop, 5.7 GB |
| `Fedora-Workstation-Live-x86_64-40-1.14.iso` | Fedora, 40, Workstation, 2.2 GB |
| `debian-12.5.0-amd64-netinst.iso` | Debian, 12.5.0, Netinst, 629 MB |
| `kali-linux-2024.1-live-amd64.iso` | Kali Linux, 2024.1, Live, 4.3 GB |

</div>

```bash
# preview names, nothing is written
python tools/versora.py names "Windows11_Client_x64_26h6.iso"

# rename everything on the USB (use your own drive letter or mount point)
python tools/versora.py sync E:\
python tools/versora.py sync /media/you/Ventoy
```

`sync` does the following:

- Sorts loose files of the `ISO` and `Tools` folders into sub-folders first (see [Automatic folders](#-automatic-folders-operating-systems-and-tools)). Use `--no-organize` to skip this.
- Scans the USB for `.iso`, `.wim`, `.img`, `.vhd(x)`, `.efi` and `.vtoy` files and writes a `menu_alias` entry for each one, and a folder name (`dir` alias) for `ISO`, `Tools` and their sub-folders.
- Keeps every alias you wrote by hand and saves a `ventoy.json.bak` backup before it writes.
- Updates **used, free, total, image count and file system** in every installed Versora theme and redraws the ring gauges (rings need `pip install pillow`). Run it again after adding images, because GRUB cannot read the disk by itself.

<div align="center">

| Option | Effect |
|:---:|:---:|
| `--dry-run` | Show the result and write nothing |
| `--order "name edition version"` | `Ubuntu, Desktop, 24.04.1` instead of `Ubuntu, 24.04.1, Desktop` |
| `--no-size` | Leave the file size off the names |
| `--theme fusion` | Update the stats of one theme only |
| `--no-organize` | Do not sort files into folders first |

</div>

Run the parser tests with `python -m unittest discover -s tools/tests`. Names it does not know are cleaned with generic rules (architecture, language and build tags removed), so unusual files still get a readable name.

> **Note**
> Ventoy menu rows contain only an icon and a name, so the per-row size and type columns of the design are not shown in the boot menu. The breadcrumb text and the first look of the stat rings are static until you run `sync`.

### 🚀 Setup in 5 minutes

1. **Need:** a USB stick with Ventoy installed, and Python 3 on the PC you copy files from (<https://www.python.org/downloads/>, tick *Add python.exe to PATH*). Python only runs on the PC, never on the USB and never while booting.
2. **Install:** unzip `versora-v<version>.zip` into the **root of the Ventoy USB** (the big partition, not VTOYEFI). It adds only `ventoy/themes/` and `ventoy/versora-tools/versora.py`. Updating? Unzip over the old files; the theme folders have fixed names, so nothing is duplicated.
3. **Copy your files** loose into `ISO` (operating systems) and `Tools` (Hiren's, Clonezilla, Tails ...). Do not make sub-folders yourself.
4. **Run once:** double-click `ventoy/versora-tools/versora.py` (or `python versora.py`).
   * **1** sorts and names everything now. On a fresh USB it also writes the theme settings (all themes, Clay first). Old duplicate theme folders from earlier releases are removed.
   * **2** turns on AutoSync, so new files sort and name themselves from now on.
   * **4** saves theme, resolution, UI scale, language and keyboard for every boot.
5. **Boot.** You see **Operating Systems** and **Tools**, with Linux, Windows, Live OS and Applications inside. **F5 > Theme Select** shows theme names with `[*]` on the active one.

Where things go: your tools are loose in `Tools/`; the parser and helper are in `ventoy/versora-tools/` and are never listed in the boot menu. Something wrong? `python versora.py sync --dry-run` shows what would happen; `python versora.py organize --undo` puts the last sorted files back.

### 🤖 AutoSync (no manual run)

Run **`python ventoy/versora-tools/versora.py autostart on`** once (or double-click `versora.py` and choose **2**). A small hidden helper then starts with your PC, finds the Ventoy USB by itself, waits until a copy has finished and runs the sorting and naming described below. Turn it off with `autostart off` (menu **3**). It needs Python 3 and no other file: no batch or PowerShell scripts.

The helper lives in `ventoy/versora-tools/`, never in a root `tools` folder, so it cannot mix with your own `Tools` folder of ISOs. The USB drive letter is optional in every command: `versora.py sync` finds it.

### 🗂 Automatic folders (Operating Systems and Tools)

Ventoy shows the folders that really exist on the USB and has no virtual folders, so the sorting is done on your computer. Put everything loose in two folders:

| You copy to | The tool creates and fills | The menu shows |
|:---|:---|:---|
| `ISO/` | `ISO/Linux`, `ISO/Windows`, `ISO/BSD`, `ISO/Other` | **Operating Systems** > Linux, Windows, BSD, Other |
| `Tools/` | `Tools/Live OS`, `Tools/Applications`, `Tools/Other` | **Tools** > Live OS, Applications, Other |

```bash
python tools/versora.py sync E:\                 # sort + clean names + folder names + stats
python tools/versora.py organize E:\ --dry-run   # only preview what would move
python tools/versora.py organize E:\ --undo      # put the files of the last run back
```

- **Live OS** holds full bootable systems (Hiren's BootCD PE, Sergei Strelec, Medicat, Tails, SystemRescue, Kali, Puppy ...). **Applications** holds single-purpose tools (Clonezilla, GParted, Memtest86+, Rescuezilla, Macrium, DBAN ...). Anything it does not recognise goes to `Other`.
- Only files **directly** inside `ISO` and `Tools` are moved. Files already in a sub-folder, and other folders such as `Backups`, are never touched. Nothing is overwritten.
- Checksum files next to an image (`name.iso.sha256`) move with it, and every path in `ventoy.json` (`auto_install`, `persistence`, `menu_alias` ...) is updated to the new place.
- Folder names such as **Operating Systems** are written as `menu_alias` `dir` entries, so `ISO` stays a plain folder on the USB. Folder aliases show in tree view (`VTOY_DEFAULT_MENU_MODE` = `1`).
- Run `sync` again after adding new files.

### 💾 Save your settings for every boot

Ventoy keeps whatever you choose in **F5** (theme, resolution, language, keyboard) only until the PC restarts, and its GRUB has no command that can write to the USB, so a boot menu cannot save a choice by itself. What Ventoy does read at **every** boot is `ventoy/ventoy.json`, so Versora writes your choices there from your computer:

```bash
python tools/versora.py settings E:\                       # asks one question per setting, Enter keeps the value
python tools/versora.py settings E:\ --theme clay --resolution 1920x1080
python tools/versora.py settings E:\ --menu-mode tree --language en_US --keyboard QWERTY_USA --timeout off
```

Or double-click `versora.py` and choose **4**.

<div align="center">

| Option | Effect |
|:---:|:---:|
| `--theme clay` | Theme that starts (fusion, midnight, graphite, verdant, clay, liquid) |
| `--resolution 1920x1080` | Preferred screen mode, or `max`. Other modes stay as fallback if the screen lacks it |
| `--variant large` | UI scale for UEFI: standard, compact, large, xlarge |
| `--menu-mode tree` | Folders (`tree`) or one flat list (`list`) |
| `--language en_US` | Ventoy menu language (`VTOY_MENU_LANGUAGE`) |
| `--keyboard QWERTY_USA` | Keyboard layout (`VTOY_DEFAULT_KBD_LAYOUT`) |
| `--timeout 10` / `off` | Seconds until the first entry boots by itself, or never |

</div>

The choices are also kept in `ventoy/versora-settings.json`, so `theme` and `sync` never undo them. A backup `ventoy.json.bak` is written each time. You can still use **F5** during a boot to try a theme or resolution; the saved value returns at the next boot.

### Rebuild the themes

The files in `ventoy/themes/` are generated from `build/assets` by `build/build.py`.

```bash
pip install -r build/requirements.txt          # Pillow
python build/build.py                                        # all six themes, standard scale (folders versora-<theme>)
python build/build.py --variant compact                      # also: large, xlarge
python build/gen_config.py                                   # rewrite ventoy/ventoy.json and single-theme/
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
Any resolution works, the layout is anchored to the screen edges. Only the size of the controls depends on the screen: use the `compact`, `standard`, `large` or `xlarge` scale, see [Screen layout and resolution](#screen-layout-and-resolution).

**Why does Ventoy not remember what I picked in F5?**
Ventoy's F5 menu changes the running boot only, and its GRUB cannot write to the USB. Run `python tools/versora.py settings <USB drive>` on your computer to save the choices, see [Save your settings](#-save-your-settings-for-every-boot).

**Can the menu group my ISOs by Linux / Windows without me moving files?**
Ventoy only shows real folders, so `versora.py sync` creates them and moves the files for you, see [Automatic folders](#-automatic-folders-operating-systems-and-tools).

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

## File names

`sync` and AutoSync rename each `.iso` to its parsed name, for example `ubuntu-26.10-desktop-amd64.iso` becomes `Ubuntu 26.10 Desktop.iso`. The boot menu adds the size. Original names are kept in `ventoy/versora-names.json`.

- `sync --keep-names` leaves file names alone.
- `organize --undo` restores the original names and places. Turn AutoSync off first.

## After copying the `ventoy` folder to the USB

Copying gives the themes and the named F5 theme list. File names, menu names with sizes and the USB stat cards come from the PC: double-click `ventoy\Versora-Update.bat` (needs Python 3).

## Menu table and icons

Rows are padded into NAME, VERSION, EDITION and SIZE columns with the theme’s monospace font. Icons come from `ventoy/versora-icons`.
