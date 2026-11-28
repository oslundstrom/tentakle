# tentakle
KVM for laptops

The laptop shows the target's HDMI output through a USB capture device, and a
Raspberry Pi Pico W plugged into the target types what Deskflow sends it.
See [docs/PLAN.md](docs/PLAN.md).

## Setup
1. Install CircuitPython on the Pico W and put `CIRCUITPY_WIFI_SSID`,
   `CIRCUITPY_WIFI_PASSWORD` and `CIRCUITPY_WEB_API_PASSWORD` in its
   `settings.toml`.
2. With the Pico in the laptop (no jumper) and `CIRCUITPY` mounted:
   ```sh
   nix-shell --run 'scripts/provision.sh && scripts/deploy.sh'
   ```
3. Fit the jumper (GP15 to GND) and plug the Pico into the target.

## Use
```sh
nix-shell --run 'scripts/server.sh <pico-ip>'  # Ctrl+Alt+PageDown / PageUp
nix-shell --run scripts/video.sh
```

## Development
```sh
scripts/deploy.sh <pico-ip>                    # over Wi-Fi, in target mode
python3 -B -m unittest discover tests
micropython tests/micropython_check.py
python3 tests/pico_link.py <pico-ip>           # against the real Pico
```
