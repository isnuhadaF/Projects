# Test History

## 1. Purpose

This document maintains a chronological record of significant test executions during the development of the Packet Sniffer.

It records:

- Test milestones and their objectives.
- Test categories executed.
- Results and pass counts.
- Significant regression-testing outcomes.
- Outstanding testing limitations.

This history is reconstructed from recorded development sessions. Exact execution dates were not consistently recorded.

---

## 2. Test Execution History

### TEST-001 — Initial Test Architecture

**Phase:** Initial project restructuring  
**Scope:** Project-wide test suite  
**Result:** 135 passed

**Objective:**

Establish a structured test suite following the separation of core functionality, protocol parsing, capture handling, and integration tests.

**Outcome:**

- Initial regression baseline established.
- Test organisation and module boundaries validated.
- No failing tests reported in the recorded run.

---

### TEST-002 — Performance Test Validation

**Phase:** Performance testing implementation  
**Scope:** Performance test suite  
**Result:** 9 passed

**Objective:**

Validate packet-processing performance and resource behaviour under synthetic workloads.

**Areas examined:**

- Ordinary frame processing.
- Malformed frame processing.
- Mixed packet workloads.
- Large frame handling.
- Memory consumption.
- Bounded host tracking.

**Outcome:**

The performance tests passed. Benchmark measurements were recorded separately in the implementation history.

**Limitation:**

Synthetic benchmarks do not represent real-world capture throughput or operating-system capture-buffer behaviour.

---

### TEST-003 — Protocol Parser Validation

**Phase:** Protocol implementation and expansion  
**Scope:** Protocol parser tests  
**Result:** 85 passed

**Objective:**

Validate protocol parsing independently of the main packet-processing workflow.

**Areas examined:**

- Ethernet.
- ARP.
- IPv4.
- IPv6.
- IPv6 extension headers.
- TCP.
- UDP.
- ICMPv4.
- ICMPv6.

**Outcome:**

The recorded protocol test suite passed following the addition of ICMPv6 support and further IPv6 validation.

---

### TEST-004 — Packet Interpretation Regression Tests

**Phase:** Packet integration and IPv6 handling  
**Scope:** Packet unit tests  
**Result:** 30 passed

**Objective:**

Validate the integration of protocol parsers into the central `Packet` abstraction.

**Areas examined:**

- Protocol identification.
- Header interpretation.
- Fragment-aware transport parsing.
- Malformed packet handling.
- Packet summaries.

**Outcome:**

All recorded Packet tests passed.

---

### TEST-005 — Initial Full Regression Test

**Phase:** Current implementation baseline  
**Scope:** Complete test suite  
**Result:** 173 passed  
**Recorded execution time:** 3.92 seconds

**Objective:**

Verify that the implemented components work together without introducing regressions.

**Outcome:**

All 173 tests passed.

This execution established a full-suite regression baseline before pytest configuration isolation was implemented.

---

### TEST-006 — Full Regression Test After Configuration Isolation

**Phase:** Test infrastructure remediation  
**Scope:** Complete test suite

**Command:**

```powershell
python -m pytest -v
```

**Execution environment:**

- Platform: Windows
- Python: 3.14.0
- Pytest: 9.2.0
- Configuration: `pytest.ini`
- Test directory: `src/tests`
- Project root: `D:\Code\Projects\packet_sniffer`

**Results:**

- Tests collected: 173
- Passed: 173
- Failed: 0
- Execution time: 3.41 seconds

**Objective:**

Verify that the complete test suite passes after isolating pytest configuration from the parent project directory.

**Problem addressed:**

Pytest previously discovered a parent-level `pyproject.toml` instead of using an explicitly defined project-local configuration.

**Remediation:**

Created `pytest.ini` in the Packet Sniffer project root:

```ini
[pytest]
testpaths = src/tests
pythonpath = src
```

**Outcome:**

- Project-local pytest configuration successfully discovered.
- Test discovery restricted to `src/tests`.
- Python imports resolved through `src`.
- All 173 tests passed.
- No regression failures reported.

**Significance:**

Confirmed that the project can execute its complete test suite using an isolated and reproducible pytest configuration.

---

### TEST-007 — Platform Capture Backend Unit Tests

**Phase:** Capture reliability and platform abstraction  
**Scope:** Capture backend unit tests  
**Test directory:** `src/tests/unit/capture/`

**Command:**

```powershell
python -m pytest src/tests/unit/capture/ -v
```

**Initial recorded result:**

- Passed: 19
- Failed: 0

**Objective:**

Validate the behaviour of the platform-specific capture implementations and shared capture factory.

**Areas examined:**

- Requested network interface selection.
- Default interface selection.
- Empty capture reads.
- Frame conversion to bytes.
- Generator closure.
- Socket cleanup after capture errors.
- Windows and Linux backend selection.
- Unsupported platform handling.

**Outcome:**

- Windows capture unit tests passed.
- Linux capture unit tests passed.
- Shared capture factory tests passed.
- Socket cleanup behaviour was verified using mocks.

**Additional reliability coverage:**

A subsequent Windows capture test was added to simulate a network adapter disconnection.

The test verifies that an `OSError` raised during packet reception propagates while the capture socket is still closed.

**Limitation:**

These tests use mocked Scapy interfaces and sockets. They do not independently establish live capture reliability on every operating system.

Windows live capture had previously been verified. Linux live capture remains outstanding.

---

### TEST-008 — CLI Capture Initialization Failure

**Phase:** Capture reliability and application-level error handling  
**Scope:** Integration test  
**Test file:** `src/tests/integration/test_main.py`

**Test:** `test_main_reports_scapy_initialization_failure`

**Command:**

```powershell
python -m pytest src/tests/integration/test_main.py -v
```

**Results:**

- Passed: 1
- Failed: 0

**Objective:**

Verify that the application's entry point handles Scapy capture initialization failures and presents a clear error message instead of exposing an unhandled exception traceback.

**Problem identified:**

Scapy's `Scapy_Exception` is not a subclass of `OSError` or `ValueError`.

Consequently, the existing exception handler in `main.py` did not handle Scapy initialization failures.

**Remediation:**

Added an explicit import:

```python
from scapy.error import Scapy_Exception
```

Extended the capture exception handler:

```python
except (OSError, ValueError, Scapy_Exception) as error:
    sys.exit(f"Capture failed: {error}")
```

**Outcome:**

- Scapy initialization failures are now handled explicitly.
- The application exits with a descriptive capture-failure message.
- Unexpected programming exceptions are not broadly suppressed.
- The integration test passed.

**Full regression verification:**

Following this remediation, the complete project test suite was executed again.

**Command:**

```powershell
python -m pytest -v
```

**Results:**

- Passed: 185
- Failed: 0

**Significance:**

Validated the new application-level error-handling behaviour while confirming that the existing implementation remained regression-free.

---

## 3. Current Test Baseline

| Test category | Recorded result |
|---|---:|
| Initial full suite | 135 passed |
| Performance suite | 9 passed |
| Protocol suite | 85 passed |
| Packet unit tests | 30 passed |
| Previous full suite | 173 passed — 3.92 seconds |
| Full suite after configuration isolation | 173 passed — 3.41 seconds |
| Initial platform capture backend tests | 19 passed |
| Full suite after adapter-disconnection test | 184 passed |
| CLI initialization-failure integration test | 1 passed |
| Latest full regression suite | **185 passed — 0 failed** |

**Current regression baseline: 185 passed, 0 failed.**

**Important:** These results represent separate test executions at different development stages. They must not be added together to calculate the total number of unique tests.

The latest full-suite execution is the authoritative regression baseline until another complete test run is performed.

---

## 4. Outstanding Verification

The following areas require additional testing as development progresses:

- Live packet capture on Linux.
- macOS capture implementation and verification.
- Real-world capture throughput.
- Capture-buffer overflow and packet-loss behaviour.
- Long-running capture stability.
- Physical network adapter disconnection and recovery behaviour.
- Npcap availability and failure behaviour across different Windows environments.
- Capture restart and recovery behaviour using fresh capture sessions.

---

## 5. Testing Principles

The project follows these testing principles:

1. Test individual components independently before relying on integration results.
2. Use regression tests to protect previously implemented functionality.
3. Test failure paths, not just successful execution paths.
4. Verify resource cleanup when exceptions occur.
5. Distinguish mocked tests from actual operating-system verification.
6. Preserve historical test results and execution context.
7. Avoid treating synthetic performance results as proof of production performance.
8. Do not claim platform support without appropriate verification.

**Central principle:**

A passing unit test establishes the behaviour of the tested component under the conditions represented by that test. It does not automatically establish live operating-system behaviour, hardware reliability, or production performance.