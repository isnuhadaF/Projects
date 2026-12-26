from unittest.mock import MagicMock

import pytest

from packet_sniffer.capture.windows import WindowsCapture


@pytest.fixture
def capture_setup():
    config = MagicMock()
    config.iface = "default-interface"
    config.ifaces.dev_from_index.return_value = "selected-interface"

    sock = MagicMock()
    config.L2listen.return_value = sock

    return config, sock


def test_windows_capture_uses_requested_interface(capture_setup):
    config, sock = capture_setup
    capture = WindowsCapture(index=5, config=config)

    generator = capture.frames()

    sock.recv_raw.return_value = (None, b"\x01\x02\x03", None)

    assert next(generator) == b"\x01\x02\x03"

    config.ifaces.dev_from_index.assert_called_once_with(5)
    config.L2listen.assert_called_once_with(iface="selected-interface")

    generator.close()
    sock.close.assert_called_once()


def test_windows_capture_uses_default_interface(capture_setup):
    config, sock = capture_setup
    capture = WindowsCapture(config=config)

    generator = capture.frames()

    sock.recv_raw.return_value = (None, b"\x01\x02", None)

    assert next(generator) == b"\x01\x02"

    config.L2listen.assert_called_once_with(iface="default-interface")

    generator.close()
    sock.close.assert_called_once()


def test_windows_capture_ignores_empty_reads(capture_setup):
    config, sock = capture_setup
    capture = WindowsCapture(config=config)

    sock.recv_raw.side_effect = [
        (None, None, None),
        (None, b"\x01\x02", None),
    ]

    generator = capture.frames()

    assert next(generator) == b"\x01\x02"
    assert sock.recv_raw.call_count == 2

    generator.close()
    sock.close.assert_called_once()


def test_windows_capture_closes_socket_when_generator_closes(capture_setup):
    config, sock = capture_setup
    capture = WindowsCapture(config=config)

    sock.recv_raw.return_value = (None, b"\x01\x02", None)

    generator = capture.frames()

    next(generator)
    generator.close()

    sock.close.assert_called_once()


def test_windows_capture_closes_socket_on_capture_error(capture_setup):
    config, sock = capture_setup
    capture = WindowsCapture(config=config)

    sock.recv_raw.side_effect = OSError("capture failure")

    generator = capture.frames()

    with pytest.raises(OSError, match="capture failure"):
        next(generator)

    sock.close.assert_called_once()

def test_windows_capture_closes_socket_when_adapter_disconnects(capture_setup):
    config, sock = capture_setup
    capture = WindowsCapture(config=config)

    sock.recv_raw.side_effect = OSError("network adapter disconnected")

    generator = capture.frames()

    with pytest.raises(OSError, match="network adapter disconnected"):
        next(generator)

    sock.close.assert_called_once()