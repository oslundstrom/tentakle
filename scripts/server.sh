#!/usr/bin/env bash
# Run a Deskflow server and relay it to the Pico.
#   scripts/server.sh PICO_IP      (or set TENTAKLE_PICO)
#
#   Ctrl+Alt+PageDown  send the keyboard to the server (via the Pico)
#   Ctrl+Alt+PageUp    take it back
#
# Deskflow listens on localhost only. socat connects to the Pico over TLS, so the
# laptop needs no open port. Certificates: scripts/provision.sh
set -euo pipefail

pico=${1:-${TENTAKLE_PICO:?usage: scripts/server.sh PICO_IP}}
certs=$HOME/.config/tentakle/tls
for f in laptop.crt laptop.key pico.crt; do
    [[ -r $certs/$f ]] || { echo "missing $certs/$f; run scripts/provision.sh" >&2; exit 1; }
done

dir=${XDG_RUNTIME_DIR:?}/tentakle
mkdir -p "$dir"

cat > "$dir/screens.conf" <<CONF
section: links
end
section: options
    keystroke(control+alt+PageDown) = switchToScreen(tentakle)
    keystroke(control+alt+PageUp) = switchToScreen(laptop)
end
CONF

cat > "$dir/deskflow.conf" <<CONF
[core]
computerName=laptop
interface=127.0.0.1
port=24800

# TLS is done by socat; this connection never leaves the laptop.
[security]
tlsEnabled=false

# Screens. Deskflow 1.27 ignores a screens section in the server config.
[computer_laptop]
name=laptop

[computer_tentakle]
name=tentakle

[server]
externalConfig=true
externalConfigFile=$dir/screens.conf
CONF

deskflow-core server --new-instance --settings "$dir/deskflow.conf" &
server=$!
relay=
trap 'kill $server $relay 2>/dev/null || true' EXIT
trap 'exit 130' INT TERM

tls="cert=$certs/laptop.crt,key=$certs/laptop.key,cafile=$certs/pico.crt,commonname=tentakle-pico"
while kill -0 $server 2>/dev/null; do
    # -d0: errors only. Returns when either side closes.
    socat -d0 "OPENSSL:$pico:24800,$tls,connect-timeout=10,nodelay" \
        TCP:127.0.0.1:24800,nodelay &
    relay=$!
    wait $relay || true
    sleep 3
done
