#!/bin/sh
# Versora sync for Linux/macOS: ./sync.sh /media/you/Ventoy
[ -z "$1" ] && { echo "usage: $0 <mount point of the Ventoy USB>"; exit 1; }
exec python3 "$(dirname "$0")/versora.py" sync "$1"
