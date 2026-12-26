"""Parses Ethernet frames into structured header information."""

from dataclasses import dataclass


ETHERNET_HEADER_LENGTH = 14


@dataclass(frozen=True, slots=True)
class EthernetFrame:
    """Structured representation of an Ethernet frame."""

    dst_mac: str
    src_mac: str
    ethertype: int
    payload: bytes


def parse_ethernet(raw: bytes) -> EthernetFrame:
    """Extract and validate an Ethernet header."""

    if len(raw) < ETHERNET_HEADER_LENGTH:
        raise ValueError("Truncated Ethernet header.")

    dst = raw[0:6]
    src = raw[6:12]

    ethertype = int.from_bytes(raw[12:14], byteorder="big")

    return EthernetFrame(
        dst_mac=dst.hex(":"),
        src_mac=src.hex(":"),
        ethertype=ethertype,
        payload=raw[ETHERNET_HEADER_LENGTH:],
    )