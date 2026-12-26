"""Parses and validates ICMP messages."""

import struct
from dataclasses import dataclass


ICMP_HEADER = struct.Struct("!BBHHH")

ICMP_HEADER_LENGTH = 8

ICMP_ECHO_REPLY = 0
ICMP_ECHO_REQUEST = 8


@dataclass(frozen=True, slots=True)
class ICMPPacket:
    """Structured representation of an ICMP message."""

    type: int
    code: int
    checksum: int
    identifier: int | None
    sequence: int | None
    payload: bytes


def parse_icmp(data: bytes) -> ICMPPacket:
    """Extract and validate an ICMP header."""

    if len(data) < ICMP_HEADER_LENGTH:
        raise ValueError("Truncated ICMP header.")

    message_type, code, checksum, identifier, sequence = (
        ICMP_HEADER.unpack_from(data)
    )

    if message_type in (ICMP_ECHO_REQUEST, ICMP_ECHO_REPLY):
        parsed_identifier = identifier
        parsed_sequence = sequence
    else:
        parsed_identifier = None
        parsed_sequence = None

    return ICMPPacket(
        type=message_type,
        code=code,
        checksum=checksum,
        identifier=parsed_identifier,
        sequence=parsed_sequence,
        payload=data[ICMP_HEADER_LENGTH:],
    )