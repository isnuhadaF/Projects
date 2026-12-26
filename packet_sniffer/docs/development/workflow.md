# Development Workflow

## 1. Purpose

This document describes the engineering workflow adopted during the development of the Packet Sniffer.

Particular attention is given to the integration of Artificial Intelligence (AI) into the software development lifecycle.

The project uses a collaborative development model in which the developer retains architectural ownership, implementation oversight, and responsibility for verification, while AI serves as an engineering assistant.

The objective is not simply to generate code faster.

It is to improve:
- Development efficiency.
- Architectural consistency.
- Code quality.
- Problem-solving capabilities.
- Test coverage.
- Technical documentation.
- Knowledge acquisition.

---

## 2. Development Methodology

The project follows an incremental, test-driven and AI-assisted development approach.

Rather than implementing the entire application at once, development is divided into manageable components.

Each component is reasoned about, implemented, tested, and reviewed before proceeding to dependent functionality.

The general development cycle is:

```text
         REQUIREMENT
              |
              v
      ARCHITECTURAL REASONING
              |
              v
       AI-ASSISTED DESIGN
              |
              v
        IMPLEMENTATION
              |
              v
        LOCAL EXECUTION
              |
              v
          TESTING
              |
         +----+----+
         |         |
       PASS      FAIL
         |         |
         v         v
      REVIEW    DIAGNOSIS
         |         |
         |         v
         |     REMEDIATION
         |         |
         |         v
         |     RETESTING
         |         |
         +----<----+
              |
              v
       DOCUMENTATION
              |
              v
       NEXT COMPONENT
```

This cycle encourages small, verifiable changes rather than large, difficult-to-debug implementation batches.

---

## 3. Human–AI Collaboration Model

### 3.1 Developer Responsibilities

The developer retains responsibility for:

- Defining project objectives.
- Establishing functional requirements.
- Approving architectural direction.
- Understanding implementation decisions.
- Executing code locally.
- Running automated tests.
- Reviewing test results.
- Confirming whether proposed changes resolve problems.
- Maintaining the development environment.
- Approving progression to subsequent milestones.

The developer remains the decision-maker throughout the development process.

### 3.2 AI Responsibilities

AI is used as an engineering assistant for:

**Architecture**
- Exploring implementation approaches.
- Explaining design patterns.
- Establishing separation of concerns.
- Identifying dependency boundaries.
- Evaluating architectural trade-offs.

**Implementation**
- Generating individual modules.
- Implementing classes and functions.
- Suggesting refactoring improvements.
- Maintaining consistency across related components.

**Testing**
- Designing unit tests.
- Identifying negative test cases.
- Generating edge-case scenarios.
- Analysing test failures.
- Proposing corrective changes.
- Reviewing regression risks.

**Performance**
- Designing synthetic benchmarks.
- Analysing throughput measurements.
- Investigating memory consumption.
- Identifying potential resource-management problems.

**Documentation**
- Recording architectural decisions.
- Maintaining implementation history.
- Documenting test results.
- Recording bugs and remediations.
- Maintaining engineering lessons and the development roadmap.

### 3.3 Human-in-the-Loop Principle

AI-generated implementation is not automatically considered correct.

Proposed changes must be:
1. Reviewed.
2. Understood.
3. Implemented in the local project.
4. Executed.
5. Tested.
6. Accepted based on observed behaviour.

The developer provides execution results and relevant project context to AI, allowing subsequent recommendations to be grounded in the actual state of the application.

This creates a continuous feedback loop between reasoning and empirical verification.

---

## 4. Development Environment and Tools

The primary development environment consists of:

| Tool | Responsibility |
|---|---|
| PyCharm | Local development and code editing |
| PowerShell | Project navigation, commands, and execution |
| Python | Application implementation |
| Scapy | Packet capture and packet-related functionality |
| pytest | Automated testing |
| ChatGPT | AI-assisted reasoning, implementation, debugging, and documentation |

### Local Development Workflow

The developer works directly within the local project using PyCharm.

PowerShell is used to:
- Inspect directory structures.
- Create and organise files.
- Activate the virtual environment.
- Execute application commands.
- Run automated tests.
- Inspect execution output.

AI does not assume that a proposed implementation has been successfully integrated.

The developer executes the changes locally and returns the relevant output for review.

This preserves a clear distinction between proposed implementation and verified implementation.

---

## 5. Incremental Implementation Process

### Stage 1 — Establish Requirements

Before implementation, project objectives and constraints are defined.

Examples include:
- Two primary classes: `Packet` and `Sniffer`.
- Modular architecture.
- Windows and Linux support.
- Passive observation as the default operating mode.
- Defensive handling of malformed packets.
- Minimal unnecessary network interference.

AI assists in translating these objectives into technical requirements.

### Stage 2 — Architectural Reasoning

Before introducing a component, its responsibility and relationship with existing components are examined.

AI helps explain:
- Why a component is necessary.
- What responsibility it owns.
- Which components it interacts with.
- What dependencies it should avoid.
- What future changes its design should accommodate.

Architectural reasoning precedes implementation.

### Stage 3 — Component Implementation

Implementation is performed incrementally.

The developer receives:
- The intended file location.
- The implementation.
- Relevant design explanations.
- Any required terminal commands.

Changes are introduced in manageable units.

### Stage 4 — Local Verification

The developer implements the proposed changes in PyCharm and executes them locally.

The resulting output is returned to AI for analysis.

This ensures that recommendations are based on actual implementation results rather than assumptions.

### Stage 5 — Testing

Each component undergoes appropriate testing before dependent functionality is introduced.

Testing includes:
- Expected behaviour.
- Invalid input.
- Boundary conditions.
- Exception handling.
- Resource cleanup.
- Integration behaviour.
- Performance characteristics where relevant.

### Stage 6 — Diagnosis and Remediation

When a test fails, the workflow is:

1. Examine the failure output.
2. Identify the failing component.
3. Determine the underlying cause.
4. Explain the issue.
5. Propose a targeted remediation.
6. Implement the correction.
7. Rerun the affected tests.
8. Run broader regression tests where appropriate.

The objective is to correct the underlying problem rather than merely suppress the failing test.

### Stage 7 — Documentation

Significant engineering activities are recorded.

These include:
- Architectural decisions.
- Completed milestones.
- Implementation changes.
- Test results.
- Defects and remediations.
- Performance measurements.
- Lessons learned.

Documentation is maintained alongside development rather than postponed until project completion.

---

## 6. AI-Assisted Debugging Strategy

AI-assisted debugging follows an evidence-driven approach.

The developer provides relevant information such as:

- Error messages.
- Stack traces.
- Test output.
- Source code.
- Directory structures.
- Runtime behaviour.

AI analyses the supplied evidence and proposes explanations or corrective changes.

### Debugging Principles

1. Diagnose before modifying.
2. Avoid speculative changes without evidence.
3. Prefer targeted fixes over unnecessary rewrites.
4. Preserve existing working functionality.
5. Verify fixes through execution.
6. Record significant defects and their resolutions.

A proposed fix is not considered successful until the relevant tests pass.

---

## 7. Testing as the Primary Verification Mechanism

Automated testing is used to validate AI-assisted implementation.

This is particularly important because generated code can contain:
- Incorrect assumptions.
- Missing edge-case handling.
- Inconsistent interfaces.
- Unintended dependencies.
- Resource-management defects.

The project therefore uses multiple testing levels.

| Testing level | Purpose |
|---|---|
| Unit testing | Verify individual components |
| Integration testing | Verify component interactions |
| Negative testing | Verify behaviour under invalid conditions |
| Performance testing | Evaluate processing and resource behaviour |
| Live verification | Validate actual platform capture behaviour |

Test results determine whether implementation is accepted.

AI reasoning supports verification but does not replace it.

---

## 8. Documentation-Driven Development

Documentation is treated as part of the engineering workflow.

The project maintains separate records for:

- Requirements.
- Threat modelling.
- Architectural decisions.
- System design.
- Development milestones.
- Implementation history.
- Testing strategy.
- Test execution history.
- Bugs and remediations.
- Performance benchmarks.
- Engineering lessons.
- Future development.

AI assists in maintaining consistency between implementation decisions and their documentation.

The developer verifies that recorded information reflects actual project progress.

Historical results are preserved rather than replaced with newer results.

---

## 9. Knowledge Transfer and Developer Learning

An important objective of the AI-assisted workflow is to improve the developer's understanding of the underlying engineering concepts.

AI is not used exclusively as a code-generation mechanism.

It also serves as a technical tutor.

Explanations should establish:
- The purpose of a design decision.
- The reasoning behind an implementation.
- The consequences of alternative approaches.
- The relationship between components.
- The implications of test failures.
- The lessons that can be applied to future development.

The developer is encouraged to understand the implementation rather than blindly reproduce generated code.

This approach makes AI assistance a mechanism for both productivity and knowledge acquisition.

---

## 10. Workflow Efficiency Principles

The following practices guide the collaboration:

### One Concept at a Time

Avoid introducing several unrelated architectural concepts simultaneously.

### Explain Before Implementing

Establish the reasoning behind a change before presenting implementation instructions.

### Small, Verifiable Changes

Prefer manageable changes that can be tested independently.

### Evidence Before Acceptance

Use execution output and test results to establish whether a change works.

### Preserve Architectural Consistency

New components should respect existing abstractions and responsibilities.

### Document as Development Progresses

Record significant decisions and outcomes while the context is available.

### Avoid Unnecessary Rework

Inspect existing code and project structure before proposing modifications.

---

## 11. Limitations and Responsible AI Usage

AI-assisted development introduces its own risks.

Potential issues include:

- Incorrect technical explanations.
- Hallucinated APIs or library behaviour.
- Incomplete implementations.
- Overcomplicated solutions.
- Inconsistent recommendations across sessions.
- Generated tests that fail to detect the intended defect.
- Documentation that describes functionality not actually implemented.

Mitigations include:

1. Local execution of proposed code.
2. Automated regression testing.
3. Inspection of actual source files.
4. Verification against library behaviour and documentation.
5. Preservation of implementation history.
6. Human approval of architectural decisions.
7. Clear separation between implemented and planned functionality.

AI output is treated as a proposal requiring verification, not as an authoritative source of truth.

---

## 12. Overall Development Philosophy

The workflow combines three complementary elements:

| Element | Contribution |
|---|---|
| Human reasoning | Direction, judgement, ownership, and approval |
| AI assistance | Technical reasoning, implementation support, and analysis |
| Empirical verification | Execution results, testing, and measurable evidence |

The relationship can be expressed as:

**Human direction + AI-assisted engineering + empirical verification = accountable development.**

The objective is not to remove the developer from the engineering process.

It is to make the developer more effective by reducing repetitive work, accelerating investigation, improving documentation, and supporting deeper technical understanding.

---

## 13. Closing Principle

AI should accelerate engineering, not replace engineering judgement.

The developer remains accountable for what is built, how it behaves, and whether it satisfies the intended requirements.

The guiding principle of this workflow is:

**Think deliberately. Build incrementally. Use AI intelligently. Verify empirically. Document continuously.**