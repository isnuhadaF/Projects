
import struct

import pytest

from packet_sniffer.protocols.icmpv6 import parse_icmpv6


def make_icmpv6_message(message_type=128, code=0, payload=b""):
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
    packet = parse_icmpv6(make_icmpv6_message())

    assert packet.type == 128
    assert packet.code == 0
    assert packet.identifier == 1234
    assert packet.sequence == 5


def test_parses_echo_reply():
    packet = parse_icmpv6(
        make_icmpv6_message(message_type=129)
    )

    assert packet.type == 129
    assert packet.identifier == 1234
    assert packet.sequence == 5


def test_parses_checksum():
    packet = parse_icmpv6(make_icmpv6_message())

    assert packet.checksum == 4321


def test_extracts_echo_payload():
    payload = b"\x01\x02\x03"

    packet = parse_icmpv6(
        make_icmpv6_message(payload=payload)
    )

    assert packet.payload == payload


def test_non_echo_message_has_no_identifier():
    packet = parse_icmpv6(
        make_icmpv6_message(message_type=1)
    )

    assert packet.identifier is None
    assert packet.sequence is None


def test_preserves_non_echo_message_body():
    body = b"\x00\x00\x00\x00\x01\x02"

    message = struct.pack(
        "!BBH",
        1,
        0,
        4321,
    ) + body

    packet = parse_icmpv6(message)

    assert packet.payload == body


def test_rejects_truncated_common_header():
    with pytest.raises(
        ValueError,
        match="Truncated ICMPv6 header",
    ):
        parse_icmpv6(b"\x00" * 3)


def test_rejects_truncated_echo_header():
    message = struct.pack(
        "!BBH",
        128,
        0,
        4321,
    ) + b"\x00" * 3

    with pytest.raises(
        ValueError,
        match="Truncated ICMPv6 echo header",
    ):
        parse_icmpv6(message)