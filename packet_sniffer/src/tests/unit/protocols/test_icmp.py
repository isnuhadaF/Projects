import struct

import pytest

from packet_sniffer.protocols.icmp import parse_icmp


def make_icmp_message(message_type=8, code=0, payload=b""):
    identifier = 1234
    sequence = 5

    return struct.pack(
        "!BBHHH",
        message_type,
        code,
        4321,
        identifier,
        sequence,
    ) + payload


def test_parses_echo_request():
    packet = parse_icmp(make_icmp_message())

    assert packet.type == 8
    assert packet.code == 0
    assert packet.identifier == 1234
    assert packet.sequence == 5


def test_parses_echo_reply():
    packet = parse_icmp(make_icmp_message(message_type=0))

    assert packet.type == 0
    assert packet.identifier == 1234
    assert packet.sequence == 5


def test_parses_checksum():
    packet = parse_icmp(make_icmp_message())

    assert packet.checksum == 4321


def test_extracts_payload():
    payload = b"\x01\x02\x03"

    packet = parse_icmp(make_icmp_message(payload=payload))

    assert packet.payload == payload


def test_non_echo_message_has_no_identifier():
    packet = parse_icmp(make_icmp_message(message_type=3))

    assert packet.identifier is None
    assert packet.sequence is None


def test_rejects_truncated_header():
    with pytest.raises(ValueError, match="Truncated ICMP header"):
        parse_icmp(b"\x00" * 7)