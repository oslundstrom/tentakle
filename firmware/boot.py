# Runs once per power-up, before USB starts.
#
# Jumper from GP15 (pin 20) to GND (pin 18):
#   fitted:  target mode. The host sees only a boot keyboard (works in BIOS).
#   removed: development mode. CIRCUITPY drive and serial console stay enabled.
import board
import digitalio
import storage
import usb_cdc
import usb_hid
import usb_midi

jumper = digitalio.DigitalInOut(board.GP15)
jumper.switch_to_input(pull=digitalio.Pull.UP)
target_mode = not jumper.value
jumper.deinit()

usb_midi.disable()

if target_mode:
    # A boot keyboard must be the first USB device, so nothing else is enabled.
    storage.disable_usb_drive()
    usb_cdc.disable()
    usb_hid.enable((usb_hid.Device.KEYBOARD,), boot_device=1)
else:
    usb_hid.enable((usb_hid.Device.KEYBOARD,))

print("target mode" if target_mode else "development mode")
