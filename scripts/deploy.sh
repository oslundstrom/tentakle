#!/usr/bin/env bash
# Copy the firmware to a mounted CIRCUITPY drive.
# boot.py changes only take effect after replugging the Pico.
set -euo pipefail

cd "$(dirname "$0")/.."
mount=$(findmnt -rno TARGET -S LABEL=CIRCUITPY || findmnt -rno TARGET "/run/media/$USER/CIRCUITPY") || {
    echo "CIRCUITPY is not mounted. Try: udisksctl mount -b /dev/disk/by-label/CIRCUITPY" >&2
    exit 1
}

cp firmware/*.py "$mount/"
sync
echo "Deployed to $mount"
