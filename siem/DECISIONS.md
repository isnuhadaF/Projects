## Decision 001: Pipeline has five separate stages
- Date: November 26th, 2026
- Choice: Collect → Parse → Store → Detect → Alert, each as its own module
- Why: Each stage can be tested and replaced on its own. The Alert
  stage is where the SOAR will plug in later.
- Alternatives rejected: One big script that does everything
  (harder to test, harder to secure, harder to change)

## Decision 002: Python for version one
- Date: November 26th, 2026
- Choice: Python
- Why: Memory-safe, fast to write, easy to read. Security comes from
  input validation, not from the language.
- Alternatives rejected: Java (slower early progress; may revisit for the SOAR)


## Decision 003: src/ layout, port stored as int
- Date: November 26th, 2026
- Choice: Code in src/siem, tests in tests/. Parser returns port as an integer.
- Why: src/ layout stops tests from importing unbuilt code. Integers can be
  range-checked later; text can't.
- Alternatives rejected: Flat layout (simpler, but hides packaging bugs)

## Decision 004: Parser stays a function for now
- Date: November 26th, 2026
- Choice: parse_line is a plain function
- Why: No state, one format. A class would add a layer and no benefit.
- Revisit when: a second log format is added, or the parser needs
  to hold state (such as the year)
- Alternatives rejected: Parser class now (speculative design)


## Decision 005: Match by pattern, not by position
- Date: 2026-11-26
- Choice: Regex anchored on keywords (from, port, for/user) for message fields
- Why: Message wording changes between events, so word positions are unreliable.
  Wrong data from a SIEM is worse than a crash.
- Alternatives rejected: Index-based splitting (breaks on "Invalid user" lines)

## Decision 006: Unparseable lines return None
- Date: November 26th, 2026
- Choice: parse_line returns None for any line it doesn't understand
- Why: Real logs contain lines we don't handle. One odd line must never stop
  the pipeline. The caller checks for None and can count or quarantine them.
- Alternatives rejected: Raising an exception (forces try/except everywhere
  and risks crashing the whole run)

## Decision 007: Validate IPs with the standard library
- Date: November 26th, 2026
- Choice: Use ipaddress.ip_address() and return None on ValueError
- Why: The module already knows every IPv4/IPv6 rule. A hand-written regex
  would be long and likely wrong.
- Alternatives rejected: Custom IP regex (easy to get subtly wrong)

## Decision 008: Validate port range 0-65535
- Date: November 26th, 2026
- Choice: parse_line returns None if the port is outside 0-65535
- Why: Impossible values pollute storage and break detection rules later.
  Validate at the boundary, once.
- Alternatives rejected: Validating later in the detection stage (bad data
  would already be stored)

## Decision 009: Editable install via pyproject.toml
- Date: November 26th, 2026
- Choice: setuptools build config, package found in src/, installed with -e
- Why: So Tests and tools find `siem` from any terminal, not only PyCharm.
- Alternatives rejected: Relying on PyCharm's "Sources Root" (works only
  inside one editor)

## Decision 010: Year is a required parameter
- Date: November 26th, 2026
- Choice: parse_line(line, year) with no default; timestamp is a datetime
- Why: Syslog lines have no year. Reading the clock inside the parser would
  make results change by day and make tests unreliable. The caller decides.
- Revisit when: the Collect stage exists and can supply the year (or detect
  December lines read in January)
- Alternatives rejected: Defaulting to the current year (hidden clock, wrong
  across New Year)

## Decision 011: Bad header dates return None
- Date: November 26th, 2026
- Choice: Striptime wrapped in try/except ValueError; return None on failure
- Why: Anyone who can write to a log can send a fake date. One malformed
  line must never crash the parser. This also covers impossible dates
  such as Feb 30.
- Alternatives rejected: Letting the exception escape (crashes the pipeline)

## Decision 012: Collect counts rejects, streams lines
- Date: November 26th, 2026
- Choice: collect() returns (events, rejected_count); reads line by line;
  blank lines are skipped and not counted
- Why: A rise in rejected lines can mean the log format changed or someone
  is tampering. Streaming keeps memory flat on large files. Collect never
  validates; only the parser knows the rules.
- Alternatives rejected: Silently dropping bad lines (hides tampering),
  reading the whole file at once (breaks on large logs)

## Decision 013: Replace undecodable bytes instead of crashing
- Date: November 26th, 2026
- Choice: open(..., encoding="utf-8", errors="replace")
- Why: A log file can contain bad bytes from broken systems or an attacker.
  One bad byte must not stop collection of the lines after it.
- Trade-off: A line with a bad byte in a harmless spot can still parse as a
  valid event. Keeping it beats losing it.
- Alternatives rejected: Strict decoding (crashes), skipping the whole file
  (loses good events)

## Decision 014: SQLite, SQL kept in Python, parameterized queries only
- Date: November 26th, 2026
- Choice: SQLite via the standard library; schema as a string in store.py;
  every value passed with ? placeholders, never pasted into the SQL text
- Why: No server to run, real SQL, and placeholders stop SQL injection from
  attacker-written usernames. One table doesn't justify a separate schema file.
- Revisit when: there are several tables or the schema changes (look at migrations)
- Alternatives rejected: A .sql file now (extra moving part), string-building
  queries (injection risk)

## Decision 015: EventStore is a class
- Date: November 26th, 2026
- Choice: EventStore(db_path) with save() and load(); table created once in
  __init__; a fresh connection is opened and closed inside each method
- Why: The path and one-time setup belong to the object, and Detect will
  need one store object to read from. Fresh connections avoid file locks
  on Windows.
- Revisit when: performance needs a long-lived connection
- Alternatives rejected: Module functions taking db_path on every call
  (caller carries the path, setup repeats)

## Decision 016: Detection is a pure function with explicit parameters
- Date: November 27th, 2026
- Choice: detect_brute_force(events, threshold, window_seconds); groups by IP,
  sorts timestamps, one alert per IP; threshold < 1 raises ValueError
- Why: No hidden state or clock, so it is easy to test. Sorting means order
  of collection doesn't matter. Bad settings fail loudly; bad log data does not.
- Alternatives rejected: A Detector class (no state to hold), alerting once
  per window run (floods the analyst)

## Decision 017: Alerts carry rule, count and time span
- Date: November 27th, 2026
- Choice: Each alert has rule, source_ip, count, first_seen, last_seen;
  `rule` names the detection logic, not the attack type
- Why: The SOAR needs to know which rule fired to pick a response.
  count and the time span tell an analyst how bad it is.
- Alternatives rejected: An attack-type field now (no second rule needs it yet)

## Decision 018: Alerts are written as JSON Lines
- Date: November 27th, 2026
- Choice: One JSON object per line, appended to a file; built with json.dumps;
  datetimes converted to ISO text
- Why: Easy to read, search, and pick up later by the SOAR. A library escapes
  everything correctly. Appending never erases earlier alerts.
- Alternatives rejected: Hand-built JSON strings (injection and escaping bugs),
  overwriting the file (loses history)

## Decision 019: Pipeline is a thin orchestrator
- Date: November 27th, 2026
- Choice: run() only connects Collect, Store, Detect and Alert and returns a
  summary dict (events, rejected, alerts); no logic of its own
- Why: All logic stays in tested stages. The summary lets a caller notice
  trouble, such as a jump in rejected lines.
- Alternatives rejected: Putting logic in run() (hard to test, mixes concerns)

## Decision 020: Duplicate events are blocked by the database
- Date: November 27th, 2026
- Choice: UNIQUE (timestamp, host, username, source_ip, port) on the events
  table; save() uses INSERT OR IGNORE
- Why: The database enforces it even if the code has a bug. Re-running the
  pipeline on the same file no longer doubles the data.
- Known limit: Two truly different events identical in all five fields count
  as one. Revisit with a per-line identity (file name plus line number).
- Alternatives rejected: Checking in Python before each insert (slower, and
  easy to get wrong)

## Decision 021: Alerts are de-duplicated by rule, IP and first_seen
- Date: November 27th, 2026
- Choice: write_alerts reads existing identities from the file and skips any
  alert already there
- Why: Re-running on the same log must not repeat the same alert. SOAR would
  otherwise act twice on one attack.
- Known limit: The whole file is read on each write. Fine for version one;
  an alerts table is the scalable fix.
- Alternatives rejected: Always append (duplicates), tracking runs in memory
  (lost on restart)

## Decision 022: Guard only where outside data enters
- Date: November 27th, 2026
- Choice: write_alerts skips unreadable lines when reading the existing file
  (ValueError, KeyError); the line it builds itself is not guarded
- Why: Existing file content can be damaged or edited. A line we just built
  with json.dumps is always valid, so a guard there would only hide bugs.
- Known limit: Skipped lines are not counted or reported yet
- Alternatives rejected: Deleting damaged lines (could destroy evidence)

## Decision 023: CLI reads the clock, nothing else does
- Date: November 27th, 2026
- Choice: siem.cli.main(argv) uses argparse; --year defaults to the current
  year here only; returns an exit code (0 = success)
- Why: The parser stays predictable (Decision 010). The outer edge is the
  right place for the clock. Taking argv as a list lets tests call main
  directly.
- Alternatives rejected: Reading the clock inside the parser (untestable,
  wrong across New Year)

## Decision 024: Missing input fails cleanly
- Date: November 27th, 2026
- Choice: main() checks the log file exists; if not, prints one line to
  stderr and returns exit code 1
- Why: A monitoring tool that crashes with a traceback, or fails silently,
  can leave an operator thinking something is being watched when it isn't.
  A non-zero exit code lets schedulers and scripts catch the failure.
- Alternatives rejected: Letting FileNotFoundError escape (noisy, unclear)