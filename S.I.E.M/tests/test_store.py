import tempfile
import unittest
from pathlib import Path

from siem.parser import parse_line
from siem.store import EventStore

LINE = "Nov 26 03:14:07 web01 sshd[2211]: Failed password for root from 203.0.113.9 port 51522 ssh2"


class TestStore(unittest.TestCase):
    def test_save_then_load_returns_same_event(self) -> None:
        event = parse_line(LINE, year=2026)
        with tempfile.TemporaryDirectory() as folder:
            store = EventStore(Path(folder) / "siem.db")
            store.save([event])
            loaded = store.load()
        self.assertEqual(loaded, [event])