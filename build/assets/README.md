# Versora GRUB theme assets

Six themes, every component exported as its own PNG at 3x (design 1280x720 -> 3840x2160).

## Themes (folders)
midnight, graphite, verdant, clay, liquid, fusion

## Naming
`<theme>_<legend-number>_<component>.png`, for example `fusion_13_selected-row.png`.
The number matches the legend on the Anatomy card (01 canvas ... 23 stat text). Extras: 24 dialog-box, 25 dialog-scrim, 26 window-dots (liquid only).

## 9-slice (stretchable parts)
`<theme>/slices/<theme>_<id>_<name>_{nw,n,ne,w,c,e,sw,s,se}.png`.
In theme.txt use the prefix, for example `selected_item_pixmap_style = "fusion_13_selected-row_*.png"`.
Applies to: main-box, path-bar, count-pill, status-chip, list-row, back-row, selected-row, type-tag, button, keycap, dialog-box.

## Glass and blur
GRUB cannot blur live. Blur is baked into `<theme>_01_canvas-glass.png` (verdant, liquid, fusion) at the main-box position. Use that as `desktop-image`, then draw `06_main-box` (translucent overlay with rim light) on top at the same position. Plain `01_canvas.png` has no blurred region.

## Layout
`manifest.json` has the design size, the pixel size, the position (`place`) and the 9-slice inset of every file. Scale positions with your runtime resolution.

## Text is not in the PNGs
Use GRUB labels with .pf2 fonts for: size column (15), stat text (23), breadcrumb, hotkey labels, row names. Fonts: see manifest. Row icons, tags, rings and the logo are images.

## Not exported on purpose (transparent in that theme)
- midnight: header-bar, column-header, stat-card, button (ghost: keycap + label only)
- graphite, verdant, liquid: header-bar, column-header, stat-card
- clay: header-bar, box-header, column-header, box-footer, stat-card
- fusion: header-bar
Layout-only items (18 control bar) have no image; see manifest.

## Extras added for GRUB
list-row and back-row include a faint separator or dashed outline so they exist as images. Glass themes have soft background orbs so the baked blur is visible.

Stat rings are static (used 37%, free 63%, total 100%). Re-render for other values.
