# Platform Support

## 1. Purpose

This document records the operating-system compatibility status of the Packet Sniffer.

The project is designed to support multiple operating systems without allowing platform-specific capture mechanisms to influence the core packet-processing architecture.

Initial platform targets:

- Windows
- Linux
- macOS

---

## 2. Platform Support Matrix

| Platform | Capture implementation | Automated backend tests | Live capture verification | Status |
|---|---|---|---|---|
| Windows | Scapy / Npcap | Passed | Verified | Implemented and live-tested |
| Linux | Scapy / PF_PACKET | Passed | Pending | Implemented, verification outstanding |
| macOS | Not implemented | Not applicable | Not applicable | Planned |

**Important distinction:**

Passing automated backend tests does not establish successful live capture on a particular operating system. Mocked dependencies validate application behaviour under controlled conditions, while live testing validates actual platform integration.

---

## 3. Windows

**Capture backend:** `WindowsCapture`

**Underlying mechanism:** Scapy with Npcap.

### Implementation

The Windows backend:

- Implements the shared capture interface.
- Acquires raw Ethernet frames.
- Supports network adapter selection.
- Provides capture configuration through dependency injection.
- Integrates with the main packet-processing workflow.
- Uses deterministic socket cleanup.
- Propagates capture errors for application-level handling.

### Automated verification

Windows capture backend tests cover:

- Requested interface selection.
- Default interface selection.
- Empty capture reads.
- Frame conversion to bytes.
- Generator closure.
- Socket cleanup following capture errors.
- Simulated adapter-disconnection behaviour.

The adapter-disconnection test raises an `OSError` during packet reception and verifies that the capture socket is closed.

### Live verification

Windows live capture was successfully tested using:

- Network adapter: Realtek 8852CE WiFi 6E PCI-E NIC.
- Adapter index: 5.
- Capture mechanism: Npcap.
- Application entry point: `main.py`.

Example execution:

```powershell
python main.py --index 5 --verbose
```

The application successfully captured live traffic from the selected Wi-Fi adapter.

### Known limitations

- Physical adapter disconnection has not been independently verified.
- Actual Npcap-unavailable behaviour has not been independently verified in a live environment.
- Automatic capture reconnection is not implemented.
- Capture restart requires a fresh capture session.

**Status:** Implemented and live-tested.

---

## 4. Linux

**Capture backend:** `LinuxCapture`

**Underlying mechanism:** Scapy with PF_PACKET.

### Implementation

The Linux backend:

- Implements the shared capture interface.
- Uses Linux packet-capture functionality.
- Produces raw Ethernet frames.
- Integrates with the common processing pipeline.
- Uses deterministic socket cleanup.
- Propagates capture errors.

### Automated verification

Linux capture backend behaviour is covered by unit tests.

The tests use mocked capture configurations and sockets to validate backend behaviour without requiring live Linux packet capture.

### Live verification

The implementation exists, but live capture verification has not yet been recorded.

### Outstanding work

- Verify interface selection.
- Verify capture permissions.
- Test live Ethernet frame acquisition.
- Verify shutdown and cleanup.
- Run integration tests in a Linux environment.
- Investigate behaviour under sustained traffic.
- Verify error handling during live capture.

**Status:** Implemented; automated backend tests passed; live verification pending.

---

## 5. macOS

**Capture backend:** Not implemented.

### Planned approach

macOS support should follow the existing capture abstraction rather than introducing operating-system-specific behaviour into the core application.

Potential implementation considerations:

- Scapy compatibility.
- Appropriate packet-capture permissions.
- Supported network interfaces.
- Raw Ethernet frame availability.
- Capture lifecycle and cleanup.
- Platform-specific dependency requirements.

### Acceptance criteria

macOS support should not be marked complete until:

1. A dedicated backend implements `CaptureInterface`.
2. Live capture is demonstrated.
3. Unit tests cover backend behaviour.
4. Integration tests validate the capture lifecycle.
5. The complete regression suite passes.
6. Platform-specific limitations are documented.

**Status:** Planned.

---

## 6. Cross-Platform Architecture Requirements

All future capture backends must follow these principles:

1. Implement the shared `CaptureInterface` contract.
2. Return raw Ethernet frames to the common processing pipeline.
3. Keep platform-specific dependencies isolated.
4. Avoid introducing operating-system checks into protocol parsers.
5. Preserve deterministic resource cleanup.
6. Support controlled configuration and dependency injection.
7. Report capture errors predictably.
8. Preserve consistent exception-handling boundaries.
9. Avoid introducing automatic recovery without explicit lifecycle requirements.

The core `Packet` and `Sniffer` abstractions should not need to understand the underlying operating system.

---

## 7. Cross-Platform Testing Strategy

Each supported platform should undergo:

| Test | Purpose |
|---|---|
| Backend unit tests | Validate backend-specific behaviour |
| Interface contract tests | Verify consistent backend behaviour |
| Live capture tests | Confirm actual frame acquisition |
| Lifecycle tests | Verify startup, shutdown, and cleanup |
| Error handling tests | Validate failure behaviour |
| Regression tests | Ensure shared functionality remains stable |
| Performance tests | Measure platform-specific overhead |

### 7.1 Failure Testing

Capture backends should additionally be evaluated under failure conditions:

- Invalid interface selection.
- Missing capture dependencies.
- Insufficient permissions.
- Capture initialization failure.
- Adapter disconnection.
- Unexpected capture errors.
- Socket cleanup failure.
- Capture termination and restart.

Tests should distinguish simulated failures from failures reproduced on actual operating systems.

---

## 8. Support Policy

A platform may be classified as:

- **Planned:** No implementation exists.
- **Implemented:** Backend code exists but has not been fully verified.
- **Verified:** Relevant automated and live tests have passed.
- **Deprecated:** Support is intentionally being withdrawn.

The project must not claim full platform support based solely on successful compilation or implementation.

Automated test coverage and live platform verification should be documented independently.

---

## 9. Future Expansion

Additional platforms may be considered after the initial Windows, Linux, and macOS targets are established.

Potential future considerations include:

- Different Linux distributions.
- Containerised environments.
- Virtual network interfaces.
- Cloud-hosted monitoring environments.

New platform support must preserve the shared capture contract and existing architectural boundaries.