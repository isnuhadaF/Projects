import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime


class EventStore:
    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        with closing(sqlite3.connect(self._db_path)) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    host TEXT NOT NULL,
                    username TEXT NOT NULL,
                    source_ip TEXT NOT NULL,
                    port INTEGER NOT NULL,
                    UNIQUE (timestamp, host, username, source_ip, port)
                )
            """)
            db.commit()

    def save(self, events: list[dict]) -> None:
        rows = [
            (event["timestamp"].isoformat(), event["host"], event["username"], event["source_ip"], event["port"])
            for event in events
        ]

        with closing(sqlite3.connect(self._db_path)) as db:
            db.executemany(
                """
                INSERT OR IGNORE INTO events (timestamp, host, username, source_ip, port)
                VALUES (?, ?, ?, ?, ?)
                """,
                rows
            )
            db.commit()

    def load(self) -> list[dict]:
        with closing(sqlite3.connect(self._db_path)) as db:
            rows = db.execute(
                "SELECT timestamp, host, username, source_ip, port FROM events ORDER BY id"
            ).fetchall()
        return [
            {
                "host": host,
                "username": username,
                "source_ip": source_ip,
                "port": port,
                "timestamp": datetime.fromisoformat(timestamp),
            }
            for timestamp, host, username, source_ip, port in rows
        ]