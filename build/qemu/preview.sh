#!/bin/bash
# Render a theme in real GRUB (BIOS or UEFI) under QEMU and save a screenshot.
# usage: build/qemu/preview.sh <theme> <out.png> [down-keys] [bios|uefi]
# needs: qemu-system-x86, grub-pc-bin, grub-efi-amd64-bin, xorriso, mtools, ovmf, socat, python3-pillow
set -e
T=$1; SHOT=$2; KEYS=${3:-0}; MODE=${4:-bios}
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd)
THEMES=${THEMES_DIR:-$ROOT/ventoy/themes}
W=$(mktemp -d); mkdir -p $W/iso/boot/grub; cp -r "$THEMES" $W/iso/themes
# plain GRUB lacks Ventoy-only @VTOY_*@ placeholders: substitute sample text
sed -i -e "s/@VTOY_HOTKEY_TIP@/F1 Help  F2 Browse  F3 Tree  F4 Local  F5 Tools  F6 Ext/" -e "s/@VTOY_MEM_DISK@/Memdisk/" \
  -e "s/@VTOY_ISO_RAW@/ /" -e "s/@VTOY_GRUB2_MODE@/ /" -e "s/@VTOY_WIMBOOT_MODE@/ /" -e "s/@VTOY_ISO_UEFI_DRV@/ /" $W/iso/themes/versora-*/theme.txt
{
 echo 'insmod all_video; insmod gfxterm; insmod png; insmod jpeg; insmod gfxmenu'
 echo 'set gfxmode=1920x1080; set gfxpayload=keep; terminal_output gfxterm'
 for f in $W/iso/themes/fonts/*.pf2; do echo "loadfont /themes/fonts/$(basename $f)"; done
 echo "set theme=/themes/versora-$T/theme.txt"; echo 'set timeout=-1'
 cat "$HERE/entries.cfg"
} > $W/iso/boot/grub/grub.cfg
grub-mkrescue -o $W/t.iso $W/iso >/dev/null 2>&1
BIOSARG=""; WAIT=9
if [ "$MODE" = uefi ]; then BIOSARG="-bios /usr/share/ovmf/OVMF.fd"; WAIT=25; fi
qemu-system-x86_64 -m 1024 $BIOSARG -cdrom $W/t.iso -boot d -vga std -display none -monitor unix:$W/mon.sock,server,nowait >/dev/null 2>&1 &
sleep $WAIT
for i in $(seq 1 $KEYS); do echo "sendkey down" | socat - UNIX-CONNECT:$W/mon.sock >/dev/null; sleep 0.4; done
sleep 1; echo "screendump $W/s.ppm" | socat - UNIX-CONNECT:$W/mon.sock >/dev/null; sleep 1
echo quit | socat - UNIX-CONNECT:$W/mon.sock >/dev/null || true
python3 -c "from PIL import Image; Image.open('$W/s.ppm').save('$SHOT')"; rm -rf $W
