#!/usr/bin/env python3
"""Check the Pico's TLS server. Usage: test.py PICO_IP [CERT_DIR]"""
import pathlib
import socket
import ssl
import sys
import time

PORT = 24801
host = sys.argv[1]
certs = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "~/.config/tentakle/tls").expanduser()


def connect(identity):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False  # the one trusted certificate is pinned
    context.load_verify_locations(certs / "pico.crt")
    if identity:
        context.load_cert_chain(certs / f"{identity}.crt", certs / f"{identity}.key")
    raw = socket.create_connection((host, PORT), timeout=20)
    return context.wrap_socket(raw)


def receive(sock, count):
    data = b""
    while len(data) < count:
        chunk = sock.recv(count - len(data))
        if not chunk:
            raise ConnectionError("closed")
        data += chunk
    return data


def session(identity, echoes):
    """Return handshake time, greeting, echo times and TLS version."""
    start = time.monotonic()
    with connect(identity) as sock:
        handshake = time.monotonic() - start
        greeting = b""
        while not greeting.endswith(b"\n"):
            greeting += receive(sock, 1)
        times = []
        for _ in range(echoes):
            message = b"\0\0\0\x0aDKDN123456"  # the size of a key event
            start = time.monotonic()
            sock.sendall(message)
            assert receive(sock, len(message)) == message
            times.append(time.monotonic() - start)
        return handshake, greeting.decode().strip(), sorted(times), sock.version()


failures = 0


def report(ok, text):
    global failures
    failures += not ok
    print("PASS" if ok else "FAIL", text)


try:
    handshake, greeting, times, version = session("laptop", 50)
    report(True, f"right certificate: {version}, handshake {handshake:.2f} s, {greeting}")
    print(f"     round trip median {times[25] * 1000:.0f} ms, worst {times[-1] * 1000:.0f} ms")
except Exception as error:
    report(False, f"right certificate: {error!r}")

for identity, label in ((None, "no certificate"), ("intruder", "wrong certificate")):
    time.sleep(1)
    try:
        session(identity, 1)
        report(False, f"{label}: was let in")
    except (ssl.SSLError, ConnectionError) as error:
        report(True, f"{label}: rejected ({type(error).__name__})")
    except Exception as error:
        report(False, f"{label}: inconclusive, {error!r}")

time.sleep(1)
try:
    greetings = []
    for _ in range(10):
        greetings.append(session("laptop", 1)[1])
        time.sleep(0.5)
    report(True, f"10 reconnects: first {greetings[0]}, last {greetings[-1]}")
except Exception as error:
    report(False, f"reconnect {len(greetings) + 1}: {error!r}")

sys.exit(1 if failures else 0)
