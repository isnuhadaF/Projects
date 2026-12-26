from packet_sniffer.core.sniffer import Sniffer


def test_sniffer_processes_packets_and_reports_alerts(capsys):
    source = [b"\x00", b"\x00"]

    sniffer = Sniffer(source)
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 2
    assert output.count("[ALERT] malformed packet") == 2
    assert "Stopped after 2 packets." in output

def test_sniffer_verbose_mode_displays_packet_summaries(capsys):
    source = [b"\x00"]

    sniffer = Sniffer(source, show_all=True)
    sniffer.run()

    output = capsys.readouterr().out

    assert "MALFORMED" in output
    assert "[ALERT] malformed packet" in output
    assert sniffer.count == 1

def test_sniffer_normal_mode_suppresses_non_alert_packets(capsys):
    source = [b"\x00"]

    sniffer = Sniffer(source, show_all=False)
    sniffer.run()

    output = capsys.readouterr().out

    assert "MALFORMED" not in output
    assert "[ALERT]" in output
    assert sniffer.count == 1

def test_sniffer_silences_normal_packets_in_default_mode(capsys):
    ordinary_frame = b"\x00" * 12 + b"\x12\x34"

    sniffer = Sniffer([ordinary_frame])
    sniffer.run()

    output = capsys.readouterr().out

    assert "[ALERT]" not in output
    assert "OTHER" not in output
    assert "Stopped after 1 packets." in output
    assert sniffer.count == 1

import pytest

def test_sniffer_propagates_source_errors_and_still_stops(capsys):
    def broken_source():
        yield b"\x00"
        raise RuntimeError("capture source failed")

    sniffer = Sniffer(broken_source())

    with pytest.raises(RuntimeError, match="capture source failed"):
        sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 1
    assert "Stopped after 1 packets." in output

def test_sniffer_handles_keyboard_interrupt_gracefully(capsys):
    def interrupted_source():
        yield b"\x00"
        raise KeyboardInterrupt

    sniffer = Sniffer(interrupted_source())
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 1
    assert "Stopped after 1 packets." in output

def test_sniffer_handles_empty_source(capsys):
    sniffer = Sniffer([])
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 0
    assert "[ALERT]" not in output
    assert "Stopped after 0 packets." in output

import struct


def make_tcp_frame(dst_port):
    eth = (
        b"\xaa\xbb\xcc\xdd\xee\xff"
        b"\x11\x22\x33\x44\x55\x66"
        + struct.pack("!H", 0x0800)
    )

    tcp = struct.pack(
        "!HHLLBBHHH",
        50000,
        dst_port,
        0,
        0,
        5 << 4,
        0x02,
        8192,
        0,
        0,
    )

    ip = struct.pack(
        "!BBHHHBBH4s4s",
        0x45,
        0,
        20 + len(tcp),
        1,
        0,
        64,
        6,
        0,
        b"\xc0\xa8\x01\x0a",
        b"\xc0\xa8\x01\x14",
    )

    return eth + ip + tcp


def test_sniffer_preserves_detector_state_between_packets(capsys):
    source = [make_tcp_frame(port) for port in range(1, 22)]

    sniffer = Sniffer(source)
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 21
    assert output.count("[ALERT]") == 1
    assert "21 ports" in output
    assert "possible scan" in output

def test_sniffer_counts_only_packets_received_before_interruption(capsys):
    def interrupted_source():
        yield make_tcp_frame(80)
        yield make_tcp_frame(443)
        raise KeyboardInterrupt

    sniffer = Sniffer(interrupted_source())
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 2
    assert "Stopped after 2 packets." in output

def test_sniffer_continues_processing_after_alert(capsys):
    source = [
        *[make_tcp_frame(port) for port in range(1, 22)],
        b"\x00" * 12 + b"\x12\x34",
    ]

    sniffer = Sniffer(source)
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 22
    assert output.count("[ALERT]") == 1
    assert "Stopped after 22 packets." in output

def test_sniffer_reports_multiple_independent_alerts(capsys):
    source = [
        *[
            make_tcp_frame(port)
            for port in range(1, 22)
        ],
        *[
            make_tcp_frame(port)
            for port in range(1, 22)
        ],
    ]

    # Give the second scan a different source IP.
    frames = []
    for index, frame in enumerate(source):
        if index >= 21:
            frame = frame[:26] + b"\xc0\xa8\x01\x0b" + frame[30:]
        frames.append(frame)

    sniffer = Sniffer(frames)
    sniffer.run()

    output = capsys.readouterr().out

    assert "192.168.1.10" in output
    assert "192.168.1.11" in output
    assert sniffer.count == 42
    assert output.count("[ALERT]") == 2
    assert "Stopped after 42 packets." in output

def test_sniffer_continues_after_malformed_ipv4_frame(capsys):
    import struct

    ethernet = (
        b"\xaa\xbb\xcc\xdd\xee\xff"
        b"\x11\x22\x33\x44\x55\x66"
        + struct.pack("!H", 0x0800)
    )

    ipv4_header = struct.pack(
        "!BBHHHBBH4s4s",
        0x45, 0, 65_535, 1, 0, 64, 6, 0,
        b"\xc0\xa8\x01\x0a",
        b"\xc0\xa8\x01\x14",
    )

    malformed_frame = ethernet + ipv4_header
    valid_frame = b"\x00" * 12 + b"\x12\x34"

    sniffer = Sniffer(
        [malformed_frame, valid_frame],
        show_all=True,
    )
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 2
    assert "MALFORMED" in output
    assert "OTHER" in output
    assert "Stopped after 2 packets." in output

def test_sniffer_handles_empty_frame(capsys):
    sniffer = Sniffer([b""], show_all=True)

    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 1
    assert "MALFORMED" in output
    assert "Stopped after 1 packets." in output

def test_sniffer_closes_source_after_processing(capsys):
    class ClosableSource:
        def __init__(self):
            self.closed = False

        def __iter__(self):
            yield b"\x00"

        def close(self):
            self.closed = True

    source = ClosableSource()
    sniffer = Sniffer(source)

    sniffer.run()

    assert source.closed is True

def test_sniffer_closes_source_after_error(capsys):
    class ClosableSource:
        def __init__(self):
            self.closed = False

        def __iter__(self):
            yield b"\x00"
            raise RuntimeError("capture failure")

        def close(self):
            self.closed = True

    source = ClosableSource()
    sniffer = Sniffer(source)

    with pytest.raises(RuntimeError, match="capture failure"):
        sniffer.run()

    assert source.closed is True

def test_sniffer_closes_source_after_keyboard_interrupt(capsys):
    class ClosableSource:
        def __init__(self):
            self.closed = False

        def __iter__(self):
            yield b"\x00"
            raise KeyboardInterrupt

        def close(self):
            self.closed = True

    source = ClosableSource()
    sniffer = Sniffer(source)

    sniffer.run()

    assert source.closed is True

def test_sniffer_preserves_source_error_if_close_fails():
    class FaultySource:
        def __iter__(self):
            yield b"\x00"
            raise RuntimeError("original capture failure")

        def close(self):
            raise OSError("cleanup failure")

    sniffer = Sniffer(FaultySource())

    with pytest.raises(
        RuntimeError,
        match="original capture failure",
    ):
        sniffer.run()

def test_sniffer_reports_cleanup_error(capsys):
    class FaultySource:
        def __iter__(self):
            yield b"\x00"

        def close(self):
            raise OSError("cleanup failure")

    sniffer = Sniffer(FaultySource())
    sniffer.run()

    output = capsys.readouterr().out

    assert "[CLEANUP ERROR] cleanup failure" in output
    assert "Stopped after 1 packets." in output