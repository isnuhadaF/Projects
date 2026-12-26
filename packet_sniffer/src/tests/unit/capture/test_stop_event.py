"""Tests for graceful capture termination using stop events."""

from threading import Event

import pytest

from packet_sniffer.capture.linux import LinuxCapture
from packet_sniffer.capture.windows import WindowsCapture


class FakeSocket:
    """Simulate a capture socket."""

    def __init__(self, stop_event=None):
        self.stop_event = stop_event
        self.closed = False
        self.recv_calls = 0

    def recv_raw(self, size):
        self.recv_calls += 1

        if self.stop_event is not None:
            self.stop_event.set()

        return None, b"\x01\x02\x03\x04", None

    def close(self):
        self.closed = True


class FakeConfig:
    """Provide a minimal Scapy configuration substitute."""

    iface = "test0"

    def __init__(self, sock):
        self.sock = sock

    def L2listen(self, iface=None):
        return self.sock


@pytest.mark.parametrize(
    "capture_class",
    [WindowsCapture, LinuxCapture],
)
def test_stop_event_stops_capture_and_closes_socket(capture_class):
    stop_event = Event()
    sock = FakeSocket(stop_event=stop_event)
    config = FakeConfig(sock)

    capture = capture_class(config=config)

    generator = capture.frames(stop_event=stop_event)

    assert next(generator) == b"\x01\x02\x03\x04"

    with pytest.raises(StopIteration):
        next(generator)

    assert stop_event.is_set()
    assert sock.closed
    assert sock.recv_calls == 1


@pytest.mark.parametrize(
    "capture_class",
    [WindowsCapture, LinuxCapture],
)
def test_pre_set_stop_event_prevents_packet_capture(capture_class):
    stop_event = Event()
    stop_event.set()

    sock = FakeSocket(stop_event=stop_event)
    config = FakeConfig(sock)

    capture = capture_class(config=config)

    generator = capture.frames(stop_event=stop_event)

    with pytest.raises(StopIteration):
        next(generator)

    assert sock.recv_calls == 0
    assert sock.closed