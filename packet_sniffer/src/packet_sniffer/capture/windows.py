"""Windows packet capture using Scapy and Npcap."""

from collections.abc import Iterator
from threading import Event

from scapy.all import conf

from packet_sniffer.capture.interface import CaptureInterface


class WindowsCapture(CaptureInterface):
    """Receive Ethernet frames through a Windows network adapter."""

    def __init__(self, index: int | None = None, config=None):
        self.index = index
        self.config = config or conf

    def frames(self, stop_event: Event | None = None) -> Iterator[bytes]:
        """Yield raw Ethernet frames until capture is stopped."""

        iface = (
            self.config.iface
            if self.index is None
            else self.config.ifaces.dev_from_index(self.index)
        )

        sock = self.config.L2listen(iface=iface)

        try:
            while stop_event is None or not stop_event.is_set():
                _, raw, _ = sock.recv_raw(65535)

                if raw:
                    yield bytes(raw)

        finally:
            sock.close()