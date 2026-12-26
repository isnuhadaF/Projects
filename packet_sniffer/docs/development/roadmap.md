# Development Roadmap

## 1. Purpose

This roadmap records the current development status, outstanding engineering work, and planned improvements for the Packet Sniffer.

It provides direction for future development while distinguishing verified functionality from planned capabilities.

---

## 2. Current Project Status

**Current status:** Core implementation and initial testing completed.

**Latest recorded regression result:** 173 tests passed.

### Completed

| Component | Status |
|---|---|
| Project structure | Complete |
| Dedicated Python virtual environment | Complete |
| Packet abstraction | Complete |
| Sniffer abstraction | Complete |
| Capture interface | Complete |
| Windows capture backend | Implemented and live-tested |
| Linux capture backend | Implemented; live verification pending |
| Ethernet parsing | Complete |
| ARP parsing | Complete |
| IPv4 parsing | Complete |
| IPv6 parsing | Complete |
| IPv6 extension parsing | Initial implementation complete |
| TCP parsing | Complete |
| UDP parsing | Complete |
| ICMPv4 parsing | Complete |
| ICMPv6 parsing | Complete |
| Fragment-aware interpretation | Initial implementation complete |
| Defensive packet handling | Complete for implemented cases |
| Capture lifecycle handling | Complete |
| Bounded host tracking | Complete |
| Unit tests | Implemented |
| Integration tests | Implemented |
| Performance tests | Implemented |
| Initial documentation | Complete |

---

## 3. Immediate Priorities

### ROADMAP-002 â€” Verify Linux Live Capture

**Priority:** High  
**Status:** Pending

The Linux capture backend has been implemented but has not yet undergone recorded live verification.

**Objective:**
Verify capture functionality on a Linux environment.

**Expected outcome:**
- Successful interface selection.
- Successful raw Ethernet frame capture.
- Correct packet processing.
- Reliable shutdown and resource cleanup.

### ROADMAP-003 â€” Expand Real-World Performance Testing

**Priority:** Medium  
**Status:** Pending

Existing benchmarks use synthetic workloads.

**Objective:**
Measure behaviour under actual network traffic.

**Expected outcome:**
- Live processing throughput measurements.
- Memory monitoring over time.
- CPU utilisation measurements.
- Packet-loss observations.
- Long-running stability results.

---

## 4. Protocol and Parsing Improvements

### ROADMAP-004 â€” Comprehensive IPv6 Extension Validation

**Priority:** Medium  
**Status:** Planned

Expand validation of extension-header ordering, duplication, and unusual combinations.

### ROADMAP-005 â€” IPv6 Jumbogram Support

**Priority:** Low  
**Status:** Not implemented

Investigate and implement IPv6 jumbogram handling where appropriate.

### ROADMAP-006 â€” Packet Reassembly

**Priority:** Medium  
**Status:** Not implemented

Investigate IPv4 and IPv6 fragment reassembly.

Any implementation must include:
- Strict memory limits.
- Timeout handling.
- Fragment-count limits.
- Protection against resource exhaustion.
- Clear handling of incomplete fragment sets.

Reassembly must not compromise the reliability of ordinary packet processing.

---

## 5. Detection Improvements

### ROADMAP-007 â€” Expand Deterministic Detection Rules

**Priority:** High  
**Status:** Planned

Expand detection beyond the initial anomaly-handling capabilities.

Potential areas:
- Unusual protocol behaviour.
- Suspicious connection patterns.
- Abnormal packet rates.
- Unexpected communication patterns.
- Invalid or unusual header combinations.

### ROADMAP-008 â€” Adaptive Behaviour Baselines

**Priority:** Medium  
**Status:** Planned

Introduce statistical baselines after establishing reliable deterministic detection.

Potential capabilities:
- Host communication baselines.
- Protocol distribution baselines.
- Traffic-rate baselines.
- Time-based behavioural deviations.

Adaptive detection must remain explainable and should not automatically treat every deviation as malicious.

---

## 6. Platform Expansion

### ROADMAP-009 â€” macOS Capture Backend

**Priority:** Medium  
**Status:** Not implemented

Implement macOS support through the existing capture interface.

### ROADMAP-010 â€” Cross-Platform Regression Testing

**Priority:** Medium  
**Status:** Pending

Establish repeatable testing across supported operating systems.

Platform-specific behaviour must remain isolated from the core processing pipeline.

---

## 7. Active Capabilities

### ROADMAP-011 â€” Separate Active Network Operations

**Priority:** Future  
**Status:** Not implemented

Investigate optional active network capabilities as a separate subsystem.

Potential capabilities include:
- Explicitly authorised network probing.
- Controlled packet injection.
- Isolated testing workflows.

**Security requirements:**
- Explicit user authorisation.
- Defined target scope.
- Rate limits.
- Clear operational status.
- No silent activation.
- Separation from passive capture.

These capabilities must never become implicit behaviour of the primary `Packet` or `Sniffer` classes.

---

## 8. Storage and Evidence

### ROADMAP-012 â€” Persistent Event Storage

**Priority:** Future  
**Status:** Not implemented

Investigate structured storage for alerts and relevant packet metadata.

Potential requirements:
- Configurable retention.
- Integrity protection.
- Timestamp consistency.
- Efficient querying.
- Privacy-aware data minimisation.

### ROADMAP-013 â€” Evidence Export

**Priority:** Future  
**Status:** Not implemented

Investigate exporting relevant alerts and metadata for later investigation.

---

## 9. Roadmap Maintenance

The roadmap must be updated whenever:

1. A milestone is completed.
2. A planned capability is implemented.
3. A technical limitation is resolved.
4. A new engineering requirement is identified.
5. A previously planned capability is cancelled or redesigned.

A roadmap item should only be marked complete after implementation and appropriate verification.

**Important:** Planned work must not be represented as implemented functionality.
## Recently Completed

### Pytest Configuration Isolation

**Status:** Completed

- Added a project-local pytest.ini.
- Restricted test discovery to src/tests.
- Configured src as the Python import path.
- Verified the configuration through a complete regression run.

**Verification:** 173 passed, 0 failed in 3.41 seconds.

