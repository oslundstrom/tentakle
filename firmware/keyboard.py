# Minimal USB keyboard using raw 8-byte reports.
import usb_hid


class Keyboard:
    def __init__(self):
        for device in usb_hid.devices:
            if device.usage_page == 0x01 and device.usage == 0x06:
                self._device = device
                break
        else:
            raise RuntimeError("no USB keyboard; check boot.py")
        # modifiers, reserved, six key slots
        self._report = bytearray(8)

    def tap(self, usage):
        """Press and release one key, given its HID usage code."""
        self._report[2] = usage
        self._device.send_report(self._report)
        self.release_all()

    def release_all(self):
        for i in range(len(self._report)):
            self._report[i] = 0
        self._device.send_report(self._report)
