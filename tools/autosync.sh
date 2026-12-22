#!/bin/sh
# Versora AutoSync for Linux/macOS: keeps running and sorts/names the USB files by itself.
# Start it in the background:   nohup ./autosync.sh >/dev/null 2>&1 &
exec python3 "$(dirname "$0")/versora.py" watch "$@"
