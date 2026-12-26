from unittest.mock import Mock
from scapy.all import conf
from packet_sniffer.capture import capture


def test_frames_uses_requested_interface(monkeypatch):
    fake_socket = Mock()
    fake_socket.recv_raw.side_effect = [
        (None, b"\x01\x02\x03", None),
        KeyboardInterrupt,
    ]

    selected_interface = object()
    requested_index = 5

    def fake_dev_from_index(index):
        assert index == requested_index
        return selected_interface

    fake_conf = Mock()
    fake_conf.ifaces.dev_from_index = fake_dev_from_index
    fake_conf.L2listen.return_value = fake_socket

    monkeypatch.setattr(
        "packet_sniffer.capture.capture.conf",
        fake_conf,
    )

    generator = capture.frames(requested_index)

    assert next(generator) == b"\x01\x02\x03"

    fake_conf.L2listen.assert_called_once_with(
        iface=selected_interface
    )

    generator.close()

    fake_socket.close.assert_called_once()

def test_frames_ignores_empty_reads(monkeypatch):
    fake_socket = Mock()
    fake_socket.recv_raw.side_effect = [
        (None, None, None),       # Timeout
        (None, b"\x01\x02", None),  # Actual frame
    ]

    fake_conf = Mock()
    fake_conf.iface = "test-interface"
    fake_conf.L2listen.return_value = fake_socket

    monkeypatch.setattr(
        "packet_sniffer.capture.capture.conf",
        fake_conf,
    )

    generator = capture.frames()

    assert next(generator) == b"\x01\x02"
    assert fake_socket.recv_raw.call_count == 2

    generator.close()
    fake_socket.close.assert_called_once()

import pytest


def test_frames_closes_socket_on_capture_error(monkeypatch):
    fake_socket = Mock()
    fake_socket.recv_raw.side_effect = OSError("capture failure")

    fake_conf = Mock()
    fake_conf.iface = "test-interface"
    fake_conf.L2listen.return_value = fake_socket

    monkeypatch.setattr(
        "packet_sniffer.capture.capture.conf",
        fake_conf,
    )

    generator = capture.frames()

    with pytest.raises(OSError, match="capture failure"):
        next(generator)

    fake_socket.close.assert_called_once()

def test_frames_rejects_unknown_interface(monkeypatch):
    fake_conf = Mock()

    def reject_index(index):
        raise ValueError(f"Unknown interface: {index}")

    fake_conf.ifaces.dev_from_index.side_effect = reject_index

    monkeypatch.setattr(
        "packet_sniffer.capture.capture.conf",
        fake_conf,
    )

    generator = capture.frames(999)

    with pytest.raises(ValueError, match="Unknown interface: 999"):
        next(generator)

def test_frames_uses_default_interface(monkeypatch):
    fake_socket = Mock()
    fake_socket.recv_raw.side_effect = [
        (None, b"\x01\x02", None),
    ]

    fake_conf = Mock()
    fake_conf.iface = "default-interface"
    fake_conf.L2listen.return_value = fake_socket

    monkeypatch.setattr(
        "packet_sniffer.capture.capture.conf",
        fake_conf,
    )

    generator = capture.frames()

    assert next(generator) == b"\x01\x02"

    fake_conf.L2listen.assert_called_once_with(
        iface="default-interface"
    )

    generator.close()
    fake_socket.close.assert_called_once()

def test_frames_selects_windows_backend(monkeypatch):
    monkeypatch.setattr(
        "packet_sniffer.capture.capture.platform.system",
        lambda: "Windows",
    )

    fake_backend = Mock()
    fake_backend.frames.return_value = iter([b"\x01\x02"])

    class FakeWindowsCapture:
        def __init__(self, index=None, config=None):
            self.index = index
            self.config = config

        def frames(self):
            return fake_backend.frames()

    monkeypatch.setattr(
        "packet_sniffer.capture.windows.WindowsCapture",
        FakeWindowsCapture,
    )

    generator = capture.frames(index=5)

    assert next(generator) == b"\x01\x02"
    assert fake_backend.frames.called

def test_frames_selects_linux_backend(monkeypatch):
    monkeypatch.setattr(
        "packet_sniffer.capture.capture.platform.system",
        lambda: "Linux",
    )

    fake_backend = Mock()
    fake_backend.frames.return_value = iter([b"\x03\x04"])

    class FakeLinuxCapture:
        def __init__(self, index=None, config=None):
            self.index = index
            self.config = config

        def frames(self):
            return fake_backend.frames()

    monkeypatch.setattr(
        "packet_sniffer.capture.linux.LinuxCapture",
        FakeLinuxCapture,
    )

    generator = capture.frames(index=2)

    assert next(generator) == b"\x03\x04"
    assert fake_backend.frames.called

def test_frames_rejects_unimplemented_macos(monkeypatch):
    monkeypatch.setattr(
        "packet_sniffer.capture.capture.platform.system",
        lambda: "Darwin",
    )

    generator = capture.frames()

    with pytest.raises(
        NotImplementedError,
        match="macOS capture backend has not been implemented yet",
    ):
        next(generator)

def test_frames_rejects_unsupported_os(monkeypatch):
    monkeypatch.setattr(
        "packet_sniffer.capture.capture.platform.system",
        lambda: "FreeBSD",
    )

    generator = capture.frames()

    with pytest.raises(
        OSError,
        match="Unsupported operating system: FreeBSD",
    ):
        next(generator)
