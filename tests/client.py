#!/usr/bin/env python3
"""Run the firmware's Deskflow client on the laptop and print its events."""
import pathlib
import socket
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "firmware"))
import deskflow  # noqa: E402

host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
port = int(sys.argv[2]) if len(sys.argv) > 2 else 24800
with socket.create_connection((host, port), timeout=10) as sock:
    client = deskflow.Client(sock, "tentakle", lambda *e: print(*e, flush=True))
    client.handshake()
    print("connected", flush=True)
    while True:
        client.step()
