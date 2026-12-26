import sys

import pytest
from scapy.error import Scapy_Exception


import main


def test_main_reports_scapy_initialization_failure(monkeypatch):
    def fail_to_open_capture(index):
        raise Scapy_Exception("Npcap initialization failed")

    monkeypatch.setattr(main, "frames", fail_to_open_capture)
    monkeypatch.setattr(sys, "argv", ["main.py"])

    with pytest.raises(SystemExit) as exc:
        main.main()

    assert exc.value.code == (
        "Capture failed: Npcap initialization failed"
    )