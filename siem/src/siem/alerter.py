import json
from datetime import datetime
from pathlib import Path


def alert_to_json(alert: dict) -> str:
    clean = {
        key: (value.isoformat() if isinstance(value, datetime) else value)
        for key, value in alert.items()
    }
    return json.dumps(clean)

def _key(data: dict) -> tuple:
    return (data["rule"], data["source_ip"], data["first_seen"])


def write_alerts(path: Path, alerts: list[dict]) -> None:
    seen = set()
    if path.exists():
        with open(path, encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue
                try:
                    seen.add(_key(json.loads(line)))
                except (ValueError, KeyError):
                    continue

    with open(path, "a", encoding="utf-8") as file:
        for alert in alerts:
            line = alert_to_json(alert)
            key = _key(json.loads(line))
            if key in seen:
                continue
            seen.add(key)
            file.write(line + "\n")