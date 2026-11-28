#!/usr/bin/env bash
# Self-signed ECDSA P-256 certificates; each side trusts exactly the other's.
# "intruder" exists only to check that the Pico rejects a wrong certificate.
set -euo pipefail
umask 077
dir=${1:-$HOME/.config/tentakle/tls}
mkdir -p "$dir"
for name in laptop pico intruder; do
    [[ -e $dir/$name.key ]] && continue
    openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
        -days 3650 -subj "/CN=tentakle-$name" \
        -keyout "$dir/$name.key" -out "$dir/$name.crt" 2>/dev/null
done
echo "$dir"
