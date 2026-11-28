#!/usr/bin/env python3
"""Check a running Pico from the laptop: python3 tests/pico_link.py PICO_IP

Plays the Deskflow server. Sends no key events, so nothing gets typed.
"""
import pathlib
import socket
import ssl
import struct
import sys
import time

PORT = 24800
CERTS = pathlib.Path("~/.config/tentakle/tls").expanduser()
host = sys.argv[1]
failures = 0


def connect(identity):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False  # the one trusted certificate is pinned
    context.load_verify_locations(CERTS / "pico.crt")
    if identity:
        context.load_cert_chain(CERTS / f"{identity}.crt", CERTS / f"{identity}.key")
    return context.wrap_socket(socket.create_connection((host, PORT), timeout=20))


def send(sock, payload):
    sock.sendall(struct.pack(">I", len(payload)) + payload)


def receive(sock):
    def exactly(count):
        data = b""
        while len(data) < count:
            chunk = sock.recv(count - len(data))
            if not chunk:
                raise ConnectionError("closed")
            data += chunk
        return data

    return exactly(struct.unpack(">I", exactly(4))[0])


def session(identity="laptop"):
    with connect(identity) as sock:
        send(sock, b"Barrier" + struct.pack(">HH", 1, 8))
        assert receive(sock).endswith(b"tentakle"), "bad greeting"
        send(sock, b"QINF")
        assert receive(sock).startswith(b"DINF"), "no screen info"
        for _ in range(3):
            send(sock, b"CALV")
            assert receive(sock) == b"CALV", "no keepalive"
            time.sleep(1)


def check(label, action, rejected=False):
    global failures
    time.sleep(1)
    start = time.monotonic()
    try:
        action()
        ok, detail = not rejected, "accepted"
    except (ssl.SSLError, ConnectionError) as error:
        ok, detail = rejected, f"rejected ({type(error).__name__})"
    except Exception as error:
        ok, detail = False, repr(error)
    failures += not ok
    print("PASS" if ok else "FAIL", f"{label}: {detail}, {time.monotonic() - start:.1f} s")


def plain():
    with socket.create_connection((host, PORT), timeout=20) as sock:
        send(sock, b"Barrier" + struct.pack(">HH", 1, 8))
        if not sock.recv(100).startswith(b"\x00\x00"):  # a TLS alert, or nothing
            raise ConnectionError("no protocol reply")


check("laptop certificate", session)
check("no certificate", lambda: session(None), rejected=True)
check("wrong certificate", lambda: session("intruder"), rejected=True)
check("no TLS", plain, rejected=True)

# A client that connects and says nothing must not lock the laptop out.
with socket.create_connection((host, PORT), timeout=20):
    check("laptop while another client stalls", session)

for number in range(1, 11):
    check(f"reconnect {number}", session)
check("no certificate, afterwards", lambda: session(None), rejected=True)

sys.exit(1 if failures else 0)
