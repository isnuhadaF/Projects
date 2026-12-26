import socket
import struct

import pytest
from packet_sniffer.core.packet import Packet


def ethernet_frame(payload: bytes, ethertype: int) -> bytes:
    destination = bytes.fromhex("AABBCCDDEEFF")
    source = bytes.fromhex("112233445566")

    return struct.pack(
        "!6s6sH",
        destination,
        source,
        ethertype
    ) + payload


def ipv4_packet(protocol: int, payload: bytes) -> bytes:
    source = socket.inet_aton("192.168.1.10")
    destination = socket.inet_aton("192.168.1.20")

    header = struct.pack(
        "!BBHHHBBH4s4s",
        0x45,               # Version 4, header length 20
        0,                  # TOS
        20 + len(payload),  # Total length
        1,                  # Identification
        0,                  # Fragment flags/offset
        64,                 # TTL
        protocol,
        0,                  # Header checksum
        source,
        destination
    )

    return ethernet_frame(header + payload, 0x0800)

def ipv6_packet(next_header: int, payload: bytes) -> bytes:
    source = socket.inet_pton(
        socket.AF_INET6, "2001:db8::1"
    )
    destination = socket.inet_pton(
        socket.AF_INET6, "2001:db8::2"
    )

    version_class_flow = 6 << 28

    header = struct.pack(
        "!IHBB16s16s",
        version_class_flow,
        len(payload),
        next_header,
        64,
        source,
        destination,
    )

    return ethernet_frame(header + payload, 0x86DD)

def tcp_segment(flags=0x02):
    return struct.pack(
        "!HHLLBBHHH",
        50000, 443,  # Source and destination ports
        0, 0,        # Sequence and acknowledgement
        0x50,        # Data offset: 5 words
        flags,
        8192,
        0,
        0
    )


def udp_segment():
    return struct.pack(
        "!HHHH",
        50000,
        53,
        8,
        0
    )


def arp_packet():
    return struct.pack(
        "!HHBBH6s4s6s4s",
        1,
        0x0800,
        6,
        4,
        1,
        bytes.fromhex("112233445566"),
        socket.inet_aton("192.168.1.10"),
        bytes.fromhex("000000000000"),
        socket.inet_aton("192.168.1.20")
    )


def test_parses_ipv4_addresses():
    packet = Packet(ipv4_packet(17, udp_segment()))

    assert packet.kind == "UDP"
    assert packet.src_ip == "192.168.1.10"
    assert packet.dst_ip == "192.168.1.20"


def test_parses_tcp_ports_and_flags():
    packet = Packet(ipv4_packet(6, tcp_segment()))

    assert packet.kind == "TCP"
    assert packet.src_port == 50000
    assert packet.dst_port == 443
    assert packet.tcp_flags == 0x02


def test_parses_udp_ports():
    packet = Packet(ipv4_packet(17, udp_segment()))

    assert packet.kind == "UDP"
    assert packet.src_port == 50000
    assert packet.dst_port == 53


def test_parses_arp():
    packet = Packet(ethernet_frame(arp_packet(), 0x0806))

    assert packet.kind == "ARP"
    assert packet.arp_ip == "192.168.1.10"
    assert packet.arp_mac == "11:22:33:44:55:66"


@pytest.mark.parametrize("raw", [
    b"",
    b"\x00" * 5,
    b"\x00" * 13,
])
def test_rejects_truncated_ethernet(raw):
    packet = Packet(raw)

    assert packet.malformed is True


def test_rejects_truncated_ipv4():
    raw = ethernet_frame(b"\x45" * 10, 0x0800)

    packet = Packet(raw)

    assert packet.malformed is True


def test_rejects_truncated_tcp():
    packet = Packet(ipv4_packet(6, b"\x00" * 10))

    assert packet.malformed is True


def test_rejects_truncated_udp():
    packet = Packet(ipv4_packet(17, b"\x00" * 4))

    assert packet.malformed is True


def test_unsupported_ethertype_is_other():
    packet = Packet(ethernet_frame(b"\x00" * 20, 0x88B5))

    assert packet.kind == "OTHER"
    assert packet.malformed is False


def test_rejects_ipv4_zero_total_length():
    payload = b"\x00" * 20

    raw = bytearray(ipv4_packet(6, tcp_segment()))

    # Ethernet header is 14 bytes.
    # IPv4 total-length field begins at offset 16.
    raw[16:18] = b"\x00\x00"

    packet = Packet(bytes(raw))

    assert packet.malformed is True


def test_rejects_ipv4_header_length_below_minimum():
    raw = bytearray(ipv4_packet(17, udp_segment()))

    # Ethernet header: 14 bytes.
    # Set IPv4 IHL to 4 words (16 bytes).
    raw[14] = 0x44

    packet = Packet(bytes(raw))

    assert packet.malformed is True

def test_rejects_truncated_ipv4_options():
    raw = bytearray(ipv4_packet(17, udp_segment()))

    # Claim an IPv4 header length of 24 bytes (6 words).
    raw[14] = 0x46

    # The actual available IPv4 data still contains only
    # the original 20-byte header and 8-byte UDP segment.
    # Remove 4 bytes so the claimed header cannot fit.
    del raw[14 + 20:14 + 24]

    packet = Packet(bytes(raw))

    assert packet.malformed is True

def test_rejects_invalid_tcp_data_offset():
    raw = bytearray(ipv4_packet(6, tcp_segment()))

    # Ethernet (14) + IPv4 (20) + TCP offset field (12)
    # Change TCP data offset from 5 words to 4.
    raw[46] = 0x40

    packet = Packet(bytes(raw))

    assert packet.malformed is True


def test_rejects_truncated_tcp_options():
    raw = bytearray(ipv4_packet(6, tcp_segment()))

    # Ethernet: 14 bytes
    # IPv4: 20 bytes
    # TCP begins at offset 34.
    # Set TCP data offset to 6 words (24 bytes).
    raw[46] = 0x60

    # Remove the four bytes that the claimed options require.
    del raw[54:58]

    # Update IPv4 total length to reflect the captured data.
    raw[16:18] = struct.pack("!H", 20 + 20)

    packet = Packet(bytes(raw))

    assert packet.malformed is True


def test_rejects_udp_length_below_minimum():
    raw = bytearray(ipv4_packet(17, udp_segment()))

    # Ethernet (14) + IPv4 (20) + UDP length field (4)
    raw[38:40] = struct.pack("!H", 7)

    packet = Packet(bytes(raw))

    assert packet.malformed is True


def test_rejects_udp_length_exceeding_ip_payload():
    raw = bytearray(ipv4_packet(17, udp_segment()))

    # Ethernet (14) + IPv4 (20) + UDP length field (4).
    raw[38:40] = struct.pack("!H", 100)

    packet = Packet(bytes(raw))

    assert packet.malformed is True



def test_does_not_parse_transport_from_incomplete_first_fragment():
    raw = bytearray(ipv4_packet(6, tcp_segment()))

    # Ethernet (14) + IPv4 flags/fragment-offset field (6).
    # Set MF (More Fragments), with offset zero.
    raw[20:22] = struct.pack("!H", 0x2000)

    packet = Packet(bytes(raw))

    assert packet.kind == "IPv4"
    assert packet.src_port is None
    assert packet.dst_port is None
    assert packet.malformed is False



def test_rejects_truncated_icmp():
    packet = Packet(ipv4_packet(1, b"\x08\x00\x00\x00"))

    assert packet.malformed is True


def test_does_not_parse_transport_from_later_fragment():
    raw = bytearray(ipv4_packet(6, tcp_segment()))
    raw[20:22] = struct.pack("!H", 0x0001)

    packet = Packet(bytes(raw))

    assert packet.kind == "IPv4"
    assert packet.src_port is None
    assert packet.dst_port is None
    assert packet.malformed is False



def test_parses_tcp_after_ipv4_options():
    raw = bytearray(ipv4_packet(6, tcp_segment()))

    ethernet_header_length = 14
    ipv4_header_length = 20

    options = b"\x01\x01\x01\x01"

    raw[14] = 0x46  # IPv4, header length = 24 bytes
    total_length = struct.unpack_from("!H", raw, 16)[0]
    struct.pack_into("!H", raw, 16, total_length + len(options))

    insert_at = ethernet_header_length + ipv4_header_length
    raw[insert_at:insert_at] = options

    packet = Packet(bytes(raw))

    assert packet.malformed is False
    assert packet.kind == "TCP"
    assert packet.src_port == 50000
    assert packet.dst_port == 443


def test_rejects_ipv4_header_length_exceeding_total_length():
    raw = bytearray(ipv4_packet(6, tcp_segment()))

    raw[14] = 0x46  # Claims a 24-byte IPv4 header
    raw[16:18] = struct.pack("!H", 20)  # But total length is only 20

    packet = Packet(bytes(raw))

    assert packet.malformed is True
    assert packet.src_port is None



def test_rejects_tcp_header_length_exceeding_segment():
    raw = bytearray(ipv4_packet(6, tcp_segment()))

    tcp_offset = 14 + 20
    raw[tcp_offset + 12] = 0xF0  # Claims a 60-byte TCP header

    packet = Packet(bytes(raw))

    assert packet.malformed is True
    assert packet.src_port is None


def test_ipv6_frame_is_identified_as_ipv6():
    packet = Packet(ipv6_packet(59, b""))

    assert packet.kind == "IPv6"
    assert packet.malformed is False
    assert packet.src_ip == "2001:db8::1"
    assert packet.dst_ip == "2001:db8::2"

def test_parses_ipv6_addresses():
    packet = Packet(ipv6_packet(17, udp_segment()))

    assert packet.src_ip == "2001:db8::1"
    assert packet.dst_ip == "2001:db8::2"


def test_identifies_ipv6_udp():
    packet = Packet(ipv6_packet(17, udp_segment()))

    assert packet.kind == "UDP"
    assert packet.src_port == 50000
    assert packet.dst_port == 53
    assert packet.malformed is False



def test_parses_ipv6_tcp_ports_and_flags():
    packet = Packet(ipv6_packet(6, tcp_segment()))

    assert packet.kind == "TCP"
    assert packet.src_ip == "2001:db8::1"
    assert packet.dst_ip == "2001:db8::2"
    assert packet.src_port == 50000
    assert packet.dst_port == 443
    assert packet.tcp_flags == 0x02
    assert packet.malformed is False


def test_identifies_ipv6_icmp():
    echo_request = struct.pack(
        "!BBHHH",
        128,  # ICMPv6 Echo Request
        0,
        4321,
        1234,
        5,
    )

    packet = Packet(ipv6_packet(58, echo_request))

    assert packet.kind == "ICMPv6"
    assert packet.src_ip == "2001:db8::1"
    assert packet.dst_ip == "2001:db8::2"
    assert packet.malformed is False


def test_rejects_malformed_ipv6_extension_header():
    # Hop-by-Hop header claims 16 bytes,
    # but only 8 bytes are available.
    malformed_extension = struct.pack(
        "!BB6s",
        17,
        1,
        b"\x00" * 6,
    )

    packet = Packet(
        ipv6_packet(0, malformed_extension)
    )

    assert packet.malformed is True
