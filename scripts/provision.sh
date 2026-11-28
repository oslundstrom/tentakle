#!/usr/bin/env bash
# Create the certificates (once) and copy the Pico's to a mounted CIRCUITPY drive.
set -euo pipefail

certs=$("$(dirname "$0")/make-certs.sh")
mount=$(findmnt -rno TARGET -S LABEL=CIRCUITPY) || {
    echo "CIRCUITPY is not mounted. Try: udisksctl mount -b /dev/disk/by-label/CIRCUITPY" >&2
    exit 1
}
mkdir -p "$mount/tls"
cp "$certs/pico.crt" "$certs/pico.key" "$certs/laptop.crt" "$mount/tls/"
sync
echo "Certificates installed on $mount"
