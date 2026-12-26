import tempfile
import unittest
from pathlib import Path

from siem.pipeline import run
from siem.store import EventStore

LOG = "\n".join(
    f"Nov 26 03:14:{s:02d} web01 sshd[2211]: Failed password for root from 203.0.113.9 port 51522 ssh2"
    for s in (0, 10, 20, 30, 40)
) + "\n"


class TestPipeline(unittest.TestCase):
    def test_log_to_alert(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            log = base / "auth.log"
            log.write_text(LOG, encoding="utf-8")
            summary = run(log, base / "siem.db", base / "alerts.jsonl", year=2026)
            stored = EventStore(base / "siem.db").load()
            alert_lines = (base / "alerts.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(summary, {"events": 5, "rejected": 0, "alerts": 1})
        self.assertEqual(len(stored), 5)
        self.assertEqual(len(alert_lines), 1)


    def test_running_twice_does_not_duplicate_events(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            log = base / "auth.log"
            log.write_text(LOG, encoding="utf-8")
            run(log, base / "siem.db", base / "alerts.jsonl", year=2026)
            run(log, base / "siem.db", base / "alerts.jsonl", year=2026)
            stored = EventStore(base / "siem.db").load()
        self.assertEqual(len(stored), 5)


    def test_running_twice_does_not_duplicate_alerts(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            log = base / "auth.log"
            log.write_text(LOG, encoding="utf-8")
            run(log, base / "siem.db", base / "alerts.jsonl", year=2026)
            run(log, base / "siem.db", base / "alerts.jsonl", year=2026)
            lines = (base / "alerts.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)