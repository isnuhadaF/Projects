# Packet Sniffer — System Architecture Overview

**Document type:** Architecture documentation  
**Status:** Current implementation baseline  
**Project:** Packet Sniffer

---

## 1. Architectural Overview

Packet Sniffer follows a modular architecture that separates network capture, protocol parsing, packet coordination, detection, analysis, and storage.

The architecture is designed to minimise coupling between components while allowing individual subsystems to evolve independently.

The central design principle is:

**Each component should have one clearly defined responsibility.**

## 2. Architectural Layers

### 2.1 Capture Layer

**Location:** `packet_sniffer/capture/`

Responsible for acquiring raw Ethernet frames from network interfaces.

Components:

- `interface.py` — defines the shared capture interface.
- `windows.py` — Windows capture implementation using Scapy and Npcap.
- `linux.py` — Linux capture implementation using Scapy and PF_PACKET.
- `capture.py` — selects the appropriate platform backend.

The capture layer abstracts operating-system-specific behaviour from the rest of the application.

It yields raw frame bytes rather than interpreting protocol contents.

### 2.2 Core Layer

**Location:** `packet_sniffer/core/`

Contains the primary application components.

**Packet**

Responsible for coordinating protocol parsing for an individual captured frame.

It delegates protocol-specific interpretation to the relevant parser and exposes structured packet information.

**Sniffer**

Responsible for coordinating the capture-processing lifecycle.

Its responsibilities include:

- Consuming captured frames.
- Creating Packet instances.
- Passing packets to the detection subsystem.
- Displaying summaries and alerts.
- Tracking processed packet counts.
- Managing capture-source cleanup.

The Packet and Sniffer classes are the two primary application components.

### 2.3 Protocol Layer

**Location:** `packet_sniffer/protocols/`

Contains independent protocol parsers.

Implemented parsers:

| Module | Responsibility |
|---|---|
| `ethernet.py` | Ethernet frame parsing |
| `arp.py` | ARP message parsing |
| `ipv4.py` | IPv4 header parsing |
| `ipv6.py` | IPv6 base-header parsing |
| `ipv6_extensions.py` | IPv6 extension-header traversal |
| `tcp.py` | TCP segment parsing |
| `udp.py` | UDP datagram parsing |
| `icmp.py` | ICMPv4 message parsing |
| `icmpv6.py` | ICMPv6 message parsing |

Protocol parsers are responsible for interpreting their respective structures and validating their boundaries.

They do not control packet capture or application lifecycle.

### 2.4 Detection Layer

**Location:** `packet_sniffer/detection/`

Responsible for evaluating structured packet information and identifying potentially unusual behaviour.

The current implementation includes deterministic detection and bounded host tracking.

Future development will expand this subsystem with additional detection rules and statistical baselines.

### 2.5 Analysis Layer

**Location:** `packet_sniffer/analysis/`

Reserved for higher-level analysis of observed traffic.

Future responsibilities may include:

- Traffic behaviour analysis.
- Communication-pattern analysis.
- Statistical baselines.
- Trend identification.

### 2.6 Storage Layer

**Location:** `packet_sniffer/storage/`

Reserved for persistence of relevant application information.

Potential future responsibilities include:

- Alert persistence.
- Event records.
- Investigation evidence.
- Historical traffic metadata.

Persistent storage must incorporate appropriate privacy, retention, and integrity controls.

## 3. Packet Processing Flow

The current processing flow is:

1. The application selects a capture backend based on the operating system.
2. The capture backend opens the selected network interface.
3. Raw Ethernet frames are yielded to the application.
4. Sniffer receives each frame.
5. Sniffer creates a Packet instance.
6. Packet delegates parsing to the appropriate protocol modules.
7. The resulting structured packet is passed to the detection subsystem.
8. Detection results are returned to Sniffer.
9. Packet summaries and relevant alerts are displayed.
10. Capture resources are released when processing terminates.

## 4. Architectural Boundaries

The following boundaries are intentional:

| Component | Should not be responsible for |
|---|---|
| Capture backend | Protocol interpretation and anomaly detection |
| Protocol parser | Network capture and application lifecycle |
| Packet | Operating-system-specific capture |
| Sniffer | Implementing individual protocol parsers |
| Detection | Managing capture sockets |
| Storage | Acquiring network traffic |

These boundaries reduce coupling and make individual components easier to test.

## 5. Dependency Direction

The intended dependency direction is:

- Capture implementations depend on the shared capture interface.
- Protocol modules provide independent parsing functionality.
- Packet depends on protocol parsers.
- Sniffer depends on Packet, the capture source, and detection.
- Analysis and storage may consume structured information through defined interfaces.

Lower-level protocol parsers should not depend on the Sniffer.

The architecture should avoid circular dependencies.

## 6. Cross-Platform Design

Platform-specific capture behaviour is isolated behind a common interface.

This allows the application core to consume raw frames without needing to know how a particular operating system acquired them.

Current support:

| Platform | Status |
|---|---|
| Windows | Implemented and live-tested |
| Linux | Backend implemented |
| macOS | Planned |

## 7. Testing Strategy and Architectural Support

The architecture supports several levels of testing:

**Unit testing**

Tests individual protocol parsers, Packet behaviour, and isolated components.

**Integration testing**

Tests interactions between components, including capture-source lifecycle and cleanup.

**Performance testing**

Measures packet-processing throughput and memory behaviour under synthetic workloads.

Dependency injection is used where appropriate to isolate external dependencies and make component behaviour predictable during testing.

## 8. Future Architectural Considerations

Future development should preserve the separation between:

- Passive capture.
- Protocol interpretation.
- Deterministic detection.
- Adaptive analysis.
- Evidence storage.
- Authorised active network operations.

Active network capabilities must be introduced as a separate auxiliary subsystem.

They must not become implicit responsibilities of Packet or Sniffer.

## 9. Architecture Maintenance

Changes to component responsibilities, dependency direction, or subsystem boundaries should be documented in `architectural_decisions.md`.

Implementation changes should also be reflected in this overview so that it remains an accurate representation of the codebase.