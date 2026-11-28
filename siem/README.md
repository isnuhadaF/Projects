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
Tests: 41 passing

## Definitions

| Term | Meaning |
|------|---------|
| Log line | One line of text a server wrote, e.g. an SSH login attempt |
| Event | A log line the parser understood, turned into fields: time, host, user, source IP, port |
| Rejected line | A log line the parser could not understand or that failed a check (bad IP, port out of range, bad date). Counted, never silently dropped |
| Source IP | The address the login attempt came from |
| Rule | A check the SIEM runs over events to spot suspicious behaviour. Each rule has a name, which appears on its alerts |
| `brute_force` | The first rule: many failed logins from one source IP in a short time, which suggests someone guessing passwords |
| Threshold | How many failures count as suspicious |
| Window | The time span, in seconds, in which the failures must happen |
| Alert | A record that a rule fired: the rule name, source IP, number of failures, and first and last time seen |
| Stage | One step of the pipeline: Parse, Collect, Store, Detect, Alert |
| JSON Lines | A file format with one JSON object per line. Alerts are written this way |
| Dashboard | A read-only web page, on your own computer only, that shows events and alerts |
| Rate limit | a cap on repeated attempts, used here to slow password guessing on the dashboard login|
| CSRF token | A secret value in every form that proves the request came from our own page |


## Presets (defaults)
| Setting                                                                                        | Default                                        | Where to change it                |
|------------------------------------------------------------------------------------------------|------------------------------------------------|-----------------------------------|
| Threshold                                                                                      | 5 failures                                     | `--threshold`                     |
| Window                                                                                         | 60 seconds                                     | `--window`                        |
| Year                                                                                           | the current year                               | `--year` (log lines have no year) |
| Dashboard address                                                                              | `127.0.0.1:5000` (this computer only)          | `--port`                          |
| Login limit                                                                                    | 5 failed attempts in 300 seconds, per address  | `create_app(limiter=...)`         |
| Dashboard credentials                                                                          | SIEM_USER, SIEM_PASSWORD_HASH, SIEM_SECRET_KEY | environment variables             |
| With the defaults, 5 failed logins from one IP inside 60 seconds raises a `brute_force` alert. |                                                |                                   |

## Run the tests
Run the tests: python -m unittest discover -s tests
Run the SIEM:  python -m siem.cli --log sample.log --db siem.db --alerts alerts.jsonl

## Run Commands
Dashboard: python -m siem.web --db siem.db --alerts alerts.jsonl  (http://127.0.0.1:5000)

## Design decisions
See DECISIONS.md

Planned rules: success after failures, password spraying