"""Key forwarding with a fake USB device. Run: python3 -B -m unittest discover tests"""
import pathlib
import sys
import types
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "firmware"))


class FakeDevice:
    usage_page, usage = 0x01, 0x06

    def __init__(self):
        self.reports = []
        self.fail = False

    def send_report(self, report):
        if self.fail:
            raise OSError("USB busy")
        self.reports.append(bytes(report))


device = FakeDevice()
sys.modules["usb_hid"] = types.SimpleNamespace(devices=[device])

import keymap  # noqa: E402
from forward import Forwarder  # noqa: E402
from keyboard import Keyboard  # noqa: E402

# X keycodes
A, CTRL, ALT, DELETE, LSGT = 38, 37, 64, 119, 94


def report(modifiers=0, *keys):
    return bytes([modifiers, 0, *keys, *[0] * (6 - len(keys))])


class ForwardTest(unittest.TestCase):
    def setUp(self):
        device.reports.clear()
        device.fail = False
        self.log = []
        self.forward = Forwarder(Keyboard(), self.log.append)

    def down(self, button):
        self.forward("key_down", 0, 0, button)

    def up(self, button):
        self.forward("key_up", 0, 0, button)

    def test_press_and_release(self):
        self.down(A)
        self.up(A)
        self.assertEqual(device.reports, [report(0, 0x04), report()])

    def test_ctrl_alt_delete(self):
        for button in (CTRL, ALT, DELETE):
            self.down(button)
        self.assertEqual(device.reports[-1], report(0x05, 0x4C))

    def test_leave_releases_everything(self):
        self.down(CTRL)
        self.down(A)
        self.forward("leave")
        self.assertEqual(device.reports[-1], report())

    def test_at_most_six_keys(self):
        for button in range(A, A + 7):
            self.down(button)
        self.assertEqual(len(device.reports), 6)

    def test_iso_key(self):
        self.assertEqual(keymap.usage(LSGT), 0x64)

    def test_no_usage_is_mapped_twice(self):
        usages = list(keymap._EVDEV.values())
        self.assertEqual(len(usages), len(set(usages)))

    def test_typed_keys_are_not_logged(self):
        self.down(A)
        self.up(A)
        self.assertEqual(self.log, [])

    def test_usb_error_does_not_raise(self):
        device.fail = True
        self.down(A)
        self.forward.release_all()
        self.assertIn("USB error: USB busy", self.log)


if __name__ == "__main__":
    unittest.main()
