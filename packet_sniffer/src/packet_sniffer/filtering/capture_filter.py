"""Throwaway check: can this machine capture raw frames?"""

from scapy.all import conf  # holds Scapy's settings and socket types

# Print the adapter names, because Windows names are not like "eth0".
print(conf.ifaces)

# conf.iface is the adapter Scapy picks by default.
# L2listen opens a receive-only socket at the Ethernet layer.
sock = conf.L2listen(iface=conf.iface)
try:
    count = 0
    # Stop after 5 frames: enough to prove it works.
    while count < 5:
        # recv_raw gives (type, bytes, timestamp) without decoding for you.
        _, raw, _ = sock.recv_raw(65535)
        # raw is None when nothing has arrived yet, so just try again.
        if raw is None:
            continue
        count += 1
        # Show the size and the 14-byte Ethernet header your Packet will decode.
        print(len(raw), raw[:14].hex(":"))
finally:
    # Always release the adapter, even after Ctrl+C or an error.
    sock.close()