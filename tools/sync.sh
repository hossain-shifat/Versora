#!/bin/sh
# Versora sync for Linux/macOS: ./sync.sh [/media/you/Ventoy]   (sorts ISO + Tools into folders, names, stats)
# Without the mount point it finds the Ventoy USB by itself.
exec python3 "$(dirname "$0")/versora.py" sync "$@"
