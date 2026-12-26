"""Runs the loop: bytes in, Packet, Detector, output."""

import time

from packet_sniffer.detection.detector import Detector
from packet_sniffer.core.packet import Packet

class Sniffer:
    def __init__(self, source, show_all: bool = False):
        # "source" is anything that yields bytes: live capture or a test list.
        self.source = source
        self.show_all = show_all
        self.detector = Detector()
        self.count = 0

    def run(self) -> None:
        try:
            try:
                for raw in self.source:
                    self.count += 1
                    packet = Packet(raw)

                    alerts = self.detector.inspect(packet, time.monotonic())

                    if self.show_all:
                        print(packet.summary())

                    for alert in alerts:
                        print(f"[ALERT] {alert}")

            except KeyboardInterrupt:
                pass  # Ctrl+C is the normal way to stop

        finally:
            try:
                close = getattr(self.source, "close", None)

                if callable(close):
                    close()

            except Exception as error:
                print(f"[CLEANUP ERROR] {error}")

            finally:
                print(f"Stopped after {self.count} packets.")