import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from siem.alerter import alert_to_json, write_alerts

class TestAlerter(unittest.TestCase):
    def test_alert_becomes_one_json_line(self) -> None:
        alert = {
            "rule": "brute_force",
            "source_ip": "203.0.113.9",
            "count": 5,
            "first_seen": datetime(2026, 11, 26, 3, 0, 0),
            "last_seen": datetime(2026, 11, 26, 3, 0, 40),
        }
        line = alert_to_json(alert)
        self.assertNotIn("\n", line)
        data = json.loads(line)
        self.assertEqual(data["rule"], "brute_force")
        self.assertEqual(data["first_seen"], "2026-11-26T03:00:00")

    def test_write_alerts_appends_one_line_each(self) -> None:
        alert = {
            "rule": "brute_force",
            "source_ip": "203.0.113.9",
            "count": 5,
            "first_seen": datetime(2026, 11, 26, 3, 0, 0),
            "last_seen": datetime(2026, 11, 26, 3, 0, 40),
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "alerts.jsonl"
            other = {**alert, "source_ip": "203.0.113.10"}
            write_alerts(path, [alert])
            write_alerts(path, [other])
            lines = path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[0])["rule"], "brute_force")


    def test_damaged_line_in_alert_file_does_not_crash(self) -> None:
        alert = {
            "rule": "brute_force",
            "source_ip": "203.0.113.9",
            "count": 5,
            "first_seen": datetime(2026, 11, 26, 3, 0, 0),
            "last_seen": datetime(2026, 11, 26, 3, 0, 40),
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "alerts.jsonl"
            path.write_text("{broken json\n", encoding="utf-8")
            write_alerts(path, [alert])
            lines = path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)


    def test_same_alert_written_twice_appears_once(self) -> None:
        alert = {
            "rule": "brute_force",
            "source_ip": "203.0.113.9",
            "count": 5,
            "first_seen": datetime(2026, 11, 26, 3, 0, 0),
            "last_seen": datetime(2026, 11, 26, 3, 0, 40),
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "alerts.jsonl"
            write_alerts(path, [alert])
            write_alerts(path, [alert])
            lines = path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)