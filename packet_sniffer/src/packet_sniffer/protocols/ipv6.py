"""Parses and validates IPv6 packet headers."""

import ipaddress
import struct
from dataclasses import dataclass


IPV6_HEADER = struct.Struct("!IHBB16s16s")

IPV6_HEADER_LENGTH = 40
IPV6_VERSION = 6


@dataclass(frozen=True, slots=True)
class IPv6Packet:
    """Structured representation of an IPv6 packet."""

    src_ip: str
    dst_ip: str
    traffic_class: int
    flow_label: int
    payload_length: int
    next_header: int
    hop_limit: int
    payload: bytes


def parse_ipv6(data: bytes) -> IPv6Packet:
    """Extract and validate an IPv6 base header."""

    if len(data) < IPV6_HEADER_LENGTH:
        raise ValueError("Truncated IPv6 header.")

    (
        version_class_flow,
        payload_length,
        next_header,
        hop_limit,
        src,
        dst,
    ) = IPV6_HEADER.unpack_from(data)

    version = version_class_flow >> 28

    if version != IPV6_VERSION:
        raise ValueError("Invalid IPv6 version.")

    if payload_length > len(data) - IPV6_HEADER_LENGTH:
        raise ValueError("Truncated IPv6 payload.")

    traffic_class = (version_class_flow >> 20) & 0xFF
    flow_label = version_class_flow & 0xFFFFF

    payload = data[
        IPV6_HEADER_LENGTH:IPV6_HEADER_LENGTH + payload_length
    ]

    return IPv6Packet(
        src_ip=str(ipaddress.IPv6Address(src)),
        dst_ip=str(ipaddress.IPv6Address(dst)),
        traffic_class=traffic_class,
        flow_label=flow_label,
        payload_length=payload_length,
        next_header=next_header,
        hop_limit=hop_limit,
        payload=payload,
    )