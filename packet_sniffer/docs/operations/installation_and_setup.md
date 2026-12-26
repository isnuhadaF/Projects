# Installation and Setup

## 1. Purpose

This document describes how to prepare the Packet Sniffer development environment.

It covers:
- Project setup.
- Python environment configuration.
- Dependency installation.
- Test execution.
- Platform-specific capture prerequisites.
- Initial troubleshooting.

The instructions distinguish between procedures verified during development and those requiring further platform testing.

---

## 2. Prerequisites

### General Requirements

- Python 3.14.0 (development environment version).
- pip.
- Git (optional, recommended for version control).
- PyCharm or another Python-compatible IDE.
- Administrative privileges where required for packet capture.

### Windows Requirements

- Windows operating system.
- Npcap installed.
- A compatible network adapter.
- Appropriate permissions for packet capture.

The Windows backend uses Scapy and Npcap.

### Linux Requirements

- Linux operating system.
- Scapy.
- A compatible network interface.
- Appropriate permissions for packet capture.
- Support for the backend's PF_PACKET capture mechanism.

Linux live capture remains pending verification.

---

## 3. Project Structure

The project currently follows this general structure:

```text
packet_sniffer/
â”‚
â”œâ”€â”€ .venv/
â”‚
â”œâ”€â”€ docs/
â”‚   â”œâ”€â”€ architecture/
â”‚   â”œâ”€â”€ development/
â”‚   â”œâ”€â”€ operations/
â”‚   â””â”€â”€ testing/
â”‚
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ packet_sniffer/
â”‚   â”œâ”€â”€ tests/
â”‚   â””â”€â”€ main.py
â”‚
â””â”€â”€ [project configuration files]
```

The `.venv` directory contains the project's isolated Python environment.

The `src` directory contains the application source code and tests.

---

## 4. Create the Virtual Environment

From the project root, open PowerShell.

Create the environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Verify the active interpreter:

```powershell
python -c "import sys; print(sys.executable)"
```

Expected location:

```text
D:\Code\Projects\packet_sniffer\.venv\Scripts\python.exe
```

The exact location will differ if the project is stored elsewhere.

---

## 5. Install Dependencies

Install the project's required dependencies using its dependency configuration.

The development environment has used:

| Dependency | Recorded version | Purpose |
|---|---|---|
| Python | 3.14.0 | Application runtime |
| Scapy | 2.8.0 | Packet capture and packet-related functionality |
| pytest | 9.2.0 | Automated testing |

If the project has a `requirements.txt` file:

```powershell
python -m pip install -r requirements.txt
```

If it uses another dependency-management configuration, follow that configuration instead.

Verify installed versions:

```powershell
python --version
python -m pip show scapy
python -m pytest --version
```

---

## 6. Configure PyCharm

1. Open the project in PyCharm.
2. Open Settings.
3. Navigate to the Python Interpreter configuration.
4. Select an existing interpreter.
5. Choose the project's `.venv` interpreter.

For Windows:

```text
D:\Code\Projects\packet_sniffer\.venv\Scripts\python.exe
```

Verify that PyCharm uses the same interpreter as the PowerShell terminal.

This prevents discrepancies between IDE execution and terminal execution.

---

## 7. Run the Test Suite

Navigate to the source directory:

```powershell
cd .\src
```

Run the complete test suite:

```powershell
python -m pytest -v
```

Run a specific test module:

```powershell
python -m pytest tests/unit/core/test_packet.py -v
```

Run performance tests:

```powershell
python -m pytest tests/performance -v
```

Run integration tests:

```powershell
python -m pytest tests/integration -v
```

The latest recorded full-suite baseline is:

**173 passed in 3.41 seconds.**

Test results may change as development progresses.

---

## 8. Windows Capture Preparation

The Windows capture backend uses Npcap.

Before attempting live capture:

1. Install Npcap.
2. Ensure the network adapter is available.
3. Identify the appropriate adapter index.
4. Run the application with the required permissions.

Windows live capture was previously verified using:

```text
Adapter index: 5
Adapter: Realtek 8852CE WiFi 6E PCI-E NIC
```

The adapter index is machine-specific and must not be assumed on another computer.

Example execution:

```powershell
python main.py --index 5 --verbose
```

Use the actual adapter index available on the machine.

---

## 9. Linux Capture Preparation

The Linux backend uses Scapy with PF_PACKET.

Before live capture:

1. Confirm Scapy is installed.
2. Identify the intended network interface.
3. Confirm the required capture permissions.
4. Verify that the Linux environment supports the capture mechanism.

**Verification status:** Linux live capture has not yet been recorded as successfully tested.

Do not treat implementation completion as platform verification.

---

## 10. Operational Safety

The default operating principle is passive observation.

The application should not initiate:
- Network scans.
- Unsolicited connections.
- Active probes.
- Packet injection.

Payload contents are not displayed by default.

Any future active capabilities must be separately implemented and explicitly authorised.

---

## 11. Troubleshooting

### Incorrect Python Interpreter

Check:

```powershell
python -c "import sys; print(sys.executable)"
```

If the interpreter is incorrect, reactivate the project environment.

### Scapy Import Problems

Check:

```powershell
python -m pip show scapy
```

Install the dependency if missing.

### Pytest Configuration Discovery

The project now uses a local `pytest.ini` to isolate test configuration from parent directories.

If test discovery behaves unexpectedly, inspect the pytest output for:

```text
rootdir:
configfile:
```

Project-local pytest configuration isolation has been implemented and verified.

### Windows Capture Failure

Check:
- Npcap installation.
- Network adapter selection.
- Capture permissions.
- Scapy installation.

### Linux Capture Failure

Check:
- Interface availability.
- Capture permissions.
- PF_PACKET support.
- Scapy installation.

---

## 12. Maintenance

Update this document whenever:
- Dependencies change.
- Python versions change.
- New platforms are supported.
- Capture prerequisites change.
- Installation procedures are modified.

Record verified procedures separately from untested assumptions.
