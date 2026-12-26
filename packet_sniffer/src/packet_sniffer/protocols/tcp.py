"""Parses and validates TCP segments."""

import struct
from dataclasses import dataclass


TCP_HEADER = struct.Struct("!HHIIHHHH")

MIN_HEADER_LENGTH = 20
MAX_HEADER_LENGTH = 60


@dataclass(frozen=True, slots=True)
class TCPPacket:
    """Structured representation of a TCP segment."""

    src_port: int
    dst_port: int
    sequence: int
    acknowledgement: int
    header_length: int
    flags: int
    window: int
    checksum: int
    urgent_pointer: int
    options: bytes
    payload: bytes


def parse_tcp(data: bytes) -> TCPPacket:
    """Extract and validate a TCP header."""

    if len(data) < MIN_HEADER_LENGTH:
        raise ValueError("Truncated TCP header.")

    (
        src_port,
        dst_port,
        sequence,
        acknowledgement,
        offset_flags,
        window,
        checksum,
        urgent_pointer,
    ) = TCP_HEADER.unpack_from(data)

    header_length = ((offset_flags >> 12) & 0x0F) * 4

    if not MIN_HEADER_LENGTH <= header_length <= MAX_HEADER_LENGTH:
        raise ValueError("Invalid TCP header length.")

    if header_length > len(data):
        raise ValueError("Truncated TCP options.")

    flags = offset_flags & 0x01FF

    return TCPPacket(
        src_port=src_port,
        dst_port=dst_port,
        sequence=sequence,
        acknowledgement=acknowledgement,
        header_length=header_length,
        flags=flags,
        window=window,
        checksum=checksum,
        urgent_pointer=urgent_pointer,
        options=data[MIN_HEADER_LENGTH:header_length],
        payload=data[header_length:],
    )