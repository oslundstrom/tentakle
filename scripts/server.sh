#!/usr/bin/env bash
# Run a Deskflow server for the Pico.
#   Ctrl+Alt+PageDown  send the keyboard to the server (via the Pico)
#   Ctrl+Alt+PageUp    take it back
# TLS is off: keystrokes cross the network in clear text. Use dummy input only.
set -euo pipefail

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
port=24800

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

exec deskflow-core server --new-instance --settings "$dir/deskflow.conf"
