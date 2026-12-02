# 11 — Risks and Technical Debt

## Overview

This chapter documents the architectural risks, open decisions, and technical debt relevant to the Mars Rover System at its current stage of documentation.

- **Architectural risks** are uncertainties or conditions that could negatively affect the correctness, maintainability, or testability of the system if not addressed before or during implementation.
- **Open decisions** are behavioral or implementation details that have been identified but not yet resolved. They are not automatically technical debt; they are questions that must be answered before the affected code is written.
- **Technical debt** is a known compromise or shortcut that has been accepted and may require additional work in the future. The absence of a database, frameworks, or external services is not technical debt — it is an intentional and approved design choice.

The application has not yet been implemented. No technical debt has been introduced through implementation shortcuts at this stage.

---

## Architectural Risks

### RISK-001: Grid Boundary Behavior Undefined

| Field | Detail |
|-------|--------|
| **Description** | The repository notes that the kata illustrates finite grids. The available requirements do not specify grid bounds or edge behavior. |
| **Potential impact** | If the original brief requires a finite grid, movement and its verification must be revisited. |
| **Likelihood** | No conflict is evident in the available requirements; the original brief was unavailable for direct verification. |
| **Mitigation** | Record the unbounded grid as an approved project assumption in [OD-001](#od-001-resolution). Revisit the decision if the original brief specifies bounds or edge behavior. |
| **Status** | Addressed for the current project scope by [OD-001](#od-001-resolution). |

---

### RISK-002: CLI Input Format and Command Representation Undefined

| Field | Detail |
|-------|--------|
| **Description** | The exact format for providing inputs at the command line — including how positions, orientations, obstacles, and commands are represented — has not been specified. The architecture has deliberately avoided prescribing specific command characters or input structures. |
| **Potential impact** | Without a defined input format, the Mission Controller's input-parsing logic cannot be implemented. Inconsistent or incomplete parsing could cause invalid state to be passed to Rover or Map, leading to incorrect behavior. |
| **Likelihood** | High — input format must be decided before any CLI code can be written. |
| **Mitigation** | Define the input format before implementing the Mission Controller. Validate inputs at the CLI boundary and report unrecognised inputs clearly, consistent with the principle in Chapter 8. The format decision does not require an ADR unless it introduces new architectural concerns. |
| **Status** | Input format resolved in [OD-002](#od-002-resolution). Invalid-input policy remains open under OD-005. |

---

### RISK-003: Initial Rover Position Coinciding With an Obstacle

| Field | Detail |
|-------|--------|
| **Description** | An otherwise valid initial position can coincide with a supplied obstacle. The available kata requirements do not specify how startup handles this overlap. |
| **Potential impact** | Dispatching commands from an occupied starting cell would violate DC-3. |
| **Likelihood** | Low in normal use, but valid coordinate arguments can describe an overlap. |
| **Mitigation** | Reject the mission before dispatch using the existing Map occupancy query, as specified in [OD-003](#od-003-resolution). |
| **Status** | Policy resolved in OD-003; implementation and verification are pending. |

---

### RISK-004: Incorrect Coordination Between Mission Controller, Rover, and Map

| Field | Detail |
|-------|--------|
| **Description** | The correctness of the system depends on the Mission Controller querying the Map before allowing a move, and on the Rover not updating its state when a move is blocked. An implementation error in this coordination — such as applying a move before checking the Map, or updating the Rover's state on a blocked move — would violate the invariants in Chapter 6 and ADR-002. |
| **Potential impact** | The rover could move into obstacle positions or report an incorrect final state, directly failing the Correctness quality goal. |
| **Likelihood** | Low if the architecture is followed carefully, but the coordination sequence has multiple steps and is easy to implement incorrectly without adequate tests. |
| **Mitigation** | Implement the quality scenarios QS-C4, QS-C5, QS-C6, and QS-C7 from Chapter 10 as tests before or alongside the Mission Controller implementation. The sequence diagram in Chapter 6 provides an unambiguous reference for the correct interaction order. |
| **Status** | Open — mitigation planned. The architecture and Chapter 10 quality scenarios provide a testing strategy, but implementation and tests have not yet been completed. |

---

### RISK-005: Insufficient Test Coverage

| Field | Detail |
|-------|--------|
| **Description** | The Testability quality goal requires that movement, rotation, and obstacle detection be exercisable independently. If components are implemented with hidden dependencies or global state, the isolation required for unit testing will be lost. |
| **Potential impact** | Errors in movement, rotation, or obstacle-handling logic may go undetected. Regressions introduced by later changes would be harder to identify. |
| **Likelihood** | Low if the three-component separation is respected during implementation. The risk increases if implementation shortcuts blur the boundaries between components. |
| **Mitigation** | Use the quality scenarios in Chapter 10 (QS-T1, QS-T2, QS-T3) as the basis for the test suite. Each component should be testable without constructing the others. Development testing tools such as pytest may be used without introducing runtime dependencies, consistent with TC-2. |
| **Status** | Open — mitigation planned. The architecture supports independent component testing, but actual test coverage has not yet been established. |

---

## Architectural Decisions and Open Questions

The following questions must be resolved before implementing the affected behavior. None of these is currently classified as technical debt because no implementation commitment has been made.

| ID | Decision Required | Affects | Notes |
|----|-------------------|---------|-------|
| OD-001 | Grid extent and boundary behavior | Rover movement and its verification | Resolved as an approved project assumption. See [OD-001 resolution](#od-001-resolution). |
| OD-002 | CLI input, command representation, and final output format | CLI argument parsing, user documentation, usability | Resolved. See [OD-002 resolution](#od-002-resolution). |
| OD-003 | Initial position validation when the rover starts on an obstacle | Mission startup and CLI diagnostics | Resolved as an approved project decision. See [OD-003 resolution](#od-003-resolution). |
| OD-004 | Blocked-movement feedback format, stream, and timing | CLI output, Usability quality goal (QS-U2) | Resolved. See [OD-004 resolution](#od-004-resolution). |
| OD-005 | Invalid-input handling: when the application receives malformed input or an unrecognised command, should it terminate processing with an error or attempt to continue? | CLI input validation, Mission Controller coordination, error reporting, usability and correctness | Chapter 8 identifies invalid-input handling as undecided. The behavior should be explicitly defined before implementing input validation. |

### OD-001 Resolution

For `ROVER-STORY-001`, the project assumes an unbounded two-dimensional grid of
integer coordinates. Both axes accept negative coordinates. When its adjacent
target is clear, the rover advances one cell in its current heading, including
when crossing zero. There are no grid edges, wrapping, or clamping.

This is an **approved project assumption, not an explicit kata requirement**.
The original kata brief was not available for direct review. The recorded
functional requirements and domain constraints specify integer coordinates,
one-step movement, and obstacle avoidance, but no grid dimensions or edge
behavior. No conflict was found in those sources. Revisit this decision if the
original brief specifies bounds or edge behavior.

[ADR-002](09-architecture-decisions.md#adr-002-continue-command-processing-after-a-blocked-movement)
still governs skipping a move into an occupied cell and continuing the mission.
The [OD-002](#od-002-resolution) CLI input and final output contract and the
[OD-004](#od-004-resolution) obstacle feedback contract are unchanged.
[OD-003](#od-003-resolution) governs occupied starting cells separately. OD-005 remains open.

### OD-002 Resolution

Run `python mars_rover.py` with these arguments:

| Argument | Valid input |
|---|---|
| `--position X Y` | Required. Two integers, X then Y. |
| `--orientation D` | Required. One of `N`, `E`, `S`, or `W`. |
| `--commands SEQUENCE` | Required. A non-empty string of `F` (forward), `L` (left), and `R` (right), without separators. |
| `--obstacle X Y` | Optional and repeatable. Two integers per occurrence. Omit it for an empty map. |

The approved final stdout format is `Final position: (X, Y); orientation: D`.
Printing that result is tracked by `MISSION-FE-002.1-S1`. This decision does
not change ADR-001 or resolve the invalid-input policy in OD-005.

### OD-003 Resolution

For otherwise valid input, reject the mission if the requested initial rover
position is occupied by an obstacle. This is an **approved project decision**,
not an explicit original kata requirement. It enforces
[DC-3](02-constraints.md#domain-constraints) at startup.

After parsing the inputs and populating the Map, mission startup checks the
requested position using the existing Map occupancy query, before dispatching
any command. The Rover does not query the Map. If the position is clear,
the mission proceeds normally. If the position is occupied:

- No mission commands are dispatched.
- The CLI exits with code `1` and leaves `stdout` empty.
- The CLI writes exactly `Invalid initial position: obstacle at (X, Y)` to
  `stderr`, followed by a newline. `X` and `Y` are the requested initial
  coordinates. The CLI owns formatting; Rover and Map do not emit diagnostics.

This startup rejection is not an in-mission blocked move. OD-001, OD-002, and
OD-004 are unchanged. OD-005 remains open for general invalid-input handling.

### OD-004 Resolution

For every forward movement blocked by an obstacle, the CLI writes exactly
`Blocked movement: obstacle at (X, Y)` followed by a newline to `stderr`.
`X` and `Y` are the coordinates of the occupied target cell. The CLI emits and
flushes the line immediately upon detection, before processing the next command
or, if this is the last command, before printing the final result.

Every blocked attempt produces its own line, in command order, even when
multiple attempts target the same obstacle. Successful movements and rotations
produce no blocked-movement feedback.

After processing the commands, the CLI still prints the unchanged OD-002
result to `stdout`: `Final position: (X, Y); orientation: D` followed by a
newline. A valid mission exits with code `0` even if movements were blocked.

The CLI owns output formatting; Rover and Map must not print diagnostics
directly. [ADR-002](09-architecture-decisions.md#adr-002-continue-command-processing-after-a-blocked-movement)
still governs skipping the blocked move, preserving rover state, and continuing
in command order. Invalid-input behavior remains outside this decision and is
governed by OD-005.

---

## Technical Debt

No technical debt has been introduced at this stage. The application has not yet been implemented.

The following are deliberate design choices, not technical debt:

- In-memory state with no persistence (approved in ADR-001, TC-3).
- No third-party runtime dependencies (approved in ADR-001, TC-2).
- No database, web framework, or external services (approved in ADR-001, Chapter 4).
- Three logical components rather than a more granular decomposition (approved in ADR-001, TC-5).

**Potential future technical debt** may arise in the following areas if not addressed during implementation:

- If input parsing logic is embedded in the Mission Controller without a clear separation, it may become harder to change the input format later without touching coordination logic.
- If the Rover's movement calculations are implemented without clear interfaces, adding support for new command types or grid geometries in a later module would require more invasive changes.

These are risks to watch during implementation, not debt that exists today.

---

## Mitigation and Follow-up

The table below maps the identified risks and open decisions to the quality scenarios in Chapter 10 that provide concrete verification.

| Risk / Open Decision | Related Quality Scenarios | Follow-up Action |
|----------------------|--------------------------|------------------|
| RISK-001 (grid extent) | QS-C1 (movement), ROVER-STORY-001 | Verify forward moves across zero into clear cells when verifying ROVER-STORY-001. |
| RISK-002 (input format) | QS-S1, QS-S2, QS-U1 | Decide OD-002 before implementing Mission Controller parsing. |
| RISK-003 (initial position on obstacle) | [DC-3](02-constraints.md#domain-constraints) and [OD-003](#od-003-resolution); verification in `MISSION-STORY-001` | Verify no command is dispatched and the CLI exits with `1`, empty `stdout`, and the exact newline-terminated `stderr` diagnostic. |
| RISK-004 (coordination correctness) | QS-C4, QS-C5, QS-C6, QS-C7 | Implement these as tests alongside Mission Controller development. |
| RISK-005 (test coverage) | QS-T1, QS-T2, QS-T3 | Implement component-level tests before or alongside each component. |
| OD-004 (blocked-movement feedback) | QS-U2 | Implement and verify the approved CLI feedback in `MISSION-FE-004.1-S1`, then verify it in local Docker via `MISSION-INFRA-004.3-S1`. |

The remaining open decisions should be resolved and documented before implementing the affected behavior. If any resolution has significant architectural consequences, a new ADR should be created.
