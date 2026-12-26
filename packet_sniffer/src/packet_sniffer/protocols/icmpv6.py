
"""Parses and validates ICMPv6 messages."""

import struct
from dataclasses import dataclass


ICMPV6_HEADER = struct.Struct("!BBH")

ICMPV6_HEADER_LENGTH = 4
ICMPV6_ECHO_HEADER_LENGTH = 8

ICMPV6_ECHO_REQUEST = 128
ICMPV6_ECHO_REPLY = 129


@dataclass(frozen=True, slots=True)
class ICMPv6Packet:
    """Structured representation of an ICMPv6 message."""

    type: int
    code: int
    checksum: int
    identifier: int | None
    sequence: int | None
    payload: bytes


def parse_icmpv6(data: bytes) -> ICMPv6Packet:
    """Extract and validate an ICMPv6 message."""

    if len(data) < ICMPV6_HEADER_LENGTH:
        raise ValueError("Truncated ICMPv6 header.")

    message_type, code, checksum = (
        ICMPV6_HEADER.unpack_from(data)
    )

    if message_type in (
        ICMPV6_ECHO_REQUEST,
        ICMPV6_ECHO_REPLY,
    ):
        if len(data) < ICMPV6_ECHO_HEADER_LENGTH:
            raise ValueError("Truncated ICMPv6 echo header.")

        identifier, sequence = struct.unpack_from(
            "!HH", data, 4
        )

        payload = data[ICMPV6_ECHO_HEADER_LENGTH:]

    else:
        identifier = None
        sequence = None
        payload = data[ICMPV6_HEADER_LENGTH:]

    return ICMPv6Packet(
        type=message_type,
        code=code,
        checksum=checksum,
        identifier=identifier,
        sequence=sequence,
        payload=payload,
    )
