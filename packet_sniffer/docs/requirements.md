# Packet Sniffer — Requirements Specification

**Document type:** Software Requirements Specification  
**Status:** Initial baseline  
**Project:** Packet Sniffer

---

## 1. Purpose

This document defines the functional and non-functional requirements of Packet Sniffer.

It establishes the expected system behaviour, technical constraints, supported capabilities, and future development objectives.

Requirements should guide implementation, testing, and architectural decisions.

## 2. Project Scope

Packet Sniffer is a network traffic observation and analysis application.

Its primary responsibility is to capture network packets, interpret supported protocols, and identify potentially unusual network behaviour.

The initial implementation targets Windows and Linux.

Future platform support may include macOS.

Active network operations, including authorised probing and packet injection, are considered separate auxiliary capabilities. They must not compromise the passive capture subsystem.

## 3. Functional Requirements

### FR-01: Network Packet Capture

The system shall capture network traffic from a user-selected network interface.

### FR-02: Passive Operation

The default operating mode shall observe network traffic without generating unsolicited network traffic.

Passive operation shall not initiate scans, probes, injections, or connections.

### FR-03: Platform Abstraction

The system shall isolate platform-specific capture implementations behind a shared interface.

Initial supported platforms:

- Windows
- Linux

macOS support is a future objective.

### FR-04: Ethernet Parsing

The system shall identify and extract Ethernet frame information, including:

- Source MAC address.
- Destination MAC address.
- EtherType.
- Frame payload.

### FR-05: ARP Parsing

The system shall parse supported Ethernet/IPv4 ARP messages and extract sender and target addressing information.

### FR-06: IPv4 Parsing

The system shall extract and validate:

- Source and destination addresses.
- Header length.
- Total length.
- TTL.
- Protocol identifier.
- Identification.
- Fragmentation flags and offset.
- Header options.

### FR-07: IPv6 Parsing

The system shall extract and validate:

- Source and destination addresses.
- Traffic class.
- Flow label.
- Payload length.
- Next Header value.
- Hop limit.

### FR-08: IPv6 Extension Headers

The system shall support traversal of the following IPv6 extension headers:

- Hop-by-Hop Options.
- Routing.
- Fragment.
- Authentication Header.
- Destination Options.

Unsupported or opaque encapsulations shall not be incorrectly interpreted as supported transport protocols.

### FR-09: Transport Protocol Parsing

The system shall support:

- TCP.
- UDP.
- ICMPv4.
- ICMPv6.

Relevant header information shall be extracted without unnecessarily exposing packet payloads.

### FR-10: Fragment Handling

The system shall recognise fragmented IPv4 and IPv6 traffic.

Incomplete fragments shall not be incorrectly interpreted as complete transport-layer messages.

### FR-11: Malformed Packet Handling

The system shall detect malformed or truncated supported protocol structures.

Malformed packets shall not crash the application.

### FR-12: Packet Classification

The system shall classify captured packets according to their recognised protocol or packet type.

Unsupported protocols shall remain identifiable as unrecognised or other traffic rather than automatically being classified as malformed.

### FR-13: Traffic Analysis

The system shall support analysis of observed network behaviour.

Future detection capabilities may include:

- Unusual traffic frequency.
- Unexpected communication patterns.
- Unusual host behaviour.
- Protocol anomalies.
- Statistical deviations from established baselines.

### FR-14: Alerting

The system shall provide a mechanism for reporting detected anomalies.

Alerts should communicate relevant information without unnecessarily exposing sensitive packet contents.

### FR-15: Resource Management

The system shall release capture resources when processing completes, encounters an exception, or is interrupted.

Cleanup failures shall not silently replace or obscure the original processing error.

## 4. Non-Functional Requirements

### NFR-01: Reliability

The application shall handle malformed input, capture failures, and unexpected interruptions predictably.

### NFR-02: Performance

Packet processing should minimise unnecessary allocations and avoid expensive operations in the critical capture-processing path.

Performance must be measured using repeatable benchmarks.

### NFR-03: Memory Management

The application shall avoid unbounded memory growth when tracking hosts, events, or other observed network information.

### NFR-04: Modularity

Capture, protocol parsing, detection, analysis, and storage responsibilities shall remain logically separated.

### NFR-05: Testability

Components shall be designed to support isolated unit testing and integration testing.

External dependencies should be injectable where appropriate.

### NFR-06: Portability

Platform-specific functionality shall be isolated to minimise operating-system dependencies in the core application.

### NFR-07: Security

The application shall treat captured network data as untrusted input.

Parsers shall validate structural boundaries before accessing packet fields.

### NFR-08: Privacy

Packet payloads shall not be displayed by default.

The application shall favour metadata-based analysis where possible.

### NFR-09: Maintainability

Significant implementation decisions, test remediations, milestones, and lessons learned shall be documented.

### NFR-10: Observability

The application shall provide useful operational information, including packet counts, errors, and relevant detection results.

## 5. Future Requirements

The following capabilities are not part of the current baseline implementation.

| ID | Planned capability |
|---|---|
| FUT-01 | macOS packet capture backend. |
| FUT-02 | Adaptive and statistical traffic baselines. |
| FUT-03 | Advanced anomaly detection. |
| FUT-04 | Persistent event and evidence storage. |
| FUT-05 | Packet reassembly where appropriate. |
| FUT-06 | Authorised active network probing. |
| FUT-07 | Authorised packet injection in a separate auxiliary subsystem. |
| FUT-08 | Advanced reporting and traffic visualisation. |

Active capabilities must have explicit authorisation, defined scope, and appropriate safety controls.

## 6. Acceptance Principles

A requirement is not considered complete merely because its implementation exists.

Completion should be supported by appropriate evidence, such as:

- Unit tests.
- Integration tests.
- Performance measurements.
- Manual verification.
- Documented limitations.

Where a requirement has not yet been implemented or verified, its status must remain explicit.

## 7. Requirement Maintenance

Requirements may evolve as the project develops.

Changes should be documented with:

1. The requirement being introduced or modified.
2. The reason for the change.
3. Its architectural implications.
4. The tests or verification needed.
5. Its implementation status.