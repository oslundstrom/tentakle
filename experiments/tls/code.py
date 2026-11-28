# TLS experiment: an echo server that requires the laptop's certificate.
# Replaces the KVM firmware while testing. Does not use the USB keyboard.
import gc
import time

import socketpool
import ssl
import wifi

# Loaded so that the memory figures include the real firmware's modules.
import deskflow  # noqa: F401
import forward  # noqa: F401
import keyboard  # noqa: F401

PORT = 24801


def free():
    gc.collect()
    return gc.mem_free()


def read(path):
    with open(path) as f:
        return f.read()


print("free at start:", free())
# The context keeps a pointer into this string, so it must stay referenced.
peer = read("tls/laptop.crt")
context = ssl.create_default_context()
context.load_cert_chain("tls/pico.crt", "tls/pico.key")  # takes paths
# Without this call the public CA bundle would be trusted for client certificates.
context.load_verify_locations(cadata=peer)

pool = socketpool.SocketPool(wifi.radio)
listener = pool.socket(pool.AF_INET, pool.SOCK_STREAM)
listener.setsockopt(pool.SOL_SOCKET, pool.SO_REUSEADDR, 1)
server = context.wrap_socket(listener, server_side=True)
server.bind(("0.0.0.0", PORT))
server.listen(1)
print("listening on %s:%d, free: %d" % (wifi.radio.ipv4_address, PORT, free()))

buffer = bytearray(512)
while True:
    try:
        start = time.monotonic()
        connection, address = server.accept()  # includes the handshake
        elapsed = time.monotonic() - start
        try:
            connection.settimeout(10)
            remaining = free()
            print("accepted", address[0], "free:", remaining)
            greeting = b"free=%d\n" % remaining
            connection.send(greeting)
            while True:
                count = connection.recv_into(buffer)
                if not count:
                    break
                connection.send(buffer[:count])
        finally:
            connection.close()
    except Exception as error:
        print("rejected or lost:", type(error).__name__, error, "free:", free())
