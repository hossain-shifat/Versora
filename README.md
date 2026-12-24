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

**Install only this theme:** copy the `versora-midnight-*` folders from `ventoy/themes/` and use [`single-theme/midnight/ventoy.json`](single-theme/midnight/ventoy.json). Steps are in [Install a single theme](#-installation).

### Graphite

Dark neomorphism in charcoal. Surfaces and shadows share one hue, light comes from the top-left, and raised parts are the ones you can press. The violet accent is reserved for selection and the primary key.

<p align="center"><img src="assets/mockups/laptop-graphite.png" alt="Graphite theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-graphite/preview.png" alt="Graphite rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-graphite-*` folders from `ventoy/themes/` and use [`single-theme/graphite/ventoy.json`](single-theme/graphite/ventoy.json). Steps are in [Install a single theme](#-installation).

### Verdant

Graphite's depth system in deep forest green, with a frosted glass main panel over soft green glows. The blur is baked into the background, so it looks right on every machine.

<p align="center"><img src="assets/mockups/laptop-verdant.png" alt="Verdant theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-verdant/preview.png" alt="Verdant rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-verdant-*` folders from `ventoy/themes/` and use [`single-theme/verdant/ventoy.json`](single-theme/verdant/ventoy.json). Steps are in [Install a single theme](#-installation).

### Clay

The only light theme. Everything is inflated: large radii, a tinted drop shadow, a white inner highlight and a lilac inner shade on every raised surface. The selected row is a puffy violet pill.

<p align="center"><img src="assets/mockups/laptop-clay.png" alt="Clay theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-clay/preview.png" alt="Clay rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-clay-*` folders from `ventoy/themes/` and use [`single-theme/clay/ventoy.json`](single-theme/clay/ventoy.json). Steps are in [Install a single theme](#-installation).

### Liquid glass

A macOS dark-appearance look: heavy blur, a bright rim light on the top edge, system blue selection, window dots and Inter type. A dark layer sits under the glass so text stays readable.

<p align="center"><img src="assets/mockups/laptop-liquid.png" alt="Liquid glass theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-liquid/preview.png" alt="Liquid glass rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-liquid-*` folders from `ventoy/themes/` and use [`single-theme/liquid/ventoy.json`](single-theme/liquid/ventoy.json). Steps are in [Install a single theme](#-installation).

### Fusion

Neomorphic keys and wells combined with sci-fi details: a cut-corner main panel, corner brackets, tick-mark rings, a faint grid and scanlines, and a single sky-blue accent.

<p align="center"><img src="assets/mockups/laptop-fusion.png" alt="Fusion theme on a laptop" width="92%"></p>

<p align="center"><img src="ventoy/themes/versora-fusion/preview.png" alt="Fusion rendered in GRUB at 1920x1080" width="100%"><br><sub>Real GRUB render at 1920 x 1080 (sample entries and drive stats)</sub></p>

**Install only this theme:** copy the `versora-fusion-*` folders from `ventoy/themes/` and use [`single-theme/fusion/ventoy.json`](single-theme/fusion/ventoy.json). Steps are in [Install a single theme](#-installation).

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
- **AutoSync.** Run `python ventoy/versora-tools/versora.py autostart on` once. After that, files you copy into `ISO` and `Tools` sort and name themselves. See [Setup](#-installation).
- **Automatic folders.** Drop every ISO loose into `ISO` and every tool loose into `Tools`; `versora.py sync` sorts them into `Linux`, `Windows`, `BSD`, `Other` and `Live OS`, `Applications`, `Other`, and the menu shows **Operating Systems**, **Linux**, **Windows**, **Live OS** and so on. See [Automatic folders](#-clean-os-names-name-parser).
- **Settings that stay.** `versora.py settings` saves theme, resolution, menu mode, language, keyboard and timeout for every next boot. See [Save your settings](#choose-a-theme).
- **Live drive stats.** `versora.py sync` writes real used, free and total space, the image count and the file system into the theme and redraws the ring gauges.
- **One layout for every resolution.** Components are anchored to the screen edges and centre, so a single theme folder fits 1024x768 up to 4K. The header sits in the top corners, the controls and the drive stats in the bottom corners, and the menu box in the centre.
- **Clean theme picker.** All six themes are installed together. **F5 > Theme Select** is the first F5 entry. It lists the six theme *names* (not file paths) and marks the active one with `[*]`; the screen size is changed on Ventoy's own **F5 > Resolution Configuration** page, which marks the current mode with `[*]`.
- **Switch theme with one command.** `python tools/versora.py theme clay E:\` (or `all`, with `--default clay`).
- **Restart to BIOS from the menu.** The top-right chip **F6 · BIOS** opens a small menu: restart to BIOS / UEFI setup, restart, shut down.

---

## 📦 Installation

You need a USB drive with [Ventoy](https://www.ventoy.net/en/doc_start.html) installed, and Python 3 on your PC (tick *Add python.exe to PATH*).

1. Download the latest zip from [**Releases**](https://github.com/hossain-shifat/Versora/releases/latest).
2. Unzip it into the root of the first (big) USB partition.
3. Copy operating systems into `ISO/` and tools into `Tools/`.
4. Double-click `Versora-Update.bat` (Linux and macOS: `python3 ventoy/versora-tools/versora.py sync`).
5. Boot the USB.

Run step 4 again after adding files or replacing the `ventoy` folder. AutoSync, turned on by the updater, does it for new files.

```text
USB drive
├── Versora-Update.bat
├── ISO/          Operating Systems > Linux, Windows, BSD, Other
├── Tools/        Live OS, Applications, Other
└── ventoy/
    ├── ventoy.json
    ├── themes/
    ├── versora-icons/
    └── versora-tools/
```

### Choose a theme

- **For this boot only:** press **F5 > Theme Select**.
- **For every boot:** answer the theme question in `Versora-Update.bat`, or run `python ventoy/versora-tools/versora.py settings E:\ --theme clay`.

Ventoy cannot save a choice made in the boot menu. It reads `ventoy.json` at every start, so the lasting choice is written there from your PC. Without one, the first theme in the list (Fusion) starts.

### Screen layout and resolution

Every component is anchored to a screen edge or the centre, so one layout fits any resolution. Control size comes from the UI scale:

| Scale | Folder | Screen width |
|:---:|:---:|:---:|
| compact | `versora-<theme>-compact` | 1024 px and up (legacy BIOS default) |
| standard | `versora-<theme>` | 1366 px and up (UEFI default) |
| large | `versora-<theme>-large` | 1750 px and up |
| xlarge | `versora-<theme>-xlarge` | 2650 px and up |

Change scale with `settings E:\ --variant large`, and resolution with `--resolution 1920x1080`.

### Restart to BIOS (F6)

Press **F6** for restart to BIOS / UEFI setup, restart and shut down.

---

## 🏷 Clean OS names (name parser)

The boot menu shows a table. Headings appear under **Return** in every folder that lists images.

```text
NAME        VERSION  EDITION      SIZE
Fedora      45       Workstation  2.2 GB
Ubuntu      26.10    Desktop      5.7 GB
Windows 11  26H2     -            7.0 GB
```

- `.iso` files are renamed to the same clean name. Original names are kept in `ventoy/versora-names.json`.
- Each folder gets a small `!header.iso` that draws the heading row. It is not a bootable image.
- Icons come from `ventoy/versora-icons/`. Replace a PNG, keeping its name, to use your own.

| Command | Effect |
|:---|:---|
| `sync` | Sort, rename, write menu names and drive stats |
| `sync --dry-run` | Preview only |
| `sync --keep-names` | Leave file names unchanged |
| `organize --undo` | Restore original names and places (turn AutoSync off first) |
| `autostart on` / `off` | AutoSync |

### Rebuild the themes

```bash
pip install -r build/requirements.txt
python build/build.py
python build/gen_config.py
```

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

| Problem | Fix |
|:---|:---|
| Plain text menu | `ventoy_left` and `ventoy_top` must be whole percents, names lowercase, every `file` and font path present |
| Long file names, flat list or `--` in the stat cards | Run `Versora-Update.bat`. **F3** switches tree view |
| Ring charts missing | `pip install pillow`, then run the updater again |
| Controls too small or overlapping | Change the UI scale |
| Selecting the heading row shows an error | Expected, it is only a heading. Press Enter to go back |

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

**Does it work in Ventoy text mode?** No, Versora needs the graphical menu.

**Why is the blur not live?** GRUB cannot blur behind a panel, so it is baked into the background.

**Can I change a component?** Yes. Replace the PNG and keep its file name.

---

## 🛣 Roadmap

- [ ] More themes
- [ ] Optional light variants of the dark themes
- [x] Per-distro row icons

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

---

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
