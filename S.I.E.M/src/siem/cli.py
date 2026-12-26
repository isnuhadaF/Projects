import argparse
import sys
from datetime import datetime
from pathlib import Path

from siem.pipeline import run


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the SIEM on a log file.")
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--alerts", required=True, type=Path)
    parser.add_argument("--year", type=int, default=datetime.now().year)
    parser.add_argument("--threshold", type=int, default=5)
    parser.add_argument("--window", type=int, default=60)
    args = parser.parse_args(argv)

    if not args.log.is_file():
        print(f"error: log file not found: {args.log}", file=sys.stderr)
        return 1

    summary = run(
        args.log, args.db, args.alerts,
        year=args.year,
        threshold=args.threshold,
        window_seconds=args.window,
    )
    print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())