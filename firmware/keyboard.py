# Minimal USB keyboard using raw 8-byte boot reports.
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

    def press(self, usage):
        """Hold a key down, given its HID usage code."""
        if 0xE0 <= usage <= 0xE7:
            self._report[0] |= 1 << (usage - 0xE0)
        # MicroPython cannot test "int in bytearray", hence the generator.
        elif not any(self._report[i] == usage for i in range(2, 8)):
            for i in range(2, 8):
                if not self._report[i]:
                    self._report[i] = usage
                    break
            else:
                return  # six keys already held
        self._send()

    def release(self, usage):
        if 0xE0 <= usage <= 0xE7:
            self._report[0] &= ~(1 << (usage - 0xE0)) & 0xFF
        else:
            for i in range(2, 8):
                if self._report[i] == usage:
                    self._report[i] = 0
        self._send()

    def release_all(self):
        for i in range(len(self._report)):
            self._report[i] = 0
        self._send()

    def _send(self):
        self._device.send_report(self._report)
