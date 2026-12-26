from types import SimpleNamespace

from packet_sniffer.detection.detector import Detector, MAX_HOSTS

def make_packet(**overrides):
    defaults = {
        "malformed": False,
        "kind": "OTHER",
        "tcp_flags": None,
        "src_ip": None,
        "dst_ip": None,
        "src_port": None,
        "dst_port": None,
        "arp_ip": None,
        "arp_mac": None,
    }

    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def test_malformed_packet_generates_alert():
    detector = Detector()

    packet = make_packet(malformed=True)

    alerts = detector.inspect(packet, now=1.0)

    assert alerts == ["malformed packet"]

def test_twenty_distinct_ports_do_not_trigger_scan_alert():
    detector = Detector()

    for port in range(1, 21):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x02,  # SYN without ACK
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=port,
        )

        alerts = detector.inspect(packet, now=1.0)

        assert alerts == []

def test_twenty_one_distinct_ports_trigger_scan_alert():
    detector = Detector()
    alerts = []

    for port in range(1, 22):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=port,
        )

        alerts.extend(detector.inspect(packet, now=1.0))

    assert len(alerts) == 1
    assert "192.168.1.10" in alerts[0]
    assert "21 ports" in alerts[0]
    assert "possible scan" in alerts[0]

def test_repeated_destination_port_does_not_trigger_scan_alert():
    detector = Detector()

    for _ in range(50):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=443,
        )

        alerts = detector.inspect(packet, now=1.0)

        assert alerts == []

def test_ports_older_than_window_are_ignored():
    detector = Detector()

    # First 20 distinct ports at time 1.0.
    for port in range(1, 21):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=port,
        )
        assert detector.inspect(packet, now=1.0) == []

    # A new port arrives after the 10-second window.
    packet = make_packet(
        kind="TCP",
        tcp_flags=0x02,
        src_ip="192.168.1.10",
        dst_ip="192.168.1.20",
        dst_port=21,
    )

    alerts = detector.inspect(packet, now=12.0)

    assert alerts == []

def test_acknowledgement_packets_do_not_trigger_scan_alert():
    detector = Detector()

    for port in range(1, 22):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x10,  # ACK
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=port,
        )

        assert detector.inspect(packet, now=1.0) == []

def test_syn_ack_packets_do_not_trigger_scan_alert():
    detector = Detector()

    for port in range(1, 22):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x12,  # SYN + ACK
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=port,
        )

        assert detector.inspect(packet, now=1.0) == []

def test_first_arp_observation_does_not_trigger_alert():
    detector = Detector()

    packet = make_packet(
        kind="ARP",
        arp_ip="192.168.1.10",
        arp_mac="AA:BB:CC:DD:EE:FF",
    )

    alerts = detector.inspect(packet, now=1.0)

    assert alerts == []
    assert detector._macs["192.168.1.10"] == "AA:BB:CC:DD:EE:FF"

def test_arp_mac_change_triggers_alert():
    detector = Detector()

    original = make_packet(
        kind="ARP",
        arp_ip="192.168.1.10",
        arp_mac="AA:BB:CC:DD:EE:FF",
    )

    changed = make_packet(
        kind="ARP",
        arp_ip="192.168.1.10",
        arp_mac="11:22:33:44:55:66",
    )

    assert detector.inspect(original, now=1.0) == []

    alerts = detector.inspect(changed, now=2.0)

    assert len(alerts) == 1
    assert "192.168.1.10" in alerts[0]
    assert "possible ARP spoofing" in alerts[0]

def test_zero_ip_arp_observation_is_ignored():
    detector = Detector()

    packet = make_packet(
        kind="ARP",
        arp_ip="0.0.0.0",
        arp_mac="AA:BB:CC:DD:EE:FF",
    )

    alerts = detector.inspect(packet, now=1.0)

    assert alerts == []
    assert "0.0.0.0" not in detector._macs

def test_port_observations_are_isolated_per_source_ip():
    detector = Detector()

    for port in range(1, 12):
        packet_a = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=port,
        )

        packet_b = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip="192.168.1.11",
            dst_ip="192.168.1.20",
            dst_port=port + 100,
        )

        assert detector.inspect(packet_a, now=1.0) == []
        assert detector.inspect(packet_b, now=1.0) == []

    assert len(detector._ports["192.168.1.10"]) == 11
    assert len(detector._ports["192.168.1.11"]) == 11

def test_detector_can_detect_another_scan_after_alert():
    detector = Detector()

    def send_scan(start_port):
        alerts = []

        for port in range(start_port, start_port + 21):
            packet = make_packet(
                kind="TCP",
                tcp_flags=0x02,
                src_ip="192.168.1.10",
                dst_ip="192.168.1.20",
                dst_port=port,
            )

            alerts.extend(detector.inspect(packet, now=1.0))

        return alerts

    first_alerts = send_scan(1)
    second_alerts = send_scan(100)

    assert len(first_alerts) == 1
    assert len(second_alerts) == 1

def test_port_tracking_respects_max_hosts_limit():
    detector = Detector()

    for index in range(MAX_HOSTS + 1):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip=f"10.0.{index // 256}.{index % 256}",
            dst_ip="192.168.1.20",
            dst_port=443,
        )

        detector.inspect(packet, now=1.0)

    assert len(detector._ports) == MAX_HOSTS

def test_arp_tracking_respects_max_hosts_limit():
    detector = Detector()

    for index in range(MAX_HOSTS + 1):
        packet = make_packet(
            kind="ARP",
            arp_ip=f"10.1.{index // 256}.{index % 256}",
            arp_mac=f"AA:BB:CC:DD:{(index >> 8) & 0xFF:02X}:{index & 0xFF:02X}",
        )

        detector.inspect(packet, now=1.0)

    assert len(detector._macs) == MAX_HOSTS

def test_malformed_packet_does_not_modify_tracking_state():
    detector = Detector()

    packet = make_packet(
        malformed=True,
        kind="TCP",
        tcp_flags=0x02,
        src_ip="192.168.1.10",
        dst_ip="192.168.1.20",
        dst_port=443,
    )

    alerts = detector.inspect(packet, now=1.0)

    assert alerts == ["malformed packet"]
    assert len(detector._ports) == 0
    assert len(detector._macs) == 0

def test_repeated_arp_mapping_does_not_trigger_alert():
    detector = Detector()

    packet = make_packet(
        kind="ARP",
        arp_ip="192.168.1.10",
        arp_mac="aa:bb:cc:dd:ee:ff",
    )

    assert detector.inspect(packet, now=1.0) == []
    assert detector.inspect(packet, now=2.0) == []

    assert detector._macs["192.168.1.10"] == "aa:bb:cc:dd:ee:ff"

def test_arp_mapping_updates_after_mac_change():
    detector = Detector()

    packet_a = make_packet(
        kind="ARP",
        arp_ip="192.168.1.10",
        arp_mac="aa:bb:cc:dd:ee:ff",
    )

    packet_b = make_packet(
        kind="ARP",
        arp_ip="192.168.1.10",
        arp_mac="11:22:33:44:55:66",
    )

    assert detector.inspect(packet_a, now=1.0) == []

    assert detector.inspect(packet_b, now=2.0)

    assert detector.inspect(packet_b, now=3.0) == []

    assert detector.inspect(packet_a, now=4.0)

def test_port_observation_exactly_at_window_boundary_is_retained():
    detector = Detector()

    for port in range(1, 21):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=port,
        )
        detector.inspect(packet, now=1.0)

    packet = make_packet(
        kind="TCP",
        tcp_flags=0x02,
        src_ip="192.168.1.10",
        dst_ip="192.168.1.20",
        dst_port=21,
    )

    alerts = detector.inspect(packet, now=11.0)

    assert len(alerts) == 1
    assert "21 ports" in alerts[0]

def test_expired_ports_do_not_contribute_to_scan_count():
    detector = Detector()

    for port in range(1, 21):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip="192.168.1.10",
            dst_ip="192.168.1.20",
            dst_port=port,
        )
        detector.inspect(packet, now=1.0)

    packet = make_packet(
        kind="TCP",
        tcp_flags=0x02,
        src_ip="192.168.1.10",
        dst_ip="192.168.1.20",
        dst_port=21,
    )

    alerts = detector.inspect(packet, now=11.001)

    assert alerts == []
    assert len(detector._ports["192.168.1.10"]) == 1

def test_repeated_port_refreshes_its_timestamp():
    detector = Detector()

    packet = make_packet(
        kind="TCP",
        tcp_flags=0x02,
        src_ip="192.168.1.10",
        dst_ip="192.168.1.20",
        dst_port=443,
    )

    detector.inspect(packet, now=1.0)
    detector.inspect(packet, now=9.0)

    assert detector._ports["192.168.1.10"][443] == 9.0

def test_port_tracking_evicts_oldest_host():
    detector = Detector()

    for i in range(MAX_HOSTS + 1):
        packet = make_packet(
            kind="TCP",
            tcp_flags=0x02,
            src_ip=f"10.0.{i // 256}.{i % 256}",
            dst_ip="192.168.1.20",
            dst_port=443,
        )
        detector.inspect(packet, now=1.0)

    oldest_ip = "10.0.0.0"
    newest_ip = f"10.0.{MAX_HOSTS // 256}.{MAX_HOSTS % 256}"

    assert oldest_ip not in detector._ports
    assert newest_ip in detector._ports
    assert len(detector._ports) == MAX_HOSTS

def test_arp_tracking_evicts_oldest_host():
    detector = Detector()

    for i in range(MAX_HOSTS + 1):
        packet = make_packet(
            kind="ARP",
            arp_ip=f"10.0.{i // 256}.{i % 256}",
            arp_mac=f"aa:bb:cc:dd:{(i // 256):02x}:{i % 256:02x}",
        )
        detector.inspect(packet, now=1.0)

    oldest_ip = "10.0.0.0"
    newest_ip = f"10.0.{MAX_HOSTS // 256}.{MAX_HOSTS % 256}"

    assert oldest_ip not in detector._macs
    assert newest_ip in detector._macs
    assert len(detector._macs) == MAX_HOSTS