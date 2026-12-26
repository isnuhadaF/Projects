from pathlib import Path

from siem.alerter import write_alerts
from siem.collector import collect
from siem.detector import detect_brute_force
from siem.store import EventStore


def run(log_path: Path, db_path: Path, alerts_path: Path, year: int, threshold=5, window_seconds=60) -> dict:
    events , rejected= collect(log_path, year)
    EventStore(db_path).save(events)
    alerts = detect_brute_force(events, threshold, window_seconds)
    write_alerts(alerts_path, alerts)

    return {"events": len(events), "rejected": rejected, "alerts": len(alerts)}