"""Coordinates protocol parsing for one captured Ethernet frame."""

from packet_sniffer.protocols.ethernet import parse_ethernet
from packet_sniffer.protocols.arp import parse_arp
from packet_sniffer.protocols.ipv4 import parse_ipv4
from packet_sniffer.protocols.ipv6 import parse_ipv6
from packet_sniffer.protocols.ipv6_extensions import parse_ipv6_extensions
from packet_sniffer.protocols.tcp import parse_tcp
from packet_sniffer.protocols.udp import parse_udp
from packet_sniffer.protocols.icmp import parse_icmp
from packet_sniffer.protocols.icmpv6 import parse_icmpv6


ETHERTYPE_IPV4 = 0x0800
ETHERTYPE_ARP = 0x0806
ETHERTYPE_IPV6 = 0x86DD

IPPROTO_ICMP = 1
IPPROTO_TCP = 6
IPPROTO_UDP = 17
IPPROTO_ICMPV6 = 58


class Packet:
    """Structured representation of one captured Ethernet frame."""

    def __init__(self, raw: bytes):
        self.length = len(raw)
        self.kind = "OTHER"
        self.malformed = False

        self.src_mac = None
        self.dst_mac = None

        self.src_ip = None
        self.dst_ip = None

        self.src_port = None
        self.dst_port = None
        self.tcp_flags = None

        self.arp_ip = None
        self.arp_mac = None

        try:
            self._parse(raw)
        except ValueError:
            self.malformed = True

    def _parse(self, raw: bytes) -> None:
        """Identify and delegate parsing to the appropriate protocol."""

        ethernet = parse_ethernet(raw)

        self.src_mac = ethernet.src_mac
        self.dst_mac = ethernet.dst_mac

        if ethernet.ethertype == ETHERTYPE_ARP:
            self._parse_arp(ethernet.payload)

        elif ethernet.ethertype == ETHERTYPE_IPV4:
            self._parse_ipv4(ethernet.payload)

        elif ethernet.ethertype == ETHERTYPE_IPV6:
            self._parse_ipv6(ethernet.payload)

    def _parse_arp(self, data: bytes) -> None:
        arp = parse_arp(data)

        self.kind = "ARP"
        self.arp_ip = arp.sender_ip
        self.arp_mac = arp.sender_mac

    def _parse_ipv4(self, data: bytes) -> None:
        ipv4 = parse_ipv4(data)

        self.src_ip = ipv4.src_ip
        self.dst_ip = ipv4.dst_ip
        self.kind = "IPv4"

        if ipv4.more_fragments or ipv4.fragment_offset:
            return

        self._parse_transport(
            ipv4.protocol,
            ipv4.payload,
        )

    def _parse_ipv6(self, data: bytes) -> None:
        ipv6 = parse_ipv6(data)

        self.src_ip = ipv6.src_ip
        self.dst_ip = ipv6.dst_ip
        self.kind = "IPv6"

        extensions = parse_ipv6_extensions(
            ipv6.next_header,
            ipv6.payload,
        )

        # An incomplete fragment must not be interpreted
        # as a complete transport-layer segment.
        if (
            extensions.fragment_offset is not None
            and (
                extensions.fragment_offset > 0
                or extensions.more_fragments
            )
        ):
            return

        self._parse_transport(
            extensions.next_header,
            extensions.payload,
        )

    def _parse_transport(self, protocol: int, data: bytes) -> None:
        """Parse a supported transport-layer protocol."""

        if protocol == IPPROTO_TCP:
            tcp = parse_tcp(data)

            self.kind = "TCP"
            self.src_port = tcp.src_port
            self.dst_port = tcp.dst_port
            self.tcp_flags = tcp.flags

        elif protocol == IPPROTO_UDP:
            udp = parse_udp(data)

            self.kind = "UDP"
            self.src_port = udp.src_port
            self.dst_port = udp.dst_port



        elif protocol == IPPROTO_ICMP:

            parse_icmp(data)

            self.kind = "ICMP"


        elif protocol == IPPROTO_ICMPV6:

            parse_icmpv6(data)

            self.kind = "ICMPv6"

    def summary(self) -> str:
        """Return a header-only summary. Never expose payload contents."""

        if self.malformed:
            return (
                f"MALFORMED  {self.src_mac} -> "
                f"{self.dst_mac}  {self.length}B"
            )

        if self.kind == "ARP":
            return f"ARP   {self.arp_ip} is at {self.arp_mac}"

        if self.src_ip is None:
            return (
                f"{self.kind}  {self.src_mac} -> "
                f"{self.dst_mac}  {self.length}B"
            )

        src, dst = self.src_ip, self.dst_ip

        if self.src_port is not None:
            src = f"{src}:{self.src_port}"
            dst = f"{dst}:{self.dst_port}"

        return f"{self.kind:<5} {src} -> {dst}  {self.length}B"