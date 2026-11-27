from collections import defaultdict
from datetime import timedelta





def detect_brute_force(events: list[dict], threshold: int, window_seconds: int) -> list[dict]:
    if threshold < 1:
        raise ValueError("threshold must be at least 1")

    by_ip = defaultdict(list)
    for event in events:
        by_ip[event["source_ip"]].append(event["timestamp"])

    for timestamps in by_ip.values():
        timestamps.sort()

    window = timedelta(seconds = window_seconds)
    alerts = []

    for ip, timestamps in by_ip.items():
        for i in range(len(timestamps) - threshold + 1):
            if timestamps[i + threshold - 1] - timestamps[i] <= window:
                start = timestamps[i]
                in_window = [t for t in timestamps if start <= t <= start + window]
                alerts.append({
                    "rule": "brute_force",
                    "source_ip": ip,
                    "count": len(in_window),
                    "first_seen": in_window[0],
                    "last_seen": in_window[-1],
                })
                break
    return alerts