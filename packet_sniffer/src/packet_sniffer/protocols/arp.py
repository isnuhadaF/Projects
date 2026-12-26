"""Parses Ethernet/IPv4 Address Resolution Protocol packets."""

import socket
from dataclasses import dataclass


ARP_HEADER_LENGTH = 28

ETHERNET_HARDWARE_TYPE = 1
IPV4_PROTOCOL_TYPE = 0x0800


@dataclass(frozen=True, slots=True)
class ARPPacket:
    """Structured representation of an Ethernet/IPv4 ARP packet."""

    operation: int
    sender_mac: str
    sender_ip: str
    target_mac: str
    target_ip: str


def parse_arp(data: bytes) -> ARPPacket:
    """Extract and validate an Ethernet/IPv4 ARP packet."""

    if len(data) < ARP_HEADER_LENGTH:
        raise ValueError("Truncated ARP header.")

    hardware_type = int.from_bytes(data[0:2], "big")
    protocol_type = int.from_bytes(data[2:4], "big")
    hardware_length = data[4]
    protocol_length = data[5]
    operation = int.from_bytes(data[6:8], "big")

    if (
        hardware_type != ETHERNET_HARDWARE_TYPE
        or protocol_type != IPV4_PROTOCOL_TYPE
        or hardware_length != 6
        or protocol_length != 4
    ):
        raise ValueError("Unsupported ARP address format.")

    sender_mac = data[8:14]
    sender_ip = data[14:18]
    target_mac = data[18:24]
    target_ip = data[24:28]

    return ARPPacket(
        operation=operation,
        sender_mac=sender_mac.hex(":"),
        sender_ip=socket.inet_ntoa(sender_ip),
        target_mac=target_mac.hex(":"),
        target_ip=socket.inet_ntoa(target_ip),
    )