import tempfile
import unittest
from pathlib import Path

from siem.cli import main

LOG = "\n".join(
    f"Nov 26 03:14:{s:02d} web01 sshd[2211]: Failed password for root from 203.0.113.9 port 51522 ssh2"
    for s in (0, 10, 20, 30, 40)
) + "\n"


class TestCli(unittest.TestCase):
    def test_main_runs_pipeline_and_returns_zero(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            log = base / "auth.log"
            log.write_text(LOG, encoding="utf-8")
            code = main([
                "--log", str(log),
                "--db", str(base / "siem.db"),
                "--alerts", str(base / "alerts.jsonl"),
                "--year", "2026",
            ])
            lines = (base / "alerts.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(code, 0)
        self.assertEqual(len(lines), 1)


    def test_missing_log_file_returns_one(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            code = main([
                "--log", str(base / "nope.log"),
                "--db", str(base / "siem.db"),
                "--alerts", str(base / "alerts.jsonl"),
                "--year", "2026",
            ])
        self.assertEqual(code, 1)