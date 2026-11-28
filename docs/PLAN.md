# Plan

A KVM for configuring headless servers from a laptop.

```
server HDMI --> UGREEN capture --USB--> laptop: mpv window
                                        laptop: Deskflow server
                                             | Wi-Fi (Synergy protocol, TCP)
server USB  <--micro USB (HID + power)--- Pico W: CircuitPython client
```

## Decisions
- Video in mpv, input through Deskflow, switched with a keyboard hotkey.
- The Pico W joins an existing Wi-Fi network.
- BIOS and OS installers must work. Mouse support comes later.
- CircuitPython for the prototype.

## Milestones
1. **Video:** low-latency capture in mpv (`scripts/video.sh`).
2. **HID:** CircuitPython types a test string over USB, as a BIOS-compatible
   (boot) keyboard.
3. **Network:** join Wi-Fi, complete the Deskflow handshake, log events.
4. **Keyboard:** forward physical key codes; release all keys on disconnect.
   Check that Super and Alt+Tab reach the server rather than i3, and test in BIOS.
5. **Hardening:** hide the Pico's USB drive and serial port from the server
   (with a jumper to restore them), auto-reconnect, one launcher script.
6. **Encryption:** required before typing real credentials.
7. **Mouse:** absolute positioning.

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
The first prototype runs Deskflow without TLS, so keystrokes are readable on the
network. Use dummy input only until milestone 6.
