import socket
import struct

import pytest

from packet_sniffer.protocols.ipv4 import parse_ipv4


def make_ipv4_packet(payload=b"", protocol=17, flags_offset=0):
    return struct.pack(
        "!BBHHHBBH4s4s",
        0x45,
        0,
        20 + len(payload),
        1234,
        flags_offset,
        64,
        protocol,
        0,
        socket.inet_aton("192.168.1.10"),
        socket.inet_aton("192.168.1.20"),
    ) + payload


def test_parses_ipv4_addresses():
    packet = parse_ipv4(make_ipv4_packet())

    assert packet.src_ip == "192.168.1.10"
    assert packet.dst_ip == "192.168.1.20"


def test_parses_ipv4_metadata():
    packet = parse_ipv4(make_ipv4_packet())

    assert packet.ttl == 64
    assert packet.protocol == 17
    assert packet.identification == 1234
    assert packet.total_length == 20
    assert packet.header_length == 20


def test_parses_dont_fragment_flag():
    packet = parse_ipv4(make_ipv4_packet(flags_offset=0x4000))

    assert packet.dont_fragment is True
    assert packet.more_fragments is False


def test_parses_more_fragments_flag():
    packet = parse_ipv4(make_ipv4_packet(flags_offset=0x2000))

    assert packet.more_fragments is True
    assert packet.fragment_offset == 0


def test_parses_fragment_offset():
    packet = parse_ipv4(make_ipv4_packet(flags_offset=3))

    assert packet.fragment_offset == 3


def test_extracts_payload():
    payload = b"\x01\x02\x03\x04"

    packet = parse_ipv4(make_ipv4_packet(payload))

    assert packet.payload == payload


def test_rejects_truncated_header():
    with pytest.raises(ValueError, match="Truncated IPv4 header"):
        parse_ipv4(b"\x45" * 10)


def test_rejects_invalid_version():
    raw = bytearray(make_ipv4_packet())
    raw[0] = 0x65

    with pytest.raises(ValueError, match="Invalid IPv4 version"):
        parse_ipv4(bytes(raw))


def test_rejects_invalid_header_length():
    raw = bytearray(make_ipv4_packet())
    raw[0] = 0x44

    with pytest.raises(ValueError, match="Invalid IPv4 header length"):
        parse_ipv4(bytes(raw))


def test_rejects_truncated_options():
    raw = bytearray(make_ipv4_packet())
    raw[0] = 0x46

    with pytest.raises(ValueError, match="Truncated IPv4 options"):
        parse_ipv4(bytes(raw))


def test_rejects_total_length_below_header():
    raw = bytearray(make_ipv4_packet())
    raw[2:4] = struct.pack("!H", 10)

    with pytest.raises(ValueError, match="smaller than its header"):
        parse_ipv4(bytes(raw))

def test_rejects_truncated_packet():
    raw = make_ipv4_packet(payload=b"\x01\x02")
    raw = raw[:-1]

    with pytest.raises(ValueError, match="Truncated IPv4 packet"):
        parse_ipv4(raw)


def test_parses_ipv4_options():
    options = b"\x01\x01\x01\x01"

    raw = bytearray(make_ipv4_packet(options))
    raw[0] = 0x46
    raw[2:4] = struct.pack("!H", 24)

    packet = parse_ipv4(bytes(raw))

    assert packet.header_length == 24
    assert packet.options == options