# Packet Sniffer — Testing Strategy

**Document type:** Software Testing Strategy  
**Status:** Current baseline  
**Project:** Packet Sniffer

---

## 1. Purpose

This document defines the testing principles, organisation, and verification standards used during the development of Packet Sniffer.

Testing is an integral part of implementation, not a final development activity.

The objective is to verify correctness, reliability, performance, and predictable behaviour under both normal and abnormal conditions.

## 2. Testing Philosophy

The project follows these principles:

1. Test individual responsibilities independently.
2. Test interactions between components.
3. Treat external input as untrusted.
4. Test failure conditions, not just successful execution.
5. Preserve regression tests for resolved defects.
6. Measure performance rather than assume it.
7. Verify that resource cleanup occurs under all termination conditions.
8. Document significant test results and limitations.
9. Distinguish simulated behaviour from live platform verification.
10. Verify third-party exception handling at application boundaries.

**Engineering principle:**

A component should demonstrate not only that it works under expected conditions, but also that it fails predictably under unexpected conditions.

## 3. Testing Framework

Primary testing framework:

- pytest

Supporting technologies:

- Python standard library.
- Scapy for packet construction and capture-related testing.
- Python mocking facilities for dependency isolation.
- `tracemalloc` for Python memory-allocation measurements.
- `time.perf_counter()` for performance measurements.

## 4. Test Organisation

Tests are separated into three primary categories.

### 4.1 Unit Tests

**Location:** `src/tests/unit/`

Purpose:

Verify individual components independently.

Examples:

- Ethernet header parsing.
- IPv4 validation.
- IPv6 extension traversal.
- TCP header extraction.
- UDP length validation.
- Packet classification.
- Detection behaviour.
- Capture interface selection.
- Capture backend initialization.
- Capture socket cleanup.
- Platform-specific backend selection.

Unit tests should be fast, deterministic, and isolated from unnecessary external dependencies.

Capture backend tests use mocked configurations and sockets to verify behaviour without requiring live network traffic.

### 4.2 Integration Tests

**Location:** `src/tests/integration/`

Purpose:

Verify that multiple components interact correctly.

Examples:

- Sniffer consuming a packet source.
- Packet creation during capture processing.
- Detection integration.
- Capture-source cleanup.
- Exception propagation.
- Keyboard interruption handling.
- CLI capture initialization failure handling.
- Reporting of Scapy initialization exceptions.

Integration tests should focus on interactions and lifecycle behaviour.

External dependencies should be isolated where appropriate so that specific failure conditions can be reproduced consistently.

### 4.3 Performance Tests

**Location:** `src/tests/performance/`

Purpose:

Measure processing throughput, memory behaviour, and performance under controlled workloads.

Examples:

- Large batches of ordinary frames.
- Malformed frames.
- Mixed traffic.
- Large frames.
- Unique-host tracking.

Performance tests should use repeatable synthetic inputs and clearly identify their limitations.

## 5. Protocol Parser Testing Requirements

Every protocol parser should be tested against the following categories where applicable:

| Category | Objective |
|---|---|
| Valid input | Verify correct field extraction. |
| Minimum valid input | Verify boundary conditions. |
| Truncated input | Verify safe rejection of incomplete structures. |
| Invalid lengths | Verify structural validation. |
| Invalid fields | Verify protocol-specific constraints. |
| Unsupported structures | Verify predictable handling. |
| Boundary values | Verify numeric and length boundaries. |
| Regression cases | Prevent previously resolved defects from returning. |

## 6. Packet Coordinator Testing

The Packet component should be tested for:

- Correct protocol identification.
- Correct source and destination extraction.
- Correct transport-layer identification.
- Correct port extraction.
- Correct TCP flag extraction.
- Malformed packet classification.
- Unknown protocol handling.
- IPv4 fragmentation.
- IPv6 extension-header traversal.
- Incomplete fragment handling.
- Payload-free summaries.

## 7. Sniffer Lifecycle Testing

The Sniffer component should be tested for:

- Normal packet processing.
- Correct packet counting.
- Detection integration.
- Capture-source cleanup.
- Cleanup after processing errors.
- Cleanup after keyboard interruption.
- Cleanup failure reporting.
- Preservation of original exceptions.
- Behaviour when the capture source is empty.
- Predictable termination following capture errors.

Resource cleanup is a correctness requirement, not merely an operational convenience.

### 7.1 Capture Backend Reliability

Capture backends should additionally be tested for:

- Correct interface selection.
- Default interface selection.
- Empty capture reads.
- Raw frame conversion.
- Generator termination and closure.
- Socket cleanup after capture exceptions.
- Platform-specific backend selection.
- Unsupported platform handling.
- Adapter-disconnection error propagation.
- Resource cleanup after capture failures.

Tests should verify both successful capture initialization and failure during initialization.

### 7.2 Capture Initialization Error Handling

The application entry point should be tested against expected capture initialization failures.

This includes:

- Operating-system capture errors.
- Invalid capture configuration.
- Scapy-specific initialization exceptions.

Scapy's `Scapy_Exception` must be handled explicitly because it does not inherit from `OSError` or `ValueError`.

The application should report expected capture failures clearly without indiscriminately catching generic exceptions that could conceal programming defects.

## 8. Performance Testing Requirements

Performance tests should measure:

- Frames processed per second.
- Processing time.
- Memory allocation behaviour.
- Behaviour under malformed traffic.
- Behaviour under mixed workloads.
- Bounded tracking structures.

Performance measurements must include their workload assumptions.

Synthetic processing benchmarks must not be presented as real-world network capture throughput.

## 9. Test Execution

Execute commands from the project root with the virtual environment activated.

Run the complete test suite:

`python -m pytest -v`

Run a specific test module:

`python -m pytest src/tests/unit/protocols/test_ipv4.py -v`

Run capture backend tests:

`python -m pytest src/tests/unit/capture/ -v`

Run integration tests:

`python -m pytest src/tests/integration/ -v`

Run performance tests:

`python -m pytest src/tests/performance/ -v`

The project-local `pytest.ini` establishes:

- `src/tests` as the test discovery directory.
- `src` as the Python import path.

This ensures that pytest uses the project's intended test configuration when invoked from the project root.

## 10. Completion Criteria

A new feature should not be considered complete until:

1. Its intended behaviour is implemented.
2. Relevant unit tests pass.
3. Relevant integration tests pass where necessary.
4. Failure conditions have been considered.
5. Existing regression tests remain passing.
6. Performance implications have been considered.
7. Resource ownership and cleanup have been considered.
8. Relevant documentation has been updated.

Platform-specific functionality should also receive appropriate live verification before being declared operationally verified.

## 11. Regression Testing

When a defect is corrected, a test should be added to represent the original failure condition.

The complete suite should then be executed to identify unintended effects elsewhere.

This ensures that correcting one component does not silently break another.

Regression coverage should include failures discovered in:

- Protocol parsing.
- Capture initialization.
- Capture execution.
- Resource cleanup.
- CLI error reporting.
- Platform-specific behaviour.

## 12. Test Evidence and Reporting

Significant test executions should record:

- Date.
- Python version.
- Operating system.
- Test command.
- Number of tests collected.
- Passed tests.
- Failed tests.
- Skipped tests.
- Execution time.
- Relevant observations.

Performance runs should additionally record workload size, methodology, and measured results.

### 12.1 Current Automated Test Baseline

The latest recorded complete test-suite execution reported:

| Measurement | Result |
|---|---:|
| Tests passed | 185 |
| Tests failed | 0 |

This is the current recorded regression baseline.

It does not represent 185 live network capture tests. The suite includes unit, integration, and performance tests, many of which use synthetic inputs or mocked dependencies.

### 12.2 Capture Reliability Verification

Additional verification has established:

- Windows capture interface selection is covered by unit tests.
- Linux capture backend behaviour is covered by unit tests.
- Capture socket cleanup after a simulated adapter-disconnection error is verified.
- Scapy initialization failure handling is covered by an integration regression test.
- Sniffer cleanup and exception propagation are covered by lifecycle tests.
- Live Windows packet capture has been verified using Scapy and Npcap.

These verification methods establish different levels of confidence and should not be treated as interchangeable.

## 13. Known Testing Limitations

- Synthetic benchmarks do not establish real-world capture performance.
- Live Windows capture has been verified, but live Linux verification remains outstanding.
- macOS testing is not yet available.
- Simulated adapter disconnection does not establish physical adapter-disconnection behaviour.
- Mocked Scapy initialization failures do not independently verify every real Npcap installation failure.
- Automatic capture reconnection has not been implemented or tested.
- Passing tests do not establish complete protocol compliance or eliminate all security risks.

These limitations should remain visible until addressed.

---