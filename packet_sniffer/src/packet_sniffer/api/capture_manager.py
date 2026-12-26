"""Manages packet capture lifecycle in a background thread."""

from threading import Event, Lock, Thread
from typing import Any, Callable

from packet_sniffer.capture.capture import frames
from packet_sniffer.core.sniffer import Sniffer


class CaptureManager:
    """Start, stop and monitor a packet capture session."""

    def __init__(
        self,
        on_event: Callable[[dict[str, Any]], None] | None = None,
    ):
        self.on_event = on_event

        self.stop_event: Event | None = None
        self.thread: Thread | None = None

        self.state = "stopped"
        self.error: str | None = None
        self.packet_count = 0

        self.lock = Lock()

    def _status_unlocked(self) -> dict[str, Any]:
        """Build a status snapshot while the lock is held."""

        return {
            "state": self.state,
            "running": (
                self.thread is not None
                and self.thread.is_alive()
            ),
            "packet_count": self.packet_count,
            "error": self.error,
        }

    def status(self) -> dict[str, Any]:
        """Return the current capture state."""

        with self.lock:
            return self._status_unlocked()

    def start(
        self,
        index: int | None = None,
        show_all: bool = False,
    ) -> dict[str, Any]:
        """Start packet capture in a background thread."""

        with self.lock:
            if self.thread is not None and self.thread.is_alive():
                raise RuntimeError("Packet capture is already running.")

            self.stop_event = Event()
            self.error = None
            self.packet_count = 0
            self.state = "running"

            self.thread = Thread(
                target=self._run,
                args=(index, show_all, self.stop_event),
                daemon=True,
                name="packet-capture",
            )

            try:
                self.thread.start()
            except Exception as error:
                self.state = "error"
                self.error = str(error)
                raise

            return self._status_unlocked()

    def _run(
        self,
        index: int | None,
        show_all: bool,
        stop_event: Event,
    ) -> None:
        """Run the capture engine inside the background thread."""

        try:
            source = frames(
                index=index,
                stop_event=stop_event,
            )

            sniffer = Sniffer(
                source=source,
                show_all=show_all,
                on_event=self.on_event,
            )

            sniffer.run()

            with self.lock:
                self.packet_count = sniffer.count

        except Exception as error:
            with self.lock:
                self.error = str(error)
                self.state = "error"

        finally:
            with self.lock:
                if self.state != "error":
                    self.state = "stopped"

    def stop(self, timeout: float = 5.0) -> dict[str, Any]:
        """Request capture termination and wait for the worker."""

        with self.lock:
            thread = self.thread
            stop_event = self.stop_event

            if thread is None or not thread.is_alive():
                return self._status_unlocked()

            self.state = "stopping"

            if stop_event is not None:
                stop_event.set()

        thread.join(timeout=timeout)

        with self.lock:
            if thread.is_alive():
                self.state = "stopping"
            elif self.state != "error":
                self.state = "stopped"

            return self._status_unlocked()