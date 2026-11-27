# S.I.E.M

A small, secure-by-design SIEM written in Python. It will later work
alongside a SOAR system.

## Pipeline
Collect → Parse → Store → Detect → Alert


## Status

| Stage   | State   | What it does |
|---------|---------|--------------|
| Parse   | Done    | Turns an SSH log line into a validated event; rejects bad IPs, ports and dates |
| Collect | Done    | Reads a log file line by line, hands each line to Parse, counts rejects |
| Store   | Done    | Saves events to SQLite with parameterized queries; loads them back intact |
| Detect  | Done    | Flags brute force: threshold failures from one IP inside window_seconds; one alert per IP. |
| Alert   | Done | Writes each alert as one JSON line; skips duplicates and damaged lines; the SOAR will read it |
Entry point: python -m siem.cli (argparse; clean errors, exit codes)
Tests: 25 passing


## Run the tests
Run the tests: python -m unittest discover -s tests
Run the SIEM:  python -m siem.cli --log auth.log --db siem.db --alerts alerts.jsonl

## Design decisions
See DECISIONS.md

Planned rules: success after failures, password spraying