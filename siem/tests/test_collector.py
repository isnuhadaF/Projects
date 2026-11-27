import tempfile
import unittest
from pathlib import Path

from siem.collector import collect

SAMPLE = Path(__file__).parent.parent / "sample.log"


class TestCollector(unittest.TestCase):
    def test_collect_sample_log(self) -> None:
        events, rejected = collect(SAMPLE, year=2026)
        self.assertEqual(len(events), 2)
        self.assertEqual(rejected, 3)

    def test_invalid_bytes_do_not_crash(self) -> None:
        good = b"Nov 26 03:14:07 web01 sshd[2211]: Failed password for root from 203.0.113.9 port 51522 ssh2\n"
        bad = b"\xff\xfe this is not valid utf-8\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.log"
            path.write_bytes(bad + good)
            events, rejected = collect(path, year=2026)
        self.assertEqual(len(events), 1)
        self.assertEqual(rejected, 1)