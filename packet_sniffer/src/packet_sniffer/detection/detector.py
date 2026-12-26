"""Remembers past packets and reports suspicious patterns."""

from collections import OrderedDict  # a dict that knows which entry is oldest

PORT_LIMIT = 20      # more distinct ports than this looks like a scan
WINDOW = 10.0        # ...if they are all hit within this many seconds
MAX_HOSTS = 4096     # memory cap, so fake addresses can't exhaust RAM
SYN, ACK = 0x02, 0x10  # TCP flag bits


class Detector:
    def __init__(self):
        self._ports = OrderedDict()  # source IP -> {port: last time seen}
        self._macs = OrderedDict()   # IP -> MAC it last claimed

    def inspect(self, packet, now: float) -> list:
        """Return alert messages. "now" is passed in so tests control time."""
        if packet.malformed:
            return ["malformed packet"]
        if packet.kind == "ARP":
            return self._check_arp(packet)
        # SYN without ACK = someone trying to open a connection.
        if packet.kind == "TCP" and packet.tcp_flags & (SYN | ACK) == SYN:
            return self._check_scan(packet, now)
        return []

    def _check_arp(self, packet) -> list:
        ip, mac = packet.arp_ip, packet.arp_mac
        # 0.0.0.0 is a device checking for address clashes, not a claim.
        if ip == "0.0.0.0":
            return []
        old = self._macs.get(ip)
        self._remember(self._macs, ip, mac)
        if old and old != mac:
            return [f"{ip} moved from {old} to {mac} (possible ARP spoofing)"]
        return []

    def _check_scan(self, packet, now: float) -> list:
        seen = self._ports.get(packet.src_ip, {})
        # Forget ports older than the window, then add this one.
        seen = {port: t for port, t in seen.items() if now - t <= WINDOW}
        seen[packet.dst_port] = now
        alerts = []
        if len(seen) > PORT_LIMIT:
            alerts.append(f"{packet.src_ip} tried {len(seen)} ports (possible scan)")
            seen = {}  # start over, so one scan doesn't alert on every packet
        self._remember(self._ports, packet.src_ip, seen)
        return alerts

    @staticmethod
    def _remember(table: OrderedDict, key, value) -> None:
        table[key] = value
        table.move_to_end(key)          # mark as most recently used
        if len(table) > MAX_HOSTS:
            table.popitem(last=False)   # drop the least recently used