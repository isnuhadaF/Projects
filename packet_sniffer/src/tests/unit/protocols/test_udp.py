import struct

import pytest

from packet_sniffer.protocols.udp import parse_udp


def make_udp_datagram(payload=b""):
    length = 8 + len(payload)

    return struct.pack(
        "!HHHH",
        53000,
        53,
        length,
        1234,
    ) + payload


def test_parses_ports():
    packet = parse_udp(make_udp_datagram())

    assert packet.src_port == 53000
    assert packet.dst_port == 53


def test_parses_length_and_checksum():
    packet = parse_udp(make_udp_datagram())

    assert packet.length == 8
    assert packet.checksum == 1234


def test_extracts_payload():
    payload = b"\x01\x02\x03\x04"

    packet = parse_udp(make_udp_datagram(payload))

    assert packet.payload == payload


def test_parses_empty_payload():
    packet = parse_udp(make_udp_datagram())

    assert packet.payload == b""


def test_rejects_truncated_header():
    with pytest.raises(ValueError, match="Truncated UDP header"):
        parse_udp(b"\x00" * 6)


def test_rejects_length_below_header():
    raw = bytearray(make_udp_datagram())
    raw[4:6] = struct.pack("!H", 7)

    with pytest.raises(ValueError, match="Invalid UDP length"):
        parse_udp(bytes(raw))


def test_rejects_truncated_datagram():
    raw = make_udp_datagram(payload=b"\x01\x02")
    raw = raw[:-1]

    with pytest.raises(ValueError, match="Truncated UDP datagram"):
        parse_udp(raw)


def test_ignores_bytes_after_declared_length():
    raw = make_udp_datagram(payload=b"\x01\x02")
    raw += b"\xFF\xFF"

    packet = parse_udp(raw)

    assert packet.payload == b"\x01\x02"