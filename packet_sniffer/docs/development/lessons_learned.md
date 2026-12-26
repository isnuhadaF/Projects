# Engineering Lessons Learned

## 1. Purpose

This document records important engineering lessons discovered during the development of the Packet Sniffer.

It serves as a reference for future implementation decisions, refactoring, testing, and architectural improvements.

The central principle is:

> Good software is not defined only by what it can do, but also by how predictably it behaves when things go wrong.

---

## 2. Architecture and Design

### LESSON-001 — Separation of Concerns Reduces Complexity

**Observation:**

Combining packet capture, parsing, detection, and application control would create tightly coupled components.

**Lesson:**

Each component should have a clearly defined responsibility.

**Application:**
- Capture backends acquire raw frames.
- Protocol parsers interpret individual protocols.
- `Packet` coordinates packet interpretation.
- `Sniffer` coordinates packet processing and lifecycle.
- Detection components identify suspicious behaviour.

**Future implication:**

New capabilities should be introduced without unnecessarily modifying existing responsibilities.

### LESSON-002 — Abstractions Make Platform Support More Manageable

**Observation:**

Windows and Linux use different packet-capture mechanisms.

**Lesson:**

Platform-specific implementation details should remain behind a shared interface.

**Application:**

`CaptureInterface` provides a common contract for platform-specific capture backends.

**Future implication:**

macOS support should implement the same contract rather than introducing platform-specific logic into `Sniffer`.

### LESSON-003 — Raw Frames Provide a Stable Capture Contract

**Observation:**

Passing platform-specific packet objects throughout the application would create unnecessary dependencies.

**Lesson:**

The capture layer should provide raw Ethernet frames to the processing pipeline.

**Application:**

Protocol interpretation remains independent of the underlying capture backend.

---

## 3. Defensive Programming

### LESSON-004 — Network Input Must Be Treated as Untrusted

**Observation:**

Captured packets can contain malformed headers, incomplete data, invalid lengths, and unexpected protocol combinations.

**Lesson:**

Never assume network input is well-formed.

**Application:**
- Validate header lengths.
- Check available data before parsing.
- Validate declared packet sizes.
- Handle unsupported protocols safely.
- Classify malformed packets rather than crashing the application.

### LESSON-005 — Declared Length Is Not Available Length

**Observation:**

A packet can declare a length larger than the captured data.

**Lesson:**

Protocol parsers must distinguish between what a header claims exists and what is actually available.

**Application:**

Truncated IPv4 data is identified as malformed rather than treated as a complete packet.

### LESSON-006 — Fragmentation Changes What Can Be Safely Interpreted

**Observation:**

A fragmented packet may not contain a complete transport-layer header.

**Lesson:**

A parser must not interpret incomplete fragment data as though it were a complete TCP or UDP packet.

**Application:**

Fragment-aware parsing prevents unsupported transport interpretation of noninitial fragments.

### LESSON-007 — Defensive Parsing Should Be Predictable

**Observation:**

Malformed input should not unexpectedly terminate the entire monitoring process.

**Lesson:**

Error handling should be deliberate and consistent.

**Application:**

Expected parsing failures are handled at the appropriate boundary, with malformed packets identified explicitly.

---

## 4. Testing and Reliability

### LESSON-008 — Passing Tests Are Not Enough Without Failure Tests

**Observation:**

Testing only valid packets would leave important failure paths unverified.

**Lesson:**

Tests must examine both expected behaviour and failure behaviour.

**Application:**

Test coverage includes malformed packets, truncated data, invalid headers, capture failures, and cleanup failures.

### LESSON-009 — Resource Cleanup Is Part of Correctness

**Observation:**

A capture session may encounter an error while processing packets or closing the capture backend.

**Lesson:**

Cleanup must be deterministic, even when another operation fails.

**Application:**

`Sniffer` handles capture closure and preserves the original processing error if cleanup also fails.

### LESSON-010 — Preserve the Original Failure

**Observation:**

A cleanup exception can obscure the error that originally caused execution to fail.

**Lesson:**

Secondary failures should not erase the primary failure.

**Application:**

The sniffer lifecycle implementation preserves the original processing exception and reports cleanup errors separately.

### LESSON-011 — Separate Test Categories Improve Diagnosis

**Observation:**

Unit, integration, and performance tests answer different engineering questions.

**Lesson:**

Test organisation should reflect the responsibilities being verified.

**Application:**
- Unit tests validate individual components.
- Integration tests validate interactions and lifecycle behaviour.
- Performance tests measure processing and resource behaviour.

### LESSON-012 — A Test Result Needs Context

**Observation:**

A statement such as "173 tests passed" is useful, but incomplete without knowing what was tested.

**Lesson:**

Record the test scope, command, environment, result, and significant observations.

**Application:**

The project maintains a testing strategy and test execution history.

### LESSON-019 — Exception Hierarchies Must Be Verified

**Observation:**

During capture initialization investigation, Scapy raised `Scapy_Exception` for an initialization failure.

This exception does not inherit from `OSError` or `ValueError`.

Consequently, catching only those two exception types did not handle the Scapy initialization failure.

**Lesson:**

Never assume that an external library's exceptions belong to familiar built-in exception categories.

Inspect the exception hierarchy and understand the library's documented or implemented failure behaviour.

**Application:**
- Inspected Scapy's `Scapy_Exception` inheritance.
- Added explicit `Scapy_Exception` handling to the CLI capture error boundary.
- Added an integration regression test simulating a Scapy initialization failure.
- Avoided catching generic `Exception`, preserving visibility of unexpected programming errors.

**Future implication:**

When integrating external libraries, identify their relevant exception types before designing error-handling boundaries.

### LESSON-020 — Simulated Verification and Live Verification Are Different

**Observation:**

A mocked adapter-disconnection test successfully demonstrated that the Windows capture generator closes its socket when an `OSError` occurs.

However, this does not establish that a physical adapter disconnection behaves identically under actual Npcap and operating-system conditions.

**Lesson:**

A passing unit test proves the behaviour of the tested conditions, not every real-world operating condition.

**Application:**
- Simulated adapter disconnection through an injected `OSError`.
- Verified socket cleanup.
- Recorded physical adapter disconnection as outstanding live verification.
- Distinguished mocked Scapy initialization failures from actual Npcap installation failures.

**Future implication:**

Document the difference between unit-level simulation, integration verification, and live platform verification.

### LESSON-021 — Fail-Fast Behaviour Can Be Safer Than Uncontrolled Recovery

**Observation:**

A capture generator cannot simply be restarted after its underlying socket has been closed.

A new capture session requires a new generator and a fresh `Sniffer` instance.

Automatic reconnection would introduce additional concerns:
- Retry limits.
- Retry delays.
- Repeated initialization failures.
- Detection-state preservation.
- Event reporting.
- Prevention of endless retry loops.

**Lesson:**

Recovery mechanisms should not be introduced merely because a failure can occur.

They should have explicit operational requirements and predictable boundaries.

**Application:**

The current implementation retains fail-fast behaviour. Capture errors propagate, resources are closed, and the failure is reported.

**Future implication:**

If automatic reconnection becomes necessary, design it as an explicit lifecycle capability with bounded retries and clearly defined detection-state behaviour.

### LESSON-022 — Resource Acquisition Boundaries Matter

**Observation:**

Scapy capture initialization occurs when the capture socket is created.

If initialization fails before the socket is successfully returned, the backend has no successfully assigned socket to close.

Once the socket exists, the capture generator's `try/finally` structure is responsible for closing it when iteration terminates or raises an exception.

**Lesson:**

Resource cleanup must account for both successful acquisition and failures during acquisition.

**Application:**
- Inspected the Windows capture initialization sequence.
- Inspected the capture generator's cleanup boundary.
- Verified cleanup when an established capture socket raises an exception.
- Distinguished initialization failure from failure during packet reception.

**Future implication:**

When introducing new resource-owning components, identify the precise point at which ownership begins and ensure cleanup covers every acquired resource.

---

## 5. Performance and Resource Management

### LESSON-013 — Unbounded State Creates Long-Running Risks

**Observation:**

Tracking every unique host indefinitely can cause memory consumption to grow continuously.

**Lesson:**

Long-running monitoring applications need explicit resource limits.

**Application:**

Host tracking is capped at 4,096 entries.

### LESSON-014 — Synthetic Performance Is Not Live Performance

**Observation:**

Synthetic packet-processing benchmarks do not include all operating-system and network-interface overhead.

**Lesson:**

Benchmark results must be interpreted within the conditions under which they were obtained.

**Application:**

Recorded throughput measurements are treated as synthetic baselines, not guaranteed live-capture capacity.

---

## 6. Security and Privacy

### LESSON-015 — Passive Observation Should Be the Default

**Observation:**

The primary purpose of the application is to observe network behaviour without interfering with it.

**Lesson:**

Monitoring and active network operations should remain separate capabilities.

**Application:**

The default capture workflow does not initiate scans, probes, injections, or unsolicited connections.

### LESSON-016 — Payload Access Should Be Deliberate

**Observation:**

Packet payloads may contain sensitive information.

**Lesson:**

Collecting or displaying more data than necessary increases privacy and security exposure.

**Application:**

Payload contents are not displayed by default.

---

## 7. Development Environment

### LESSON-017 — Isolated Environments Improve Reproducibility

**Observation:**

Project dependencies should not rely on whichever Python environment happens to be active.

**Lesson:**

A dedicated virtual environment makes dependency management more predictable.

**Application:**

The project uses its own `.venv` and verifies the active interpreter when necessary.

### LESSON-018 — Environment Configuration Is Part of Testing

**Observation:**

A test can fail or behave unexpectedly because of the environment rather than the implementation.

**Lesson:**

Always verify the interpreter, dependency versions, working directory, and test configuration when diagnosing unexpected results.

**Application:**

The project uses explicit virtual-environment activation and package-qualified imports.

**Outstanding consideration:**

Pytest configuration should be explicitly isolated at the project level. A project-local `pytest.ini` now establishes the test discovery directory and Python import path, preventing unintended parent-directory configuration discovery.

---

## 8. Future Engineering Principles

These lessons should guide future development:

1. Prefer explicit contracts over implicit dependencies.
2. Keep platform-specific behaviour isolated.
3. Treat all captured input as untrusted.
4. Validate before interpreting.
5. Preserve useful error information.
6. Bound long-running resource consumption.
7. Test failure paths as deliberately as successful paths.
8. Measure before optimising.
9. Keep passive and active capabilities separate.
10. Document architectural changes when they are made.
11. Verify third-party exception hierarchies before implementing error boundaries.
12. Distinguish simulated verification from live platform verification.
13. Introduce recovery mechanisms only when their behaviour can be explicitly defined.
14. Establish clear resource ownership and cleanup boundaries.

---

## 9. Closing Principle

The development philosophy of this project can be summarised as:

**Observe first. Establish normal behaviour. Detect deviations. Preserve evidence. Never interfere with the network by default.**

The engineering equivalent is:

**Build deliberately. Validate continuously. Fail predictably. Preserve what matters. Improve through evidence.**