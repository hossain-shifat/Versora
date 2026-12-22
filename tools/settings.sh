#!/bin/sh
# Versora settings for Linux/macOS: ./settings.sh [/media/you/Ventoy] [--theme clay --resolution 1920x1080 ...]
# No options = asks one question per setting. Saved for EVERY next boot.
exec python3 "$(dirname "$0")/versora.py" settings "$@"
