# Wait for the laptop on Wi-Fi and forward its Deskflow key events to USB.
#
# The laptop connects to us (scripts/server.sh relays its Deskflow server), over
# TLS where each side accepts only the other's certificate.
#
# settings.toml needs CIRCUITPY_WIFI_SSID and CIRCUITPY_WIFI_PASSWORD.
# DESKFLOW_NAME defaults to "tentakle". scripts/provision.sh installs tls/.
#
# Do not switch to this screen while the Pico is plugged into the laptop that
# runs Deskflow: the keys would loop back into it.
import os
import time
import traceback

import microcontroller
import socketpool
import ssl
import supervisor
import wifi

import deskflow
from forward import Forwarder
from keyboard import Keyboard

PORT = 24800
NAME = os.getenv("DESKFLOW_NAME") or "tentakle"
# The server sends a keepalive every 3 s. A held key stays down at most this long.
# Also limits how long a stalled TLS handshake can keep others waiting.
TIMEOUT_S = 7


def tls_context():
    context = ssl.create_default_context()
    context.load_cert_chain("tls/pico.crt", "tls/pico.key")
    # Without this, any certificate from a public CA would be accepted.
    context.load_verify_locations(cadata=TRUSTED)
    return context


def join_wifi():
    """Rejoin, restarting the radio and finally the Pico if that keeps failing."""
    for attempt in range(1, 6):
        print("joining Wi-Fi, attempt", attempt)
        try:
            wifi.radio.connect(
                os.getenv("CIRCUITPY_WIFI_SSID"),
                os.getenv("CIRCUITPY_WIFI_PASSWORD"),
            )
            return
        except ConnectionError as error:
            print(error)
            wifi.radio.enabled = False
            time.sleep(1)
            wifi.radio.enabled = True
            time.sleep(3)
    print("resetting")
    microcontroller.reset()


def listen(pool):
    listener = pool.socket(pool.AF_INET, pool.SOCK_STREAM)
    listener.setsockopt(pool.SOL_SOCKET, pool.SO_REUSEADDR, 1)
    listener.bind(("0.0.0.0", PORT))
    listener.listen(1)
    # Wake up now and then to notice lost Wi-Fi.
    listener.settimeout(5)
    print("listening on %s:%d" % (wifi.radio.ipv4_address, PORT))
    return listener


def serve(connection, context):
    """Run one session until it fails."""
    sock = connection
    try:
        connection.settimeout(TIMEOUT_S)
        # Not listener-side TLS: its handshake would ignore the timeout. Here the
        # first read does the handshake and rejects a wrong certificate.
        sock = context.wrap_socket(connection, server_side=True)
        client = deskflow.Client(sock, NAME, forwarder)
        client.handshake()
        print("connected as", NAME)
        while True:
            client.step()
    except Exception as error:
        print("connection closed:", type(error).__name__, error)
    finally:
        forwarder.release_all()
        sock.close()


try:
    forwarder = Forwarder(Keyboard())
    forwarder.release_all()

    # The context keeps a pointer into this string, so it must stay referenced.
    with open("tls/laptop.crt") as file:
        TRUSTED = file.read()
    context = tls_context()

    pool = socketpool.SocketPool(wifi.radio)
    if not wifi.radio.connected:
        join_wifi()
    listener = listen(pool)

    while True:
        if not wifi.radio.connected:
            # The old socket may not survive a radio restart.
            listener.close()
            join_wifi()
            listener = listen(pool)
        try:
            connection, address = listener.accept()
        except OSError:
            continue  # timed out
        print("connection from", address[0])
        serve(connection, context)
except Exception as error:
    # A bug must not leave the Pico dead in a server: report it and start over.
    traceback.print_exception(error)
    time.sleep(5)
    supervisor.reload()
