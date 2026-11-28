# Plan

A KVM for configuring headless servers from a laptop.

```
server HDMI --> UGREEN capture --USB--> laptop: mpv window
                                        laptop: Deskflow server (localhost only)
                                             | socat
                                             | Wi-Fi, TLS (laptop connects)
server USB  <--micro USB (HID + power)--- Pico W: CircuitPython, port 24800
```

## Decisions
- Video in mpv, input through Deskflow, switched with a keyboard hotkey.
- The Pico W joins an existing Wi-Fi network.
- The laptop opens the connection, so it needs no open port.
- TLS with a self-signed certificate on each side; each accepts only the other's.
  Tested on the Pico W (`experiments/tls/`), so a Pico 2 W is not needed.
- BIOS and OS installers must work. Mouse support comes later.
- CircuitPython for the prototype.

## Milestones
1. Video in mpv. **Done.**
2. Boot keyboard over USB. **Done.**
3. Deskflow over Wi-Fi. **Done.**
4. Key forwarding. **Done**; still to check in BIOS.
5. Encryption and authentication, laptop connects to the Pico. **Done.**
6. Hardening: one launcher script, a stable way to find the Pico, web workflow
   off outside development.
7. Mouse: absolute positioning.

## Development
- Install CircuitPython with the Pico plugged into the laptop.
- Update code over Wi-Fi with `scripts/deploy.sh <pico-ip>` (CircuitPython's web
  workflow). This needs target mode, so that the USB drive is disabled.
- Run both checks before deploying; CircuitPython lacks some CPython features:
  `python3 -B -m unittest discover tests` and
  `micropython tests/micropython_check.py`.
- Logs come from the Pico's USB serial console in development mode. There is only
  one micro USB cable, so the debug probe is not used. SWD is only needed for a
  C rewrite.

## Security
- Keystrokes are encrypted between the laptop and the Pico.
- The private keys are in `~/.config/tentakle/tls/` on the laptop and `tls/` on the
  Pico.
- While web workflow is enabled, anyone with its password, which is sent over
  plain HTTP, can read the Pico's key and replace the firmware.
- In development mode, whatever the Pico is plugged into can do the same over USB.
- Someone on the network can delay a connection by stalling it, but not get in.
