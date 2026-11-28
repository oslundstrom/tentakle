# Turn Deskflow input events into USB key presses.
import keymap


class Forwarder:
    def __init__(self, keyboard, log=print):
        self._keyboard = keyboard
        self._log = log

    def __call__(self, event, *args):
        # Never log which keys are typed: they may be passwords.
        try:
            if event in ("key_down", "key_up"):
                button = args[-1]
                usage = keymap.usage(button)
                if usage is None:
                    self._log("unsupported key")
                elif event == "key_down":
                    self._keyboard.press(usage)
                else:
                    self._keyboard.release(usage)
            elif event in ("enter", "leave"):
                self._log(event)
                self._keyboard.release_all()
            # key_repeat is ignored: the target repeats held keys itself.
        except OSError as error:
            # The target is not listening, for example while it reboots.
            self._log("USB error: %s" % error)

    def release_all(self):
        """Call when the connection drops, so that no key stays held."""
        self("leave")
