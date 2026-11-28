# Run the key handling under MicroPython, which CircuitPython is based on.
# It lacks some CPython features. Run from the repo root:
#   micropython tests/micropython_check.py
import sys

sys.path.insert(0, "firmware")


class Device:
    usage_page, usage = 1, 6
    last = None

    def send_report(self, report):
        self.last = bytes(report)


class UsbHid:
    devices = [Device()]


sys.modules["usb_hid"] = UsbHid

import keymap
from forward import Forwarder
from keyboard import Keyboard

device = UsbHid.devices[0]
forward = Forwarder(Keyboard())

# every supported key, down twice (a repeated press) and up
for code in keymap._EVDEV:
    button = code + keymap.X_OFFSET
    forward("key_down", 0, 0, button)
    forward("key_down", 0, 0, button)
    forward("key_up", 0, 0, button)
    assert device.last == bytes(8), code

# more keys than the report holds
for button in range(38, 46):
    forward("key_down", 0, 0, button)
forward.release_all()
assert device.last == bytes(8)
print("OK")
