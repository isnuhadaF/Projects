"""Shared contract for platform-specific packet capture."""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from threading import Event


class CaptureInterface(ABC):
    """Base contract for packet capture backends."""

    @abstractmethod
    def frames(self, stop_event: Event | None = None) -> Iterator[bytes]:
        """Yield captured Ethernet frames until capture is stopped."""

        raise NotImplementedError