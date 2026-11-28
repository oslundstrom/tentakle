# Minimal Deskflow (Synergy protocol 1.6) client, without TLS.
# Runs on CircuitPython and CPython; the caller supplies a connected socket.
import struct

VERSION = (1, 6)
MAX_MESSAGE = 512  # longer messages (clipboard, options) are discarded


class ProtocolError(Exception):
    pass


class Client:
    def __init__(self, sock, name, handler, width=1920, height=1080):
        """handler(event, *args) is called for input events:
        ("enter",), ("leave",), ("key_down", key, mask, button),
        ("key_repeat", key, mask, count, button), ("key_up", key, mask, button)
        """
        self._sock = sock
        self._name = name.encode()
        self._handler = handler
        self._size = (width, height)
        self._buffer = bytearray(MAX_MESSAGE)

    def _read_exactly(self, count):
        view = memoryview(self._buffer)
        done = 0
        while done < count:
            n = self._sock.recv_into(view[done:count], count - done)
            if not n:
                raise ProtocolError("connection closed")
            done += n
        return bytes(view[:count])

    def _read_message(self):
        length = struct.unpack(">I", self._read_exactly(4))[0]
        if length <= MAX_MESSAGE:
            return self._read_exactly(length)
        while length:
            chunk = min(length, MAX_MESSAGE)
            self._read_exactly(chunk)
            length -= chunk
        return b""

    def _send(self, payload):
        data = struct.pack(">I", len(payload)) + payload
        while data:
            data = data[self._sock.send(data):]

    def handshake(self):
        hello = self._read_message()
        # "Synergy" or "Barrier", then the server's major and minor version
        if len(hello) != 11:
            raise ProtocolError("unexpected greeting: %r" % hello)
        self._send(
            hello[:7]
            + struct.pack(">HHI", VERSION[0], VERSION[1], len(self._name))
            + self._name
        )

    def step(self):
        """Handle one message. Blocks until it arrives or the socket times out."""
        message = self._read_message()
        code, body = message[:4], message[4:]
        if code == b"CALV":
            self._send(b"CALV")
        elif code == b"QINF":
            width, height = self._size
            # x, y, width, height, obsolete, mouse x, mouse y
            self._send(b"DINF" + struct.pack(">7h", 0, 0, width, height, 0, 0, 0))
        elif code == b"CINN":
            self._handler("enter")
        elif code == b"COUT":
            self._handler("leave")
        elif code == b"DKDN":
            self._handler("key_down", *struct.unpack(">3H", body[:6]))
        elif code == b"DKRP":
            self._handler("key_repeat", *struct.unpack(">4H", body[:8]))
        elif code == b"DKUP":
            self._handler("key_up", *struct.unpack(">3H", body[:6]))
        elif code in (b"CBYE", b"EBSY", b"EUNK", b"EBAD", b"EICV"):
            raise ProtocolError("server sent %s" % code.decode())
