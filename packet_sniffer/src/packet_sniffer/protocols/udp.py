"""Parses and validates UDP datagrams."""

import struct
from dataclasses import dataclass


UDP_HEADER = struct.Struct("!HHHH")

UDP_HEADER_LENGTH = 8


@dataclass(frozen=True, slots=True)
class UDPPacket:
    """Structured representation of a UDP datagram."""

    src_port: int
    dst_port: int
    length: int
    checksum: int
    payload: bytes


def parse_udp(data: bytes) -> UDPPacket:
    """Extract and validate a UDP header."""

    if len(data) < UDP_HEADER_LENGTH:
        raise ValueError("Truncated UDP header.")

    src_port, dst_port, length, checksum = UDP_HEADER.unpack_from(data)

    if length < UDP_HEADER_LENGTH:
        raise ValueError("Invalid UDP length.")

    if length > len(data):
        raise ValueError("Truncated UDP datagram.")

    return UDPPacket(
        src_port=src_port,
        dst_port=dst_port,
        length=length,
        checksum=checksum,
        payload=data[UDP_HEADER_LENGTH:length],
    )