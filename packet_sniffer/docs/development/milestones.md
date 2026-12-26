# Packet Sniffer — Development Milestones

**Document type:** Development milestone register  
**Status:** Living document  
**Project:** Packet Sniffer

---

## 1. Purpose

This document records significant milestones achieved during the development of Packet Sniffer.

Each milestone describes:

- The objective.
- The work completed.
- The engineering significance.
- The verification performed.
- Remaining limitations.

Milestones provide a historical record of project progress and help establish a clear development trajectory.

---

## 2. Milestone Register

### M-001: Project Foundation

**Status:** Completed

**Objective:** Establish the initial Python project and development environment.

**Achievements:**
- Created the project structure.
- Established the Python package organisation.
- Configured a dedicated virtual environment.
- Installed the required dependencies.
- Established the initial testing environment.

**Engineering significance:**

Provided an isolated and organised foundation for incremental development.

---

### M-002: Core Application Structure

**Status:** Completed

**Objective:** Establish the two primary application components.

**Achievements:**
- Implemented `Packet`.
- Implemented `Sniffer`.
- Established responsibilities for packet interpretation and capture lifecycle management.
- Introduced the initial detection integration.

**Engineering significance:**

Established the central application abstractions around which additional functionality could be developed.

---

### M-003: Capture Abstraction

**Status:** Completed

**Objective:** Separate packet acquisition from operating-system-specific implementation details.

**Achievements:**
- Introduced `CaptureInterface`.
- Implemented `WindowsCapture`.
- Implemented `LinuxCapture`.
- Introduced platform-based backend selection.
- Added dependency injection for capture configuration.
- Implemented lazy imports for platform-specific backends.

**Verification:**
- Capture-related tests passed.
- Live Windows packet capture was verified using Scapy and Npcap.
- The Windows backend successfully captured traffic from the selected Wi-Fi adapter.

**Engineering significance:**

Established a common capture contract and created a foundation for future platform expansion.

**Remaining work:**
- Live Linux verification.
- macOS backend implementation.

---

### M-004: Initial Protocol Parsing

**Status:** Completed

**Objective:** Introduce independent protocol parsers.

**Achievements:**
- Ethernet parsing.
- ARP parsing.
- IPv4 parsing.
- TCP parsing.
- UDP parsing.
- ICMPv4 parsing.

**Engineering significance:**

Moved protocol interpretation into dedicated modules, reducing the responsibility of the Packet coordinator.

**Verification:**

Protocol-specific unit tests were introduced to validate normal and malformed packet structures.

---

### M-005: IPv6 Protocol Support

**Status:** Completed

**Objective:** Extend packet interpretation to IPv6 traffic.

**Achievements:**
- Implemented IPv6 base-header parsing.
- Implemented ICMPv6 parsing.
- Introduced IPv6 extension-header traversal.
- Added support for Hop-by-Hop, Routing, Fragment, Authentication, and Destination Options headers.
- Added fragment metadata extraction.
- Added validation for reserved fragment fields.
- Added validation for Hop-by-Hop header positioning.
- Preserved ESP as opaque data.

**Engineering significance:**

Expanded protocol support while keeping IPv6 base parsing separate from extension-header traversal.

**Verification:**

Dedicated unit tests cover extension traversal, malformed structures, fragment handling, and unsupported encapsulations.

**Known limitations:**
- IPv6 jumbograms are not implemented.
- Packet reassembly is not implemented.
- Comprehensive extension-header ordering validation remains future work.

---

### M-006: Fragment-Aware Packet Interpretation

**Status:** Completed

**Objective:** Prevent incomplete IP fragments from being interpreted as complete transport-layer packets.

**Achievements:**
- Added IPv4 fragment-aware handling.
- Added IPv6 fragment-aware handling.
- Prevented transport parsing of incomplete fragmented traffic.
- Preserved fragment information through the IPv6 extension parser.

**Engineering significance:**

Improved classification correctness by avoiding assumptions about transport headers that may not be present in an individual fragment.

---

### M-007: Sniffer Lifecycle Reliability

**Status:** Completed

**Objective:** Improve capture-source cleanup and exception handling.

**Achievements:**
- Added deterministic cleanup.
- Handled normal completion.
- Handled processing exceptions.
- Handled keyboard interruption.
- Preserved original processing errors when cleanup also failed.
- Reported cleanup errors independently.

**Verification:**

Integration tests cover:
- Successful cleanup.
- Cleanup after processing errors.
- Cleanup after keyboard interruption.
- Simultaneous processing and cleanup failures.
- Cleanup error reporting.

**Engineering significance:**

Established predictable resource management and improved reliability under failure conditions.

---

### M-008: Test Architecture and Regression Coverage

**Status:** Completed

**Objective:** Establish a structured testing system.

**Achievements:**
- Organised unit tests by component.
- Separated integration tests.
- Established performance tests.
- Added test package initialisation files.
- Expanded protocol-specific test coverage.
- Added regression tests for identified defects.

**Verification:**

The latest recorded complete test execution reported:

**185 passed, 0 failed.**

**Engineering significance:**

Established a substantial automated regression suite supporting incremental development.

---

### M-009: Performance and Resource Testing

**Status:** Completed

**Objective:** Establish initial performance measurements using synthetic traffic.

**Achievements:**
- Tested 100,000 ordinary synthetic frames.
- Tested 100,000 alert-generating malformed frames.
- Tested mixed ordinary and malformed traffic.
- Measured memory behaviour.
- Tested bounded host tracking.
- Tested large Ethernet frames.
- Tested truncated IPv4 packets.

**Recorded results:**

| Measurement | Result |
|---|---:|
| Ordinary synthetic frames | ~2,126,524 packets/sec |
| Malformed synthetic frames | ~1,592,232 packets/sec |
| Mixed synthetic traffic | ~1,799,001 frames/sec |
| Ordinary-frame memory peak | 760 bytes |
| Unique-host tracking peak | ~1.92 MB |
| Host tracking limit | 4,096 |

**Engineering significance:**

Provided an initial performance baseline and verified that host tracking has a defined memory bound.

**Important limitation:**

These are synthetic benchmark results. They do not represent real-world capture throughput, operating-system buffering, Npcap overhead, or storage performance.

---

## M-010 — Test Configuration Isolation

**Status:** Completed

### Objective

Ensure the packet sniffer project uses its own pytest configuration rather than inheriting configuration from a parent directory.

### Problem Identified

Running pytest from within the project exposed an environment issue: pytest discovered `D:\Code\Projects\pyproject.toml` as its configuration root.

That file contained project metadata and dependencies but no pytest configuration. This meant test discovery and execution were not explicitly isolated to the packet sniffer project.

### Implementation

Created `pytest.ini` in the project root:

```ini
[pytest]
testpaths = src/tests
pythonpath = src
```

This establishes:
- The project root as the pytest configuration root.
- `src/tests` as the test discovery directory.
- `src` as the Python import path.

### Verification

Executed the complete test suite from the project root.

**Historical result:**
- Root directory: `D:\Code\Projects\packet_sniffer`
- Configuration: `pytest.ini`
- Test directory: `src/tests`
- Tests collected: 173
- Tests passed: 173
- Failures: 0
- Execution time: 3.41 seconds

### Engineering Lessons

- Test configuration should be explicit and project-local.
- Repository boundaries should be respected by development tools.
- Reproducible test execution is part of project reliability.
- Environment-related problems should be distinguished from application defects.

### Outcome

The project now has an isolated pytest configuration. Test discovery and execution are predictable when pytest is run from the project root.

---

### M-011: Capture Backend Reliability and Initialization Error Handling

**Status:** Completed

**Objective:**

Improve capture failure handling, verify resource cleanup during capture errors, and ensure expected initialization failures are reported clearly.

**Achievements:**

- Added a Windows capture test simulating a network adapter disconnection.
- Verified that the capture socket is closed when the simulated disconnection raises an `OSError`.
- Investigated Scapy's capture initialization and exception behaviour.
- Identified that `Scapy_Exception` does not inherit from `OSError` or `ValueError`.
- Extended the CLI exception handling to include `Scapy_Exception`.
- Added an integration regression test for Scapy capture initialization failure.
- Preserved the existing fail-fast behaviour rather than introducing automatic reconnection.
- Confirmed that capture-source cleanup and exception propagation remain covered by the existing Sniffer tests.

**Verification:**

Windows capture disconnection test:
- Simulated an adapter-disconnection error.
- Verified that the socket's `close()` method was called.

CLI integration test:
- Test: `test_main_reports_scapy_initialization_failure`
- File: `src/tests/integration/test_main.py`
- Simulated a Scapy initialization exception.
- Verified that the CLI reports the failure as a capture error rather than exposing an unhandled exception.

**Latest complete test-suite result:**

- Tests passed: 185
- Failures: 0

**Engineering significance:**

Improved failure visibility and resource-management confidence.

The application now explicitly handles a known category of capture initialization failure while preserving unexpected exceptions for investigation.

This reinforces an important reliability principle: expected operational failures should be reported clearly, while unexpected programming failures should not be silently concealed.

**Remaining limitations:**

- The adapter-disconnection test simulates an `OSError`; physical adapter disconnection has not been independently verified.
- Actual Npcap-unavailable behaviour has not been independently verified in a live environment.
- Automatic capture reconnection is not implemented.
- Live Linux capture verification remains outstanding.

---

## 3. Current Project Position

The project has completed its foundational capture, protocol parsing, lifecycle reliability, initial performance-testing, and capture error-handling phases.

The current architecture provides a foundation for more advanced traffic analysis.

### Established capabilities

- Windows capture.
- Linux capture backend.
- Ethernet and ARP parsing.
- IPv4 and IPv6 parsing.
- IPv6 extension-header traversal.
- TCP, UDP, ICMPv4, and ICMPv6 parsing.
- Fragment-aware interpretation.
- Malformed packet classification.
- Capture lifecycle management.
- Capture initialization error reporting.
- Initial deterministic detection.
- Automated unit, integration, and performance testing.
- Project-local pytest configuration.

### Current verification baseline

**185 passed, 0 failed.**

This represents the latest recorded complete test-suite execution.

### Next development areas

1. Improve protocol validation and edge-case coverage.
2. Verify Linux capture in a live environment.
3. Strengthen detection capabilities.
4. Introduce structured event and evidence handling.
5. Develop statistical traffic baselines.
6. Establish persistent storage requirements.
7. Investigate macOS support.
8. Further investigate live capture failure and recovery behaviour.

---

## 4. Milestone Maintenance

A milestone should be marked completed only when its implementation and appropriate verification have been performed.

Future milestones should receive unique identifiers.

If a milestone is revised, preserve its original record and document the additional work separately.

Test counts and performance measurements should reflect actual recorded executions rather than estimates.