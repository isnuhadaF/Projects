import unittest
from datetime import datetime, timedelta

from siem.detector import detect_brute_force


def make_event(ip: str, seconds: int) -> dict:
    return {
        "timestamp": datetime(2026, 11, 26, 3, 0, 0) + timedelta(seconds=seconds),
        "host": "web01",
        "username": "root",
        "source_ip": ip,
        "port": 22,
    }


class TestDetector(unittest.TestCase):
    def test_five_failures_in_a_minute_raises_alert(self) -> None:
        events = [make_event("203.0.113.9", s) for s in (0, 10, 20, 30, 40)]
        alerts = detect_brute_force(events, threshold=5, window_seconds=60)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["source_ip"], "203.0.113.9")

    def test_five_failures_spread_over_ten_minutes_give_no_alerts(self) -> None:
        events = [make_event("203.0.113.9", s) for s in (0, 150, 300, 450, 600)]
        alerts = detect_brute_force(events, threshold=5, window_seconds=60)
        self.assertEqual(alerts, [])

    def test_five_failures_split_across_two_ips_give_no_alerts(self) -> None:
        events = [make_event("203.0.113.9", s) for s in (0, 10, 20)]
        events += [make_event("203.0.113.10", s) for s in (30, 40)]
        alerts = detect_brute_force(events, threshold=5, window_seconds=60)
        self.assertEqual(alerts, [])

    def test_threshold_below_one_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            detect_brute_force([], threshold=0, window_seconds=60)

    def test_alert_describes_the_burst(self) -> None:
        events = [make_event("203.0.113.9", s) for s in (0, 10, 20, 30, 40)]
        alert = detect_brute_force(events, threshold=5, window_seconds=60)[0]
        self.assertEqual(alert["rule"], "brute_force")
        self.assertEqual(alert["count"], 5)
        self.assertEqual(alert["first_seen"], datetime(2026, 11, 26, 3, 0, 0))
        self.assertEqual(alert["last_seen"], datetime(2026, 11, 26, 3, 0, 40))