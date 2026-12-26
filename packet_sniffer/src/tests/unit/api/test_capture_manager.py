"""Tests for the background packet capture manager."""

from threading import Event
from time import sleep

import pytest

from packet_sniffer.api import capture_manager


def make_fake_capture(monkeypatch):
    """Install a controlled fake capture engine."""

    started = Event()

    def fake_frames(index=None, stop_event=None):
        started.set()

        while not stop_event.is_set():
            stop_event.wait(0.01)

            if not stop_event.is_set():
                yield b"\x01\x02\x03\x04"

    class FakeSniffer:
        def __init__(self, source, show_all=False, on_event=None):
            self.source = source
            self.show_all = show_all
            self.on_event = on_event
            self.count = 0

        def run(self):
            for _ in self.source:
                self.count += 1

    monkeypatch.setattr(capture_manager, "frames", fake_frames)
    monkeypatch.setattr(capture_manager, "Sniffer", FakeSniffer)

    return started


def test_capture_manager_starts_background_capture(monkeypatch):
    started = make_fake_capture(monkeypatch)

    manager = capture_manager.CaptureManager()

    result = manager.start(index=5)

    assert result["state"] == "running"
    assert started.wait(timeout=2)

    manager.stop()

    assert manager.status()["state"] == "stopped"


def test_capture_manager_stops_capture(monkeypatch):
    started = make_fake_capture(monkeypatch)

    manager = capture_manager.CaptureManager()

    manager.start(index=5)

    assert started.wait(timeout=2)

    result = manager.stop()

    assert result["state"] == "stopped"
    assert result["running"] is False


def test_capture_manager_prevents_duplicate_capture(monkeypatch):
    started = make_fake_capture(monkeypatch)

    manager = capture_manager.CaptureManager()

    manager.start(index=5)

    assert started.wait(timeout=2)

    with pytest.raises(RuntimeError, match="already running"):
        manager.start(index=5)

    manager.stop()


def test_capture_manager_records_worker_errors(monkeypatch):
    def failing_frames(index=None, stop_event=None):
        raise OSError("Simulated capture failure")
        yield b""

    class FakeSniffer:
        def __init__(self, source, show_all=False, on_event=None):
            self.source = source
            self.count = 0

        def run(self):
            for _ in self.source:
                self.count += 1

    monkeypatch.setattr(capture_manager, "frames", failing_frames)
    monkeypatch.setattr(capture_manager, "Sniffer", FakeSniffer)

    manager = capture_manager.CaptureManager()

    manager.start(index=5)

    deadline = __import__("time").monotonic() + 2

    while manager.status()["state"] == "running":
        if __import__("time").monotonic() >= deadline:
            pytest.fail("Capture worker did not finish.")

        sleep(0.01)

    result = manager.status()

    assert result["state"] == "error"
    assert result["error"] == "Simulated capture failure"
    assert result["running"] is False