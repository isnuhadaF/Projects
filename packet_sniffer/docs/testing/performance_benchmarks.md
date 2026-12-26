# Performance Benchmarks

## 1. Purpose

This document records the performance measurements obtained during development of the Packet Sniffer.

The benchmarks evaluate:
- Packet-processing throughput.
- Malformed packet handling.
- Mixed workloads.
- Memory consumption.
- Large frame handling.
- Bounded host tracking.

The results provide an initial performance baseline for future optimisation.

## 2. Benchmark Environment

| Attribute | Recorded value |
|---|---|
| Operating system | Windows |
| Python version | 3.14.0 |
| Packet-processing library | Scapy 2.8.0 |
| Test framework | pytest 9.2.0 |
| Workload type | Synthetic |
| Execution environment | Project virtual environment |

Hardware specifications were not recorded alongside the benchmark results.

Consequently, these measurements should be treated as observations from the development environment rather than directly comparable industry benchmarks.

## 3. Recorded Results

### BENCH-001 — Ordinary Frame Processing

**Workload:** 100,000 ordinary synthetic frames.

| Metric | Result |
|---|---:|
| Frames processed | 100,000 |
| Execution time | 0.0470 seconds |
| Throughput | Approximately 2,126,524 frames/second |

**Observation:**

The processing pipeline handled ordinary synthetic frames efficiently.

This establishes an initial baseline for lightweight packet processing.

### BENCH-002 — Ordinary Frame Memory Consumption

**Workload:** Ordinary synthetic frames.

| Metric | Result |
|---|---:|
| Current traced memory | 24 bytes |
| Peak traced memory | 760 bytes |

**Observation:**

The measured allocation was minimal for the tested workload.

**Limitation:**

These are `tracemalloc` measurements, not total process memory or resident set size (RSS). They should not be interpreted as the complete memory footprint of the application.

### BENCH-003 — Host Tracking Memory Consumption

**Workload:** 100,000 unique synthetic hosts.

| Metric | Result |
|---|---:|
| Unique hosts presented | 100,000 |
| Current traced memory | 1,708,272 bytes |
| Peak traced memory | 1,916,040 bytes |
| Host tracking limit | 4,096 |

**Observation:**

Host tracking is bounded to prevent unrestrained growth as new hosts are encountered.

This is an important resource-control measure for long-running monitoring.

### BENCH-004 — Malformed Frame Processing

**Workload:** 100,000 alert-generating malformed frames.

| Metric | Result |
|---|---:|
| Frames processed | 100,000 |
| Execution time | 0.0628 seconds |
| Processing rate | Approximately 1,592,232 frames/second |

**Observation:**

Malformed frames were processed without requiring the application to abandon the entire workload.

Defensive parsing and error handling remain important even when malformed traffic is uncommon.

### BENCH-005 — Mixed Workload Processing

**Workload:** 100,000 mixed ordinary and malformed frames.

| Metric | Result |
|---|---:|
| Frames processed | 100,000 |
| Execution time | 0.0556 seconds |
| Processing rate | Approximately 1,799,001 frames/second |

**Observation:**

The mixed workload completed successfully and provides a more varied synthetic processing measurement than ordinary frames alone.

### BENCH-006 — Large Frame Handling

**Workload:** Synthetic frame of 65,535 bytes.

**Outcome:**
- Frame was handled.
- Packet was classified as `OTHER`.

### BENCH-007 — Truncated IPv4 Frame Handling

**Workload:** IPv4 frame whose declared packet length exceeded the available captured data.

**Outcome:**
- Packet was identified as malformed.
- Invalid length information was not silently accepted as a complete packet.

## 4. Performance Design Decisions

The following design choices contribute to predictable resource behaviour:

1. **Bounded host tracking:** Prevents unlimited growth of tracked host records.
2. **Defensive parsing:** Handles malformed input without unnecessarily terminating processing.
3. **Layered architecture:** Keeps capture, parsing, and detection responsibilities separate.
4. **Lightweight packet summaries:** Avoids displaying payload data by default.
5. **Independent protocol parsers:** Allows individual components to be tested and optimised separately.

## 5. Interpretation and Limitations

The recorded results demonstrate that the tested synthetic workloads can be processed efficiently.

However, they do not establish real-world capture performance.

The benchmarks do not currently measure:

- Actual network-interface throughput.
- Npcap or operating-system capture overhead.
- Kernel capture-buffer behaviour.
- Packet loss under sustained traffic.
- Disk-writing overhead.
- Long-running memory stability.
- Performance under concurrent workloads.
- Detection performance against realistic network traffic.

Synthetic throughput figures should not be presented as guaranteed live-capture capacity.

## 6. Future Benchmarking

Future performance testing should include:

- Sustained live capture.
- Increasing packet rates.
- Multiple protocol distributions.
- High malformed-traffic volumes.
- Long-running memory monitoring.
- Capture-buffer overflow detection.
- CPU utilisation.
- Disk I/O when persistent storage is implemented.
- Comparison across Windows and Linux.
- macOS benchmarking after backend implementation.

## 7. Benchmark Maintenance

Whenever a significant optimisation or architectural change is made:

1. Run the existing performance tests.
2. Record the execution environment.
3. Record the workload and command.
4. Compare the result against previous measurements.
5. Investigate unexpected regressions.
6. Update this document without deleting historical results.

Performance improvements should be demonstrated through repeatable measurements rather than assumptions.