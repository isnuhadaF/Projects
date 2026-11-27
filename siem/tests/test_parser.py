import unittest
from datetime import datetime

from siem.parser import parse_line

LINE = "Nov 26 03:14:07 web01 sshd[2211]: Failed password for root from 203.0.113.9 port 51522 ssh2"
LINE_INVALID = "Nov 26 03:14:09 web01 sshd[2212]: Invalid user admin from 203.0.113.9 port 51530"


class TestParser(unittest.TestCase):
    def test_failed_login_fields(self) -> None:
        event = parse_line(LINE, year=2026)
        self.assertEqual(event["host"], "web01")
        self.assertEqual(event["username"], "root")
        self.assertEqual(event["source_ip"], "203.0.113.9")
        self.assertEqual(event["port"], 51522)

    def test_invalid_user_fields(self) -> None:
        event = parse_line(LINE_INVALID , year=2026)
        self.assertEqual(event["host"], "web01")
        self.assertEqual(event["username"], "admin")
        self.assertEqual(event["source_ip"], "203.0.113.9")
        self.assertEqual(event["port"], 51530)

    def test_garbage_line_returns_none(self) -> None:
        self.assertIsNone(parse_line("this is not a log line", 2026))

    def test_empty_line_returns_none(self) -> None:
        self.assertIsNone(parse_line("", 2026))

    def test_invalid_ip_returns_none(self) -> None:
        line = "Nov 26 03:14:07 web01 sshd[2211]: Failed password for root from banana port 51522 ssh2"
        self.assertIsNone(parse_line(line, year=2026))

    def test_port_out_of_range_returns_none(self) -> None:
        line = "Nov 26 03:14:07 web01 sshd[2211]: Failed password for root from 203.0.113.9 port 99999 ssh2"
        self.assertIsNone(parse_line(line, year=2026))

    def test_timestamp_uses_given_year(self) -> None:
        event = parse_line(LINE, year=2026)
        self.assertEqual(event["timestamp"], datetime(2026, 11, 26, 3, 14, 7))

    def test_bad_header_date_returns_none(self) -> None:
        line = "Foo 99 99:99:99 web01 sshd[2211]: Failed password for root from 203.0.113.9 port 22 ssh2"
        self.assertIsNone(parse_line(line, year=2026))