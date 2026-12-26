"""Parses and validates IPv4 packet headers."""

import socket
import struct
from dataclasses import dataclass


IPV4_HEADER = struct.Struct("!BBHHHBBH4s4s")

MIN_HEADER_LENGTH = 20
MAX_HEADER_LENGTH = 60

MORE_FRAGMENTS = 0x2000
DONT_FRAGMENT = 0x4000
FRAGMENT_OFFSET_MASK = 0x1FFF


@dataclass(frozen=True, slots=True)
class IPv4Packet:
    """Structured representation of an IPv4 packet."""

    src_ip: str
    dst_ip: str
    ttl: int
    protocol: int
    identification: int
    total_length: int
    header_length: int
    checksum: int
    dont_fragment: bool
    more_fragments: bool
    fragment_offset: int
    options: bytes
    payload: bytes


def parse_ipv4(data: bytes) -> IPv4Packet:
    """Extract and validate an IPv4 header."""

    if len(data) < MIN_HEADER_LENGTH:
        raise ValueError("Truncated IPv4 header.")

    (
        version_ihl,
        _tos,
        total_length,
        identification,
        flags_offset,
        ttl,
        protocol,
        checksum,
        src,
        dst,
    ) = IPV4_HEADER.unpack_from(data)

    version = version_ihl >> 4
    header_length = (version_ihl & 0x0F) * 4

    if version != 4:
        raise ValueError("Invalid IPv4 version.")

    if not MIN_HEADER_LENGTH <= header_length <= MAX_HEADER_LENGTH:
        raise ValueError("Invalid IPv4 header length.")

    if header_length > len(data):
        raise ValueError("Truncated IPv4 options.")

    if total_length < header_length:
        raise ValueError("IPv4 total length is smaller than its header.")

    if total_length > len(data):
        raise ValueError("Truncated IPv4 packet.")

    fragment_offset = flags_offset & FRAGMENT_OFFSET_MASK

    return IPv4Packet(
        src_ip=socket.inet_ntoa(src),
        dst_ip=socket.inet_ntoa(dst),
        ttl=ttl,
        protocol=protocol,
        identification=identification,
        total_length=total_length,
        header_length=header_length,
        checksum=checksum,
        dont_fragment=bool(flags_offset & DONT_FRAGMENT),
        more_fragments=bool(flags_offset & MORE_FRAGMENTS),
        fragment_offset=fragment_offset,
        options=data[MIN_HEADER_LENGTH:header_length],
        payload=data[header_length:total_length],
    )