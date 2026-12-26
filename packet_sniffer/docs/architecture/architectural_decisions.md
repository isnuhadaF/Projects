# Packet Sniffer — Architectural Decision Records

**Document type:** Architecture Decision Records (ADR)  
**Status:** Living document  
**Project:** Packet Sniffer

---

## 1. Purpose

This document records significant architectural and engineering decisions made during the development of Packet Sniffer.

Each decision records:

- The problem or requirement.
- The selected approach.
- Alternatives considered.
- The reasoning behind the decision.
- Consequences and trade-offs.

Decisions are preserved even when implementations evolve. Where a decision is superseded, its original reasoning should remain documented.

---

## ADR-001: Use a Modular Architecture

**Status:** Accepted

### Context

The application must support network capture, protocol parsing, detection, analysis, and potentially persistent storage.

Combining these responsibilities would make the application increasingly difficult to maintain and test.

### Decision

Separate the application into logical subsystems:

- Core.
- Capture.
- Protocols.
- Detection.
- Analysis.
- Storage.

### Alternatives Considered

1. Implement all functionality in a single module.
2. Separate functionality into independent modules and packages.

### Rationale

A modular architecture improves separation of concerns, maintainability, and testability.

It also allows individual subsystems to evolve without requiring extensive changes elsewhere.

### Consequences

- More files and package structure.
- Clearer component responsibilities.
- Easier isolated testing.
- Reduced coupling between subsystems.

---

## ADR-002: Maintain Two Primary Application Classes

**Status:** Accepted

### Context

The project requires a central abstraction for individual packets and another for coordinating the overall capture-processing lifecycle.

### Decision

Maintain two primary application classes:

- `Packet`
- `Sniffer`

Supporting classes and helper modules are permitted where they provide clearly defined responsibilities.

### Rationale

`Packet` represents an individual captured frame after interpretation.

`Sniffer` coordinates the broader application workflow.

This distinction prevents packet interpretation from becoming entangled with capture lifecycle management.

### Consequences

- Packet-level behaviour can be tested independently.
- Sniffer lifecycle can be tested independently.
- Supporting functionality can be delegated to specialised modules.

---

## ADR-003: Abstract Platform-Specific Packet Capture

**Status:** Accepted

### Context

Windows and Linux use different underlying mechanisms for network packet capture.

The core application should not need to understand these operating-system differences.

### Decision

Introduce a shared `CaptureInterface` and separate platform-specific implementations.

Current implementations:

- `WindowsCapture`
- `LinuxCapture`

A central capture module selects the appropriate backend.

### Alternatives Considered

1. Place platform-specific capture logic directly inside Sniffer.
2. Use one capture implementation with operating-system conditionals throughout.
3. Use separate implementations behind a common interface.

### Rationale

The shared interface provides a consistent contract while allowing platform-specific implementation details to remain isolated.

### Consequences

- Easier platform expansion.
- Improved test isolation.
- Additional abstraction and implementation files.
- macOS can be introduced without redesigning the core capture workflow.

---

## ADR-004: Use Raw Ethernet Frames as the Capture Interface Contract

**Status:** Accepted

### Context

The capture subsystem must provide information to the protocol parsing subsystem without becoming responsible for interpreting every supported protocol.

### Decision

Capture backends yield raw Ethernet frames as `bytes`.

### Rationale

Raw frames preserve the original captured representation and allow protocol interpretation to remain independent of the capture mechanism.

### Consequences

- Protocol parsing is independent of Scapy's packet-layer abstractions.
- Parsers can be tested using synthetic byte sequences.
- The application controls its own parsing and validation behaviour.
- Capture backends remain relatively simple.

---

## ADR-005: Use Independent Protocol Parsers

**Status:** Accepted

### Context

Supporting multiple network protocols requires different parsing and validation rules.

A single large parser would introduce unnecessary complexity.

### Decision

Implement individual protocol parsers under `packet_sniffer/protocols/`.

Each parser is responsible for extracting and validating its own protocol structure.

### Rationale

This approach creates smaller, independently testable components.

It also makes protocol-specific defects easier to isolate.

### Consequences

- Additional modules and interfaces.
- More granular unit tests.
- Easier introduction of additional protocols.
- Packet coordinates the parsers rather than duplicating their logic.

---

## ADR-006: Use Dataclasses for Parsed Protocol Structures

**Status:** Accepted

### Context

Protocol parsers need to return structured information to the rest of the application.

Unstructured dictionaries would make field expectations less explicit.

### Decision

Use Python dataclasses to represent parsed protocol structures.

Where appropriate, use:

- `frozen=True`
- `slots=True`

### Rationale

Dataclasses provide explicit fields, readable representations, and convenient construction.

Immutability also reduces accidental modification of parsed header information.

### Consequences

- More predictable parser outputs.
- Clearer field definitions.
- Reduced accidental mutation.
- Slightly more explicit model definitions.

---

## ADR-007: Use Defensive Protocol Parsing

**Status:** Accepted

### Context

Captured network traffic is untrusted.

Malformed packets may contain incorrect lengths, unsupported structures, or truncated headers.

### Decision

Protocol parsers validate structural boundaries before extracting fields.

Invalid structures raise `ValueError`, allowing the Packet coordinator to classify the frame as malformed.

### Rationale

Defensive parsing reduces the likelihood that malformed traffic will cause uncontrolled application failures.

### Consequences

- More validation logic.
- Additional edge-case tests.
- Explicit malformed-packet classification.
- Greater confidence when processing untrusted input.

---

## ADR-008: Separate IPv6 Base Parsing from Extension-Header Traversal

**Status:** Accepted

### Context

IPv6 packets can contain extension headers between the base header and the upper-layer protocol.

Embedding all extension traversal logic inside the IPv6 base parser would combine two distinct responsibilities.

### Decision

Use:

- `ipv6.py` for IPv6 base-header parsing.
- `ipv6_extensions.py` for extension-header traversal.

### Rationale

The IPv6 base header and extension chain represent separate parsing responsibilities.

Separating them simplifies testing and makes extension handling easier to evolve.

### Consequences

- An additional parsing stage.
- Independent extension-header tests.
- Explicit handling of fragment metadata.
- Improved visibility into unsupported or opaque encapsulations.

---

## ADR-009: Do Not Parse Incomplete Fragments as Complete Transport Segments

**Status:** Accepted

### Context

Fragmented IP packets may not contain a complete transport-layer header or payload.

Attempting to parse every fragment as a complete TCP, UDP, or ICMP message can produce incorrect classifications.

### Decision

The Packet coordinator avoids transport-layer parsing when the observed fragment is incomplete.

This applies to IPv4 fragments and relevant IPv6 fragments.

### Rationale

A parser should not infer information that is absent from the captured fragment.

Correct classification is preferable to misleading partial interpretation.

### Consequences

- Some transport information remains unavailable until future reassembly support exists.
- Fragmented traffic is handled more conservatively.
- Packet reassembly remains a separate future capability.

---

## ADR-010: Inject External Capture Configuration

**Status:** Accepted

### Context

The capture implementation initially relied on Scapy's global configuration object.

This made isolated testing and dependency substitution more difficult.

### Decision

Allow the capture backend to receive its configuration object through its constructor.

For example:

`WindowsCapture(index=index, config=conf)`

### Rationale

Dependency injection makes external dependencies explicit and allows tests to supply controlled substitutes.

It also reduces reliance on hard-coded global state.

### Consequences

- Easier mocking and testing.
- More predictable component behaviour.
- Slightly more explicit constructors.
- Better isolation from external library configuration.

---

## ADR-011: Use Lazy Imports for Platform-Specific Backends

**Status:** Accepted

### Context

The application supports different operating systems.

Importing every platform-specific implementation unconditionally can introduce unnecessary platform dependencies.

### Decision

Import the relevant capture backend only when the operating system selects it.

### Rationale

Lazy imports isolate platform-specific dependencies and reduce unnecessary module loading.

### Consequences

- Cleaner platform boundaries.
- Reduced risk of irrelevant platform imports.
- Errors from unsupported platform functionality occur when that functionality is requested.

---

## ADR-012: Use Deterministic Capture Resource Cleanup

**Status:** Accepted

### Context

Capture sockets and other resources must be released when packet processing finishes, fails, or is interrupted.

Cleanup errors must not conceal the original processing failure.

### Decision

Use nested `try/finally` handling in the Sniffer lifecycle.

The capture source is closed where a callable `close()` method exists.

Cleanup errors are reported separately.

### Rationale

Resource management must remain reliable regardless of how packet processing terminates.

Preserving the original exception also improves debugging.

### Consequences

- More explicit lifecycle handling.
- Reliable cleanup after interruptions.
- Improved error visibility.
- Additional integration tests for failure scenarios.

---

## ADR-013: Keep Passive Observation as the Default Operating Mode

**Status:** Accepted

### Context

The primary purpose of Packet Sniffer is to observe network traffic without unnecessarily interacting with monitored systems.

### Decision

Passive capture is the default operating model.

Active operations are treated as separate auxiliary capabilities.

### Rationale

Passive observation reduces unintended network interference and provides a predictable baseline for traffic analysis.

### Consequences

- Capture and active operations remain separate.
- Future active functionality requires explicit authorisation.
- The core capture workflow remains focused on observation.

---

## ADR-014: Do Not Display Packet Payloads by Default

**Status:** Accepted

### Context

Network payloads may contain sensitive information.

Displaying payloads unnecessarily increases privacy and information-disclosure risks.

### Decision

Default packet summaries expose relevant metadata rather than payload contents.

### Rationale

Most initial traffic classification and anomaly-detection objectives can be pursued using packet metadata.

### Consequences

- Reduced accidental exposure of sensitive data.
- Simpler packet summaries.
- Payload inspection requires a separate, deliberate design decision.

---

## ADR-015: Use a Dedicated Virtual Environment

**Status:** Accepted

### Context

The project relies on external Python dependencies.

Installing dependencies globally can create conflicts with other projects.

### Decision

Maintain a project-specific Python virtual environment.

### Rationale

Dependency isolation improves reproducibility and reduces interference between projects.

### Consequences

- Dependencies are managed independently.
- Development environments are easier to recreate.
- Environment setup becomes an explicit operational requirement.

---

## ADR-016: Maintain Separate Unit, Integration, and Performance Tests

**Status:** Accepted

### Context

Different testing objectives require different levels of isolation and execution.

Protocol parsing, application lifecycle, and throughput should not be treated as identical testing concerns.

### Decision

Organise tests into separate categories:

- Unit tests.
- Integration tests.
- Performance tests.

### Rationale

This separation makes test intent clearer and helps identify the source of regressions.

### Consequences

- More structured test organisation.
- Easier targeted test execution.
- Better separation of correctness and performance verification.

---

## 3. Decision Maintenance

New architectural decisions should be added when they materially affect:

- Component responsibilities.
- Dependency relationships.
- Platform support.
- Protocol interpretation.
- Security boundaries.
- Resource management.
- Testing strategy.
- Performance characteristics.

When an existing decision changes, retain the original record and document the replacement decision.

A decision should not be rewritten merely because its implementation has evolved.