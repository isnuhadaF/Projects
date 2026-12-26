import time

from packet_sniffer.core.sniffer import Sniffer
from types import SimpleNamespace

from packet_sniffer.detection.detector import Detector, MAX_HOSTS

def test_sniffer_processes_100000_frames():
    frame = b"\x00" * 12 + b"\x12\x34"
    source = (frame for _ in range(100_000))

    sniffer = Sniffer(source)

    start = time.perf_counter()
    sniffer.run()
    elapsed = time.perf_counter() - start

    packets_per_second = sniffer.count / elapsed

    assert sniffer.count == 100_000
    assert elapsed > 0

    print(f"\nProcessed: {sniffer.count:,} frames")
    print(f"Elapsed: {elapsed:.4f} seconds")
    print(f"Throughput: {packets_per_second:,.0f} packets/sec")

import tracemalloc

def test_sniffer_memory_remains_bounded():
    frame = b"\x00" * 12 + b"\x12\x34"
    source = (frame for _ in range(100_000))

    sniffer = Sniffer(source)

    tracemalloc.start()

    sniffer.run()

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    assert sniffer.count == 100_000
    assert current < 1_000_000
    assert peak < 5_000_000

    print(f"\nCurrent memory: {current:,} bytes")
    print(f"Peak memory: {peak:,} bytes")

def test_detector_tracking_remains_bounded_under_sustained_traffic():
        detector = Detector()

        for i in range(100_000):
            packet = SimpleNamespace(
                malformed=False,
                kind="TCP",
                tcp_flags=0x02,
                src_ip=f"host-{i}",
                dst_ip="192.168.1.20",
                dst_port=443,
            )

            detector.inspect(packet, now=float(i))

        assert len(detector._ports) == MAX_HOSTS
        assert "host-0" not in detector._ports
        assert "host-99999" in detector._ports

def test_sniffer_handles_100000_malformed_frames(capsys):
    source = (b"\x00" for _ in range(100_000))

    sniffer = Sniffer(source)
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 100_000
    assert output.count("[ALERT] malformed packet") == 100_000
    assert "Stopped after 100000 packets." in output

def test_sniffer_handles_large_frames(capsys):
    frame = b"\x00" * 65_535

    sniffer = Sniffer([frame], show_all=True)
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 1
    assert "OTHER" in output
    assert "65535B" in output
    assert "MALFORMED" not in output

def test_sniffer_rejects_truncated_large_ipv4_packet(capsys):
    import struct

    ethernet = (
        b"\xaa\xbb\xcc\xdd\xee\xff"
        b"\x11\x22\x33\x44\x55\x66"
        + struct.pack("!H", 0x0800)
    )

    ipv4_header = struct.pack(
        "!BBHHHBBH4s4s",
        0x45,
        0,
        65_535,
        1,
        0,
        64,
        6,
        0,
        b"\xc0\xa8\x01\x0a",
        b"\xc0\xa8\x01\x14",
    )

    frame = ethernet + ipv4_header

    sniffer = Sniffer([frame], show_all=True)
    sniffer.run()

    output = capsys.readouterr().out

    assert sniffer.count == 1
    assert "MALFORMED" in output

def test_detector_memory_remains_bounded_under_unique_hosts():
    import tracemalloc

    detector = Detector()

    tracemalloc.start()

    for i in range(100_000):
        packet = SimpleNamespace(
            malformed=False,
            kind="TCP",
            tcp_flags=0x02,
            src_ip=f"192.168.{(i // 256) % 256}.{i % 256}",
            dst_ip="192.168.1.20",
            dst_port=443,
        )
        detector.inspect(packet, now=float(i))

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    assert len(detector._ports) == MAX_HOSTS
    assert current < 5_000_000
    assert peak < 10_000_000

    print(f"\nCurrent memory: {current:,} bytes")
    print(f"Peak memory: {peak:,} bytes")

def test_sniffer_handles_100000_alerts(capsys):
    frame = b"\x00"

    sniffer = Sniffer([frame] * 100_000)

    start = time.perf_counter()
    sniffer.run()
    elapsed = time.perf_counter() - start

    output = capsys.readouterr().out

    assert sniffer.count == 100_000
    assert output.count("[ALERT] malformed packet") == 100_000

    print(f"\nAlerts generated: 100,000")
    print(f"Elapsed: {elapsed:.4f} seconds")
    print(f"Alerts per second: {100_000 / elapsed:,.0f}")

def test_sniffer_handles_mixed_traffic(capsys):
    from itertools import cycle, islice

    ordinary = b"\x00" * 12 + b"\x12\x34"
    malformed = b"\x00"

    traffic = islice(
        cycle([ordinary, malformed]),
        100_000,
    )

    sniffer = Sniffer(traffic)

    start = time.perf_counter()
    sniffer.run()
    elapsed = time.perf_counter() - start

    output = capsys.readouterr().out

    assert sniffer.count == 100_000
    assert output.count("[ALERT] malformed packet") == 50_000

    print(f"\nFrames processed: {sniffer.count:,}")
    print(f"Elapsed: {elapsed:.4f} seconds")
    print(f"Throughput: {sniffer.count / elapsed:,.0f} frames/sec")


