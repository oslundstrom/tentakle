#!/usr/bin/env bash
# Copy the firmware to the Pico.
#   scripts/deploy.sh        to a mounted CIRCUITPY drive
#   scripts/deploy.sh HOST   over Wi-Fi (web workflow), in target mode
# boot.py changes only take effect after replugging the Pico.
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ $# -gt 0 ]]; then
    pass=${CIRCUITPY_WEB_API_PASSWORD:-}
    [[ -n $pass ]] || read -rsp "Web workflow password: " pass && echo
    pass=${pass//\\/\\\\}
    pass=${pass//\"/\\\"}
    # code.py last, so the modules it imports are already in place.
    for f in $(ls firmware/*.py | grep -v '/code\.py$') firmware/code.py; do
        # The password goes through stdin to stay out of the process list.
        printf 'user = ":%s"\n' "$pass" |
            # Each write restarts the code, which can stall the next request.
            curl -K - --fail --silent --show-error --max-time 15 \
                --retry 5 --retry-delay 3 --retry-all-errors \
                -T "$f" "http://$1/fs/$(basename "$f")" >/dev/null
        echo "uploaded $f"
    done
    exit
fi

mount=$(findmnt -rno TARGET -S LABEL=CIRCUITPY || findmnt -rno TARGET "/run/media/$USER/CIRCUITPY") || {
    echo "CIRCUITPY is not mounted. Try: udisksctl mount -b /dev/disk/by-label/CIRCUITPY" >&2
    exit 1
}

cp firmware/*.py "$mount/"
sync
echo "Deployed to $mount"
