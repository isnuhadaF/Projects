# Packet Sniffer Documentation

## 1. Project Overview

Packet Sniffer is a cross-platform network monitoring application designed to observe network traffic, interpret protocol behaviour, identify anomalies, and preserve relevant evidence.

The project prioritises:

- Passive network observation.
- Modular architecture.
- Defensive packet parsing.
- Predictable error handling.
- Resource management.
- Automated testing.
- Cross-platform compatibility.

**Core principle:**

> Observe first. Establish normal behaviour. Detect deviations. Preserve evidence. Never interfere with the network by default.

---

## 2. Documentation Structure

```text
docs/
│
├── README.md
├── requirements.md
├── threat_model.md
│
├── architecture/
│   ├── system_overview.md
│   └── architectural_decisions.md
│
├── development/
│   ├── milestones.md
│   ├── implementation_log.md
│   ├── lessons_learned.md
│   ├── roadmap.md
│   └── workflow.md
│
├── testing/
│   ├── testing_strategy.md
│   ├── test_history.md
│   ├── bugs_and_remediations.md
│   └── performance_benchmarks.md
│
└── operations/
    ├── installation_and_setup.md
    └── platform_support.md
```

---

## 3. Documentation Directory

### Project Foundations

| Document | Purpose |
|---|---|
| [requirements.md](requirements.md) | Functional and non-functional requirements |
| [threat_model.md](threat_model.md) | Security objectives, threats, mitigations, and limitations |

### Architecture

| Document | Purpose |
|---|---|
| [system_overview.md](architecture/system_overview.md) | System architecture, components, and processing flow |
| [architectural_decisions.md](architecture/architectural_decisions.md) | Architectural Decision Records and their rationale |

### Development

| Document | Purpose |
|---|---|
| [milestones.md](development/milestones.md) | Completed development milestones |
| [implementation_log.md](development/implementation_log.md) | Implementation history and significant changes |
| [lessons_learned.md](development/lessons_learned.md) | Engineering lessons and principles |
| [roadmap.md](development/roadmap.md) | Outstanding work and future development |
| [workflow.md](development/workflow.md) | Human–AI collaboration, development methodology, and verification workflow |

### Testing

| Document | Purpose |
|---|---|
| [testing_strategy.md](testing/testing_strategy.md) | Testing approach and verification strategy |
| [test_history.md](testing/test_history.md) | Recorded test executions and results |
| [bugs_and_remediations.md](testing/bugs_and_remediations.md) | Recorded issues and corrective actions |
| [performance_benchmarks.md](testing/performance_benchmarks.md) | Performance measurements and limitations |

### Operations

| Document | Purpose |
|---|---|
| [installation_and_setup.md](operations/installation_and_setup.md) | Development environment installation and configuration |
| [platform_support.md](operations/platform_support.md) | Operating-system implementation and verification status |

---

## 4. Current Development Status

The project has completed its initial core implementation and testing phase.

### Implemented

- Packet and Sniffer abstractions.
- Platform-specific capture architecture.
- Windows and Linux capture backends.
- Ethernet and major network protocol parsers.
- Initial IPv6 extension-header handling.
- Fragment-aware packet interpretation.
- Defensive parsing and error handling.
- Capture lifecycle management.
- Bounded host tracking.
- Unit, integration, and performance tests.

### Platform Verification

| Platform | Status |
|---|---|
| Windows | Implemented and live-tested |
| Linux | Implemented; live verification pending |
| macOS | Planned |

### Latest Recorded Test Baseline

**173 tests passed in 3.92 seconds.**
