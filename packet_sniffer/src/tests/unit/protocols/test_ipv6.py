import ipaddress
import struct

import pytest

from packet_sniffer.protocols.ipv6 import parse_ipv6


def make_ipv6_packet(payload=b"", next_header=17):
    version_class_flow = (6 << 28) | (0x2A << 20) | 0x12345

    return struct.pack(
        "!IHBB16s16s",
        version_class_flow,
        len(payload),
        next_header,
        64,
        ipaddress.IPv6Address("2001:db8::1").packed,
        ipaddress.IPv6Address("2001:db8::2").packed,
    ) + payload


def test_parses_ipv6_addresses():
    packet = parse_ipv6(make_ipv6_packet())

    assert packet.src_ip == "2001:db8::1"
    assert packet.dst_ip == "2001:db8::2"


def test_parses_version_metadata():
    packet = parse_ipv6(make_ipv6_packet())

    assert packet.traffic_class == 0x2A
    assert packet.flow_label == 0x12345


def test_parses_payload_length():
    packet = parse_ipv6(make_ipv6_packet(payload=b"\x01\x02"))

    assert packet.payload_length == 2


def test_parses_next_header_and_hop_limit():
    packet = parse_ipv6(make_ipv6_packet())

    assert packet.next_header == 17
    assert packet.hop_limit == 64


def test_extracts_payload():
    payload = b"\x01\x02\x03"

    packet = parse_ipv6(make_ipv6_packet(payload=payload))

    assert packet.payload == payload


def test_rejects_truncated_header():
    with pytest.raises(ValueError, match="Truncated IPv6 header"):
        parse_ipv6(b"\x00" * 20)


def test_rejects_invalid_version():
    raw = bytearray(make_ipv6_packet())
    raw[0] = 0x40

    with pytest.raises(ValueError, match="Invalid IPv6 version"):
        parse_ipv6(bytes(raw))


def test_rejects_truncated_payload():
    raw = bytearray(make_ipv6_packet(payload=b"\x01\x02"))
    raw[4:6] = struct.pack("!H", 5)

    with pytest.raises(ValueError, match="Truncated IPv6 payload"):
        parse_ipv6(bytes(raw))


def test_ignores_bytes_after_declared_payload():
    raw = make_ipv6_packet(payload=b"\x01\x02") + b"\xFF\xFF"

    packet = parse_ipv6(raw)

    assert packet.payload == b"\x01\x02"