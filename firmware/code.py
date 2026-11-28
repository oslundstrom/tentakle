# Milestone 3: connect to Deskflow over Wi-Fi and log input events.
# Nothing is forwarded to USB yet.
#
# settings.toml needs CIRCUITPY_WIFI_SSID, CIRCUITPY_WIFI_PASSWORD and
# DESKFLOW_HOST (the laptop's IP). DESKFLOW_NAME defaults to "tentakle".
import os
import time

import socketpool
import wifi

import deskflow

PORT = 24800
HOST = os.getenv("DESKFLOW_HOST")
NAME = os.getenv("DESKFLOW_NAME") or "tentakle"


def log_event(event, *args):
    # Prints every key: use dummy input only.
    print(event, *args)


if not HOST:
    raise RuntimeError("set DESKFLOW_HOST in settings.toml")

pool = socketpool.SocketPool(wifi.radio)

while True:
    try:
        if not wifi.radio.connected:
            print("joining Wi-Fi")
            wifi.radio.connect(
                os.getenv("CIRCUITPY_WIFI_SSID"),
                os.getenv("CIRCUITPY_WIFI_PASSWORD"),
            )
        print("connecting to %s:%d from %s" % (HOST, PORT, wifi.radio.ipv4_address))
        with pool.socket(pool.AF_INET, pool.SOCK_STREAM) as sock:
            # The server sends a keepalive every 3 s.
            sock.settimeout(10)
            sock.connect((HOST, PORT))
            client = deskflow.Client(sock, NAME, log_event)
            client.handshake()
            print("connected as", NAME)
            while True:
                client.step()
    except (OSError, ConnectionError, deskflow.ProtocolError) as error:
        print("connection lost:", error)
        time.sleep(3)
