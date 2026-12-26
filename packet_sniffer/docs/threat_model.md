# Packet Sniffer — Threat Model

**Document type:** Security Threat Model  
**Status:** Initial baseline  
**Project:** Packet Sniffer

---

## 1. Purpose

This document identifies potential security threats affecting Packet Sniffer, its operating environment, captured data, and future capabilities.

The objective is to ensure that security considerations influence architectural decisions and implementation from the beginning.

Packet Sniffer processes untrusted network traffic. Consequently, captured packets must never be assumed to be valid, harmless, or trustworthy.

## 2. Security Objectives

The application shall prioritise:

1. Integrity of packet-processing operations.
2. Confidentiality of captured network information.
3. Availability and stability during malformed or unexpected traffic.
4. Controlled access to network interfaces and operating-system resources.
5. Protection against unintended network interference.
6. Traceability of significant security events.

## 3. Assets to Protect

| Asset | Description | Security Concern |
|---|---|---|
| Captured packet data | Raw frames and extracted metadata | Sensitive information exposure |
| Host information | IP and MAC addresses | Privacy and information disclosure |
| Detection records | Alerts and observed anomalies | Integrity and evidence preservation |
| Configuration | Interface selection and application settings | Unauthorised modification |
| Capture resources | Network sockets and operating-system handles | Resource exhaustion |
| Application environment | Python runtime and dependencies | Dependency compromise |
| Stored evidence | Future persistent packet and event records | Tampering and disclosure |

## 4. Trust Boundaries

The application operates across several trust boundaries.

### 4.1 Network-to-Application Boundary

Network packets originate outside the application's trust boundary.

All captured data must be treated as untrusted input.

**Required controls:**
- Validate protocol headers.
- Check declared lengths against available data.
- Reject invalid structural fields where appropriate.
- Prevent malformed packets from crashing the application.
- Avoid unsafe assumptions about protocol contents.

### 4.2 Operating-System Boundary

Packet capture depends on operating-system facilities and third-party libraries.

**Required controls:**
- Isolate platform-specific capture implementations.
- Release capture resources reliably.
- Handle permission and interface errors.
- Minimise unnecessary privileges.
- Keep platform-specific behaviour outside the core parsing logic.

### 4.3 Storage Boundary

Future storage components may preserve alerts, packet metadata, and evidence.

**Required controls:**
- Validate data before persistence.
- Restrict access to stored information.
- Avoid unnecessary payload retention.
- Protect evidence integrity.
- Define retention and deletion policies.

### 4.4 Active Operations Boundary

Future probing and packet injection capabilities introduce additional risks beyond passive observation.

These operations must remain separate from the primary capture subsystem.

**Required controls:**
- Explicit authorisation.
- Defined targets and scope.
- Rate limits.
- Clear operational controls.
- Audit records.
- No implicit activation through passive capture.

## 5. Threat Catalogue

### T-01: Malformed Packet Exploitation

**Description:** An attacker crafts malformed or truncated packets to trigger parsing errors, unexpected behaviour, or application crashes.

**Potential impact:** Application instability or denial of service.

**Mitigations:**
- Validate header lengths.
- Validate protocol-specific fields.
- Check packet boundaries before accessing data.
- Use defensive parsing.
- Maintain malformed-input unit tests.

### T-02: Resource Exhaustion

**Description:** Excessive traffic or unusually large numbers of unique hosts may exhaust memory or processing capacity.

**Potential impact:** Degraded performance, memory exhaustion, or application failure.

**Mitigations:**
- Bound tracking structures.
- Measure processing performance.
- Avoid unnecessary packet copies.
- Establish resource limits for future storage and event queues.
- Test high-volume synthetic traffic.

### T-03: Sensitive Information Exposure

**Description:** Captured traffic may contain private communications, credentials, or other sensitive information.

**Potential impact:** Confidentiality violations.

**Mitigations:**
- Do not display payload contents by default.
- Prefer metadata-based analysis.
- Restrict access to captured information.
- Establish explicit retention policies before implementing persistent storage.

### T-04: Capture Resource Leakage

**Description:** Exceptions or interruptions may prevent capture sockets and other resources from being released.

**Potential impact:** Resource exhaustion and inconsistent application behaviour.

**Mitigations:**
- Use deterministic cleanup.
- Close capture sources after normal completion.
- Handle keyboard interruptions.
- Preserve original processing errors when cleanup also fails.
- Maintain integration tests for lifecycle behaviour.

### T-05: Privilege Abuse

**Description:** Packet capture may require elevated operating-system permissions. Excessive privileges could increase the impact of an application compromise.

**Potential impact:** Unauthorised access to system resources.

**Mitigations:**
- Use the minimum privileges necessary.
- Avoid running unrelated application components with elevated permissions.
- Separate privileged capture operations from ordinary packet analysis where practical.

### T-06: Dependency Compromise

**Description:** Vulnerable or compromised third-party packages may affect packet capture or processing.

**Potential impact:** Application compromise or unexpected behaviour.

**Mitigations:**
- Track dependencies.
- Review dependency updates.
- Keep unnecessary packages out of the environment.
- Test changes after dependency upgrades.

### T-07: Evidence Tampering

**Description:** Future stored alerts or captured evidence could be modified or deleted.

**Potential impact:** Loss of investigation integrity.

**Mitigations:**
- Define evidence integrity requirements before implementing storage.
- Consider cryptographic hashes for evidence verification.
- Restrict write and deletion permissions.
- Maintain appropriate audit records.

### T-08: Unauthorised Active Network Operations

**Description:** Future active probing or packet injection features could affect systems outside an authorised testing scope.

**Potential impact:** Service disruption, unauthorised activity, or network interference.

**Mitigations:**
- Keep active functionality separate from passive capture.
- Require explicit authorisation and target scope.
- Apply rate limits.
- Provide clear operational safeguards.
- Record active operations.
- Never activate these capabilities implicitly.

## 6. Security Design Principles

The following principles guide implementation:

### Defence in Depth

Security must not depend on a single validation check or protective mechanism.

### Least Privilege

Components should receive only the permissions required to perform their responsibilities.

### Separation of Concerns

Packet capture, parsing, detection, storage, and future active operations must have clearly defined responsibilities.

### Fail Safely

Invalid input should be rejected or classified without causing uncontrolled application failure.

### Privacy by Default

The application should collect and expose only information necessary for its intended analysis.

### Explicit Authorisation

Any future capability that interacts actively with network systems must operate within an explicitly authorised scope.

## 7. Current Security Controls

The following controls are represented in the current implementation:

| Control | Implementation |
|---|---|
| Ethernet header validation | Ethernet parser |
| ARP format validation | ARP parser |
| IPv4 structural validation | IPv4 parser |
| IPv6 structural validation | IPv6 parser |
| IPv6 extension-header validation | Extension parser |
| TCP header validation | TCP parser |
| UDP length validation | UDP parser |
| ICMP header validation | ICMP parsers |
| Fragment-aware interpretation | Packet coordinator |
| Capture resource cleanup | Sniffer lifecycle |
| Bounded host tracking | Detection subsystem |
| Payload-free packet summaries | Packet summary |

These controls are implementation-level safeguards, not proof that every possible attack or malformed input has been addressed.

## 8. Known Limitations and Residual Risks

The following areas require further investigation or implementation:

- IPv6 jumbogram support.
- Comprehensive protocol validation and checksum verification.
- Packet reassembly.
- Persistent evidence integrity.
- Secure configuration management.
- Dependency vulnerability monitoring.
- Detection against sophisticated traffic manipulation.
- Resource limits for future storage and alert processing.
- macOS capture security and compatibility.

## 9. Future Security Review

The threat model must be revisited when:

- New protocols are introduced.
- Persistent storage is implemented.
- Active network capabilities are introduced.
- External integrations are added.
- The application begins handling more sensitive information.
- A security-related defect is discovered.

