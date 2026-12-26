# Packet Sniffer — Bugs and Remediations

**Document type:** Defect and remediation register  
**Status:** Living document  
**Project:** Packet Sniffer

---

## 1. Purpose

This document records defects, unexpected behaviour, test failures, their root causes, and the corrective actions taken during development.

The objective is to preserve engineering knowledge and prevent previously resolved defects from recurring.

A test failure is treated as an opportunity to examine an assumption, implementation, or architectural boundary.

## 2. Remediation Register

### REM-001: Capture Configuration Dependency

**Component:** Capture subsystem  
**Status:** Resolved

**Observed problem:**

The capture backend initially relied directly on Scapy's global configuration object. This made dependency substitution and isolated testing more difficult.

**Root cause:**

The external dependency was accessed through global state rather than being explicitly provided to the component.

**Remediation:**

Introduced constructor-based configuration injection. The capture backend now accepts a configuration object, allowing tests to provide substitutes.

**Verification:**

Capture-related tests passed using injected configuration.

**Lesson learned:**

Explicit dependencies improve isolation, testability, and control over component behaviour.

**Related decision:** ADR-010.

---

### REM-002: PyCharm Scapy Configuration Reference

**Component:** Windows capture backend  
**Status:** Resolved at implementation level

**Observed problem:**

PyCharm reported an unresolved reference associated with Scapy's `conf` object and suggested an unrelated `scrapy.config.conf` import.

The application tests nevertheless passed.

**Investigation:**

The warning was an IDE reference-resolution issue rather than evidence that the runtime import was failing.

**Remediation:**

The implementation retained the correct Scapy import:

`from scapy.all import conf`

The capture backend uses the injected configuration object instead of relying on a hard-coded global reference.

**Verification:**

Runtime capture tests passed, and live Windows capture was successfully verified.

**Lesson learned:**

IDE inspections and runtime behaviour are different forms of verification. An IDE warning should be investigated, not automatically treated as a runtime defect.

---

### REM-003: IPv6 ICMP Classification

**Component:** Packet coordinator  
**Status:** Resolved

**Observed problem:**

A Packet integration test for IPv6 ICMP classification failed.

The combined ICMP handling did not correctly distinguish ICMPv4 from ICMPv6.

**Root cause:**

The integration layer had not been fully updated to reflect the new protocol separation.

**Remediation:**

Updated Packet to distinguish:

- ICMPv4 using protocol identifier 1.
- ICMPv6 using protocol identifier 58.

The corresponding parser is now called separately.

**Verification:**

The affected Packet tests subsequently passed.

The combined Packet, ICMPv4, and ICMPv6 test execution reported 41 passing tests.

**Lesson learned:**

Introducing a new component is not sufficient. Every integration point must also be updated to reflect the new architecture.

---

### REM-004: IPv6 Fragment Interpretation

**Component:** Packet coordinator and IPv6 extension parser  
**Status:** Resolved for current fragment-handling requirements

**Observed risk:**

An IPv6 fragment may not contain a complete transport-layer header.

Attempting to parse incomplete fragments as complete TCP, UDP, or ICMPv6 messages could produce incorrect classifications.

**Investigation:**

Fragment metadata needed to be preserved during extension-header traversal and interpreted by Packet.

**Remediation:**

Introduced fragment-aware handling.

Transport parsing is skipped when the observed fragment is incomplete, including non-initial fragments and first fragments with additional fragments indicated.

**Verification:**

Dedicated extension-header and Packet integration tests cover fragment metadata and incomplete-fragment behaviour.

**Lesson learned:**

Protocol parsing must respect the boundaries of the captured data. Missing information must not be inferred.

---

### REM-005: IPv6 Extension-Header Validation

**Component:** IPv6 extension parser  
**Status:** Resolved for identified cases

**Observed problems:**

Extension-header parsing needed to account for malformed structures and protocol-specific constraints.

**Investigation:**

Tests were expanded to examine:

- Truncated extension headers.
- Invalid extension lengths.
- Invalid Authentication Header lengths.
- Nonzero reserved fragment fields.
- Incorrect Hop-by-Hop positioning.
- Non-initial fragments.

**Remediation:**

Added validation for:

- Header boundaries.
- Calculated header lengths.
- Reserved fragment fields.
- Hop-by-Hop positioning.

**Verification:**

The dedicated IPv6 extension-header test suite reported 18 passing tests.

**Lesson learned:**

A parser must validate not only whether enough bytes exist, but also whether the encoded structure is internally consistent.

---

### REM-006: Test Organisation

**Component:** Test architecture  
**Status:** Resolved

**Observed problem:**

There was uncertainty about whether Sniffer lifecycle tests belonged with core unit tests.

**Investigation:**

The tests exercised interactions between the Sniffer, packet source, interruption handling, and resource cleanup.

They were therefore testing component interactions rather than only isolated Sniffer behaviour.

**Remediation:**

Kept lifecycle tests in:

`tests/integration/test_sniffer.py`

Unit tests remained organised around individual components.

**Verification:**

The reorganised test suite executed successfully.

**Lesson learned:**

Test location should reflect the behaviour being verified, not merely the production module being tested.

---

### REM-007: Capture Cleanup Error Handling

**Component:** Sniffer lifecycle  
**Status:** Resolved

**Observed risk:**

A failure during resource cleanup could obscure the original exception raised during packet processing.

**Investigation:**

The lifecycle needed to handle two independent failure conditions:

1. Packet processing or capture failure.
2. Capture-source cleanup failure.

**Remediation:**

Introduced nested exception-handling and cleanup logic.

Cleanup failures are reported separately, preserving the original processing exception.

**Verification:**

Integration tests cover:

- Cleanup after successful processing.
- Cleanup after processing failure.
- Cleanup after keyboard interruption.
- Processing failure combined with cleanup failure.
- Cleanup error reporting.

**Additional capture backend verification:**

Platform capture unit tests were introduced to verify socket cleanup within the Windows and Linux capture implementations.

The tests cover:

- Generator closure.
- Capture errors.
- Empty reads.
- Adapter-disconnection simulation.
- Socket closure following an exception.

The adapter-disconnection test simulates an `OSError` during packet reception and verifies that the socket is closed.

**Recorded platform capture test result:**

- Passed: 19
- Failed: 0

A subsequent Windows adapter-disconnection test was added and verified through the full regression suite.

**Lesson learned:**

Error handling should preserve the most meaningful failure rather than allowing secondary cleanup failures to conceal the original problem.

Resource cleanup must also be verified at the layer where the resource is actually created and managed.

---

### REM-008: Pytest Configuration Isolation

**Component:** Development environment / test configuration  
**Status:** Resolved

**Observed problem:**

When running the test suite from the project source directory, pytest discovered the parent workspace configuration at:

`D:\Code\Projects\pyproject.toml`

This caused pytest to treat the parent workspace as the project root rather than recognising `packet_sniffer` as an independent project.

**Root cause:**

The `packet_sniffer` project did not have its own pytest configuration file.

Consequently, pytest searched parent directories and discovered the workspace-level `pyproject.toml`.

**Remediation:**

Created a project-level `pytest.ini` in the `packet_sniffer` root directory.

Configuration:

```ini
[pytest]
testpaths = src/tests
pythonpath = src
```

This establishes:

- `src/tests` as the project's test discovery directory.
- `src` as the Python import path.
- The `packet_sniffer` directory as the pytest project root.

**Verification:**

Executed the complete test suite from the project root:

```powershell
python -m pytest -v
```

Results:

- Root directory: `D:\Code\Projects\packet_sniffer`
- Configuration file: `pytest.ini`
- Tests collected: 173
- Tests passed: 173
- Tests failed: 0
- Execution time: 3.41 seconds

**Engineering lesson:**

A Python project should maintain explicit ownership of its test configuration, particularly when nested inside a larger workspace.

Project-level configuration improves test isolation, reproducibility, and portability while reducing unintended dependencies on parent workspace settings.

**Final outcome:**

**Resolved.** Pytest now recognises `packet_sniffer` as an independent project and executes its complete test suite successfully.

---

### REM-009: Scapy Capture Initialization Exception Handling

**Component:** Application entry point / capture initialization  
**File:** `main.py`  
**Status:** Resolved

**Observed problem:**

The application entry point was designed to catch capture-related errors and present them through a descriptive message:

`Capture failed: <error>`

However, a Scapy initialization failure raised an unhandled exception instead of being converted into the intended application-level error message.

**Investigation:**

The original exception handler caught:

- `OSError`
- `ValueError`

Scapy raises `Scapy_Exception` for certain initialization failures.

Investigation confirmed that `Scapy_Exception` does not inherit from either `OSError` or `ValueError`.

Consequently, the existing exception handler did not catch this exception type.

**Root cause:**

The application's exception handling did not account for Scapy's own exception hierarchy.

The capture backend could therefore report an initialization failure that bypassed the intended CLI error-handling mechanism.

**Remediation:**

Added an explicit import to `main.py`:

```python
from scapy.error import Scapy_Exception
```

Extended the exception handler:

```python
except (OSError, ValueError, Scapy_Exception) as error:
    sys.exit(f"Capture failed: {error}")
```

The handler now explicitly accounts for Scapy initialization exceptions without broadly suppressing unexpected programming errors.

**Regression test added:**

**File:** `src/tests/integration/test_main.py`

**Test:** `test_main_reports_scapy_initialization_failure`

The test replaces the capture initialization function with a controlled failure that raises:

```python
Scapy_Exception("Npcap initialization failed")
```

It then verifies that:

- The application catches the Scapy exception.
- The application exits through `SystemExit`.
- The exit message contains the expected capture failure description.

**Verification command:**

```powershell
python -m pytest src/tests/integration/test_main.py -v
```

**Integration test result:**

- Passed: 1
- Failed: 0

**Full regression verification:**

Following the remediation, the complete project test suite was executed:

```powershell
python -m pytest -v
```

Results:

- Tests passed: 185
- Tests failed: 0

**Final outcome:**

**Resolved.** Scapy initialization exceptions are now handled explicitly by the application entry point.

The integration test confirms the intended error-reporting behaviour, and the full regression suite confirms that the change did not introduce reported regressions.

**Known limitation:**

The integration test simulates an Npcap initialization failure by raising `Scapy_Exception`.

It does not establish that every possible real-world Npcap installation failure has been tested against a physically unavailable or misconfigured Npcap installation.

**Lesson learned:**

External libraries introduce their own exception hierarchies. Application-level error handling must account for the actual exceptions raised by dependencies rather than assuming that all operational failures inherit from standard operating-system exception classes.

Explicit exception handling also provides a useful boundary between expected operational failures and unexpected programming defects.

---

## 3. Regression Testing Principles

Every significant remediation should result in a regression test where practical.

The regression test should demonstrate that:

1. The original failure can be reproduced or its triggering condition represented.
2. The corrected implementation behaves as expected.
3. Related behaviour remains unaffected.

A remediation is not considered adequately verified merely because the application starts successfully.

## 4. Current Known Limitations

The following are outstanding engineering limitations, not necessarily confirmed defects.

| Area | Limitation |
|---|---|
| IPv6 | Jumbogram support is not implemented. |
| IPv6 | Comprehensive extension-header ordering validation remains incomplete. |
| Fragmentation | Packet reassembly is not implemented. |
| Protocol validation | Comprehensive checksum verification is not implemented. |
| Capture | Live Linux verification remains outstanding. |
| Platform support | macOS backend is not implemented. |
| Capture reliability | Actual physical adapter-disconnection and recovery behaviour require further live verification. |
| Capture reliability | Actual Npcap-unavailable behaviour has not been independently verified in a live environment. |

**Resolved configuration issue:** Pytest configuration is now isolated at the project level through `pytest.ini`.

These limitations should be addressed or explicitly accepted as the project evolves.

## 5. Future Remediation Entry Template

Use this structure for future defects:

### REM-XXX: [Defect Title]

**Date:**

**Component:**

**Status:** Open / Investigating / Resolved / Deferred

**Observed behaviour:**

**Expected behaviour:**

**Reproduction steps:**

**Investigation:**

**Root cause:**

**Remediation:**

**Regression test added:**

**Verification result:**

**Lesson learned:**

**Related architectural decision:**

**Related milestone:**

---

## 6. Maintenance Rules

- Record meaningful defects and unexpected behaviours.
- Distinguish confirmed root causes from suspected causes.
- Preserve the original failure description.
- Document the actual corrective change.
- Record the tests used to verify the correction.
- Never invent test results or