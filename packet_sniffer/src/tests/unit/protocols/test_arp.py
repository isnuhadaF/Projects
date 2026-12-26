import socket
import struct

import pytest

from packet_sniffer.protocols.arp import parse_arp


def make_arp_packet(operation=1):
    return struct.pack(
        "!HHBBH6s4s6s4s",
        1,
        0x0800,
        6,
        4,
        operation,
        bytes.fromhex("112233445566"),
        socket.inet_aton("192.168.1.10"),
        bytes.fromhex("AABBCCDDEEFF"),
        socket.inet_aton("192.168.1.20"),
    )


def test_parses_arp_request():
    packet = parse_arp(make_arp_packet())

    assert packet.operation == 1
    assert packet.sender_mac == "11:22:33:44:55:66"
    assert packet.sender_ip == "192.168.1.10"
    assert packet.target_mac == "aa:bb:cc:dd:ee:ff"
    assert packet.target_ip == "192.168.1.20"


def test_parses_arp_reply():
    packet = parse_arp(make_arp_packet(operation=2))

    assert packet.operation == 2


def test_rejects_truncated_arp():
    with pytest.raises(ValueError, match="Truncated ARP"):
        parse_arp(b"\x00" * 20)


def test_rejects_unsupported_hardware_type():
    raw = bytearray(make_arp_packet())
    raw[0:2] = struct.pack("!H", 2)

    with pytest.raises(ValueError, match="Unsupported ARP"):
        parse_arp(bytes(raw))


def test_rejects_unsupported_protocol_type():
    raw = bytearray(make_arp_packet())
    raw[2:4] = struct.pack("!H", 0x86DD)

    with pytest.raises(ValueError, match="Unsupported ARP"):
        parse_arp(bytes(raw))


def test_rejects_invalid_address_lengths():
    raw = bytearray(make_arp_packet())
    raw[4] = 8

    with pytest.raises(ValueError, match="Unsupported ARP"):
        parse_arp(bytes(raw))