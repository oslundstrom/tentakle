# Connect to Deskflow over Wi-Fi and forward key events to USB.
#
# settings.toml needs CIRCUITPY_WIFI_SSID, CIRCUITPY_WIFI_PASSWORD and
# DESKFLOW_HOST (the laptop's IP). DESKFLOW_NAME defaults to "tentakle".
#
# Do not switch to this screen while the Pico is plugged into the laptop that
# runs Deskflow: the keys would loop back into it.
import os
import time
import traceback

import socketpool
import supervisor
import wifi

import deskflow
from forward import Forwarder
from keyboard import Keyboard

PORT = 24800
HOST = os.getenv("DESKFLOW_HOST")
NAME = os.getenv("DESKFLOW_NAME") or "tentakle"
# The server sends a keepalive every 3 s. A held key stays down at most this long.
TIMEOUT_S = 7

if not HOST:
    raise RuntimeError("set DESKFLOW_HOST in settings.toml")

forwarder = Forwarder(Keyboard())
forwarder.release_all()
pool = socketpool.SocketPool(wifi.radio)

try:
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
                sock.settimeout(TIMEOUT_S)
                sock.connect((HOST, PORT))
                client = deskflow.Client(sock, NAME, forwarder)
                client.handshake()
                print("connected as", NAME)
                while True:
                    client.step()
        except (OSError, ConnectionError, deskflow.ProtocolError) as error:
            print("connection lost:", error)
            time.sleep(3)
        finally:
            forwarder.release_all()
except Exception as error:
    # A bug must not leave the Pico dead in a server: report it and start over.
    traceback.print_exception(error)
    time.sleep(5)
    supervisor.reload()
