from pathlib import Path

from siem.parser import parse_line

def collect(path: Path, year: int) -> tuple[list[dict], int]:
    events = []
    rejected = 0

    with open(path, encoding="utf-8", errors = "replace") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            event = parse_line(line, year)

            if event is None:
                rejected += 1
            else:
                events.append(event)

    return events, rejected