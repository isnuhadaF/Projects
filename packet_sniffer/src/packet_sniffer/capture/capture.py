"""Selects the platform-specific packet capture backend."""

import platform
from collections.abc import Iterator
from threading import Event

from scapy.all import conf

def frames(
    index: int | None = None,
    stop_event: Event | None = None,
    ) -> Iterator[bytes]:
    """Yield raw Ethernet frames using the appropriate OS backend."""

    system = platform.system()

    if system == "Windows":
        from packet_sniffer.capture.windows import WindowsCapture

        backend = WindowsCapture(index=index, config=conf)

    elif system == "Linux":
        from packet_sniffer.capture.linux import LinuxCapture

        backend = LinuxCapture(index=index, config=conf)

    elif system == "Darwin":
        raise NotImplementedError(
            "macOS capture backend has not been implemented yet."
        )

    else:
        raise OSError(f"Unsupported operating system: {system}")

    if stop_event is None:
        yield from backend.frames()
    else:
        yield from backend.frames(stop_event=stop_event)