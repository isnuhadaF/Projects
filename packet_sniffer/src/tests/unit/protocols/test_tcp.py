import struct

import pytest

from packet_sniffer.protocols.tcp import parse_tcp


def make_tcp_segment(payload=b"", flags=0x12, options=b""):
    header_length = 20 + len(options)

    offset_flags = ((header_length // 4) << 12) | flags

    header = struct.pack(
        "!HHIIHHHH",
        50000,
        443,
        1000,
        2000,
        offset_flags,
        8192,
        1234,
        0,
    )

    return header + options + payload


def test_parses_ports():
    packet = parse_tcp(make_tcp_segment())

    assert packet.src_port == 50000
    assert packet.dst_port == 443


def test_parses_sequence_and_acknowledgement():
    packet = parse_tcp(make_tcp_segment())

    assert packet.sequence == 1000
    assert packet.acknowledgement == 2000


def test_parses_flags():
    packet = parse_tcp(make_tcp_segment(flags=0x12))

    assert packet.flags == 0x12


def test_parses_window():
    packet = parse_tcp(make_tcp_segment())

    assert packet.window == 8192


def test_parses_checksum_and_urgent_pointer():
    packet = parse_tcp(make_tcp_segment())

    assert packet.checksum == 1234
    assert packet.urgent_pointer == 0


def test_extracts_payload():
    payload = b"\x01\x02\x03"

    packet = parse_tcp(make_tcp_segment(payload=payload))

    assert packet.payload == payload


def test_parses_tcp_options():
    options = b"\x01\x01\x01\x01"

    packet = parse_tcp(make_tcp_segment(options=options))

    assert packet.header_length == 24
    assert packet.options == options


def test_rejects_truncated_header():
    with pytest.raises(ValueError, match="Truncated TCP header"):
        parse_tcp(b"\x00" * 10)


def test_rejects_invalid_header_length():
    raw = bytearray(make_tcp_segment())
    raw[12] = 0x40

    with pytest.raises(ValueError, match="Invalid TCP header length"):
        parse_tcp(bytes(raw))


def test_rejects_truncated_options():
    raw = bytearray(make_tcp_segment())
    raw[12] = 0x60

    with pytest.raises(ValueError, match="Truncated TCP options"):
        parse_tcp(bytes(raw))