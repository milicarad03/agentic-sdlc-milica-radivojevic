# 11 — Risks and Technical Debt

## Overview

This chapter documents architectural risks, the resolution of the five tracked
decisions, and technical-debt observations for the Mars Rover System.

- **Architectural risks** are uncertainties or conditions that could negatively affect the correctness, maintainability, or testability of the system if not addressed before or during implementation.
- **Tracked decisions** record behavioral or implementation questions and their resolutions. An approved decision does not by itself establish implementation or verification.
- **Technical debt** is a known compromise or shortcut that has been accepted and may require additional work in the future. The absence of a database, frameworks, or external services is not technical debt — it is an intentional and approved design choice.

The local CLI is implemented. Existing behavior covered by OD-001 through OD-004
has been verified in delivered stories. The approved OD-005 policy was implemented
and verified in [MISSION-STORY-005](../user-stories/mission-management.md#verification-results-1)
and merged into `main` in [PR #31](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/31)
at `fa38780b490aca1de83988e0e129e4eb7d43c0dd`.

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

### RISK-002: Malformed CLI Input Reaching Mission Execution

| Field | Detail |
|-------|--------|
| **Description** | [OD-002](#od-002-resolution) defines valid CLI input. Before OD-005 was implemented, the parser rejected many malformed arguments but accepted long-option abbreviations and did not validate the entire command sequence. |
| **Potential impact** | An empty or malformed sequence can appear to succeed, and recognized commands in a malformed sequence can change rover state despite the input error. |
| **Likelihood** | Observed with empty sequences, unrecognized command characters, and abbreviated long options. |
| **Mitigation** | Use the existing CLI parser and its error path to reject malformed arguments and invalid command content before mission startup, as specified by [OD-005](#od-005-resolution). Keep diagnostics at the CLI boundary. |
| **Status** | Input format resolved by OD-002; rejection policy resolved by OD-005. The rejection policy was implemented and verified in [MISSION-STORY-005](../user-stories/mission-management.md#verification-results-1) and is merged into `main`. |

---

### RISK-003: Initial Rover Position Coinciding With an Obstacle

| Field | Detail |
|-------|--------|
| **Description** | An otherwise valid initial position can coincide with a supplied obstacle. The available kata requirements do not specify how startup handles this overlap. |
| **Potential impact** | Dispatching commands from an occupied starting cell would violate DC-3. |
| **Likelihood** | Low in normal use, but valid coordinate arguments can describe an overlap. |
| **Mitigation** | Reject the mission before dispatch using the existing Map occupancy query, as specified in [OD-003](#od-003-resolution). |
| **Status** | Implemented, verified, and delivered in [MISSION-STORY-001](../user-stories/mission-management.md#mission-story-001-set-initial-rover-position-and-orientation) ([PR #27](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/27)). The scenario test checks exit `1`, empty `stdout`, the exact `stderr` diagnostic, and zero dispatch. |

---

### RISK-004: Incorrect Coordination Between Mission Controller, Rover, and Map

| Field | Detail |
|-------|--------|
| **Description** | The correctness of the system depends on the Mission Controller querying the Map before allowing a move, and on the Rover not updating its state when a move is blocked. An implementation error in this coordination — such as applying a move before checking the Map, or updating the Rover's state on a blocked move — would violate the invariants in Chapter 6 and ADR-002. |
| **Potential impact** | The rover could move into obstacle positions or report an incorrect final state, directly failing the Correctness quality goal. |
| **Likelihood** | Low if the architecture is followed carefully, but the coordination sequence has multiple steps and is easy to implement incorrectly without adequate tests. |
| **Mitigation** | The controller checks Map occupancy before applying forward movement. [Occupied-target](../../tests/test_mission_be_004_1.py) and [continuation](../../tests/test_mission_be_004_2.py) tests check lookup order, unchanged state for a blocked move, and continued dispatch. The [CLI sequence tests](../../tests/test_mission_story_002.py) check completion and final state. |
| **Status** | Mitigated for the delivered scenarios (QS-C4–QS-C7); retain the tests as regression checks for future coordination changes. |

---

### RISK-005: Insufficient Test Coverage

| Field | Detail |
|-------|--------|
| **Description** | The Testability quality goal requires that movement, rotation, and obstacle detection be exercisable independently. If components are implemented with hidden dependencies or global state, the isolation required for unit testing will be lost. |
| **Potential impact** | Errors in movement, rotation, or obstacle-handling logic may go undetected. Regressions introduced by later changes would be harder to identify. |
| **Likelihood** | Low if the three-component separation is respected during implementation. The risk increases if implementation shortcuts blur the boundaries between components. |
| **Mitigation** | Existing tests cover [forward behavior](../../tests/test_mission_be_002_2.py), [rotation](../../tests/test_mission_be_002_3.py), [in-memory Map occupancy](../../tests/test_mission_infra_004_2.py), and [controller dispatch](../../tests/test_mission_be_002_1.py). Component-level checks run without the CLI; subprocess tests separately exercise the CLI. pytest remains a test dependency only (TC-2). |
| **Status** | Existing tests mitigate the risk for the covered behavior. The historical [post-merge Docker CI run on `main` at `94fdb3e`](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46981376335) passed all 27 tests. That result does not establish exhaustive coverage and predates OD-005 verification. See the separate [MISSION-STORY-005 verification](../user-stories/mission-management.md#verification-results-1). |

---

## Architectural Decisions and Open Questions

All five tracked decisions are resolved. OD-005 was implemented and verified in
MISSION-STORY-005 and merged into `main` via PR #31. Decision status and delivery
status are tracked separately.

| ID | Decision Required | Affects | Notes |
|----|-------------------|---------|-------|
| OD-001 | Grid extent and boundary behavior | Rover movement and its verification | Resolved as an approved project assumption. See [OD-001 resolution](#od-001-resolution). |
| OD-002 | CLI input, command representation, and final output format | CLI argument parsing, user documentation, usability | Resolved. See [OD-002 resolution](#od-002-resolution). |
| OD-003 | Initial position validation when the rover starts on an obstacle | Mission startup and CLI diagnostics | Resolved as an approved project decision. See [OD-003 resolution](#od-003-resolution). |
| OD-004 | Blocked-movement feedback format, stream, and timing | CLI output, Usability quality goal (QS-U2) | Resolved. See [OD-004 resolution](#od-004-resolution). |
| OD-005 | Invalid-input handling for malformed CLI arguments and unrecognized commands | CLI input validation, startup, error reporting, usability and correctness | Resolved as an approved project decision. See [OD-005 resolution](#od-005-resolution). |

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
[OD-003](#od-003-resolution) governs occupied starting cells separately from
[OD-005](#od-005-resolution) input validation.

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
not change ADR-001. The response to malformed arguments is specified separately in
[OD-005](#od-005-resolution).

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
OD-004 are unchanged. [OD-005](#od-005-resolution) validation runs before the
occupancy check.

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
governed by [OD-005](#od-005-resolution).

### OD-005 Resolution

Reject malformed CLI input before starting the mission or dispatching any commands.
This is an **approved project decision, not an original kata requirement**.

| Input | Validation |
|---|---|
| `--position X Y` | Required. Exactly two integers, including valid negative coordinates under [OD-001](#od-001-resolution). |
| `--orientation D` | Required. Exactly one of `N`, `E`, `S`, or `W`. |
| `--obstacle X Y` | Optional and repeatable. Exactly two integers for each supplied pair. |
| `--commands SEQUENCE` | Required. A non-empty string containing only uppercase `F`, `L`, and `R`, without separators. Validate the entire string; do not skip invalid characters or execute a valid prefix. |
| Unsupported arguments | Reject unknown options, abbreviated long options, and stray positional arguments. Preserve existing help and repeated-option behavior. |

For malformed input, the CLI exits with code `2`, leaves `stdout` empty, and writes a
human-readable diagnostic identifying the error to `stderr`, without a traceback.
No commands are dispatched. For an invalid command sequence value, the diagnostic
must contain this stable reason:

```text
--commands must be a non-empty string containing only F, L, and R
```

The usage banner and other implementation-specific parser wording are not part
of the contract. Validate both argument syntax and command content before the
[OD-003](#od-003-resolution) occupancy check. If both validation and occupancy
would fail, report the input error. For otherwise valid input with an occupied
start, retain OD-003's exit `1` and exact diagnostic. Valid missions retain
[OD-002](#od-002-resolution) final output and
[OD-004](#od-004-resolution) non-fatal blocked-movement feedback.

Reuse the existing CLI parser and its error path. Disable long-option
abbreviations and validate the complete command sequence at the CLI boundary
before handing control to mission startup. Validation and diagnostic formatting
stay in the CLI; this decision adds no runtime dependency and changes no
responsibility of the Mission Controller, Rover, or Map under
[ADR-001](09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state).
See [FR-1–FR-3](01-introduction-and-goals.md#functional-requirements) and
[Input Validation and Error Handling](08-cross-cutting-concepts.md#input-validation-and-error-handling).

---

## Technical Debt

The reviewed CLI and component code keeps parsing and diagnostic formatting at
the CLI boundary, mission coordination in the Mission Controller, movement in
the Rover, and obstacle lookups in the Map. The review recorded acceptance of
malformed command content and abbreviated long options as a behavior gap under
RISK-002 and OD-005; it did not establish that the gap was an intentional
shortcut. [MISSION-STORY-005](../user-stories/mission-management.md#verification-results-1)
fixed and verified the gap, and its changes were merged into `main`. These
observations are limited to the reviewed code and tests, not a comprehensive
technical-debt audit.

The following are deliberate design choices, not technical debt:

- In-memory state with no persistence (approved in ADR-001, TC-3).
- No third-party runtime dependencies (approved in ADR-001, TC-2).
- No database, web framework, or external services (approved in ADR-001, Chapter 4).
- Three logical components rather than a more granular decomposition (approved in ADR-001, TC-5).

---

## Mitigation and Follow-up

The table maps risks and decisions to verification evidence and follow-up work.

| Risk / Decision | Related references | Verification or follow-up |
|----------------------|--------------------------|------------------|
| RISK-001 (grid extent) | QS-C1 (movement), [ROVER-STORY-001](../user-stories/rover.md#rover-story-001-move-rover-forward) | Verified. The [CLI tests](../../tests/test_rover_story_001.py) and reported direct network-disabled Docker runs confirm that clear forward moves cross zero on both axes, ending at `(0, -1)` South and `(-1, 0)` West. |
| RISK-002 (malformed CLI input) / OD-005 | [FR-1–FR-3](01-introduction-and-goals.md#functional-requirements), [Input Validation and Error Handling](08-cross-cutting-concepts.md#input-validation-and-error-handling), QS-S1, QS-S2 | Implemented, verified, and merged into `main` via PR #31. The scenario tests directly assert zero occupancy queries and zero command dispatch for malformed input. CI passed at S1 `cc61aad6b199cc4d627a0d9a52690af5b8a99247` ([run 47162384423](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47162384423)) and S2 `ffd7f2f4b300804327515c01324e6e10ef678b19` ([run 47162579774](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47162579774)). The user reported that local Docker on S2 passed all 52 tests and direct CLI checks with valid and invalid input. [Post-merge CI at `fa38780`](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47165907643) built the image and passed all 52 containerized tests. See [MISSION-STORY-005 verification results](../user-stories/mission-management.md#verification-results-1). |
| RISK-003 (initial position on obstacle) | [DC-3](02-constraints.md#domain-constraints), [OD-003](#od-003-resolution), `MISSION-STORY-001-S1` | Verified by the [CLI and dispatch assertions](../../tests/test_mission_story_001.py). The delivered story also records the direct network-disabled Docker rejection. |
| RISK-004 (coordination correctness) | QS-C4, QS-C5, QS-C6, QS-C7 | Existing `MISSION-BE-004.1-S1`, `MISSION-BE-004.2-S1`, and `MISSION-STORY-002-S2`/`S3` verify rejection of an occupied target, continuation, and final state. |
| RISK-005 (test coverage) | QS-T1, QS-T2, QS-T3 | Existing Rover, Map, and Mission Controller tests are in the regression suite. Retain component and CLI coverage, including the [OD-005 verification](../user-stories/mission-management.md#verification-results-1) merged into `main`. |
| OD-004 (blocked-movement feedback) | QS-U2, [MISSION-STORY-004 verification](../user-stories/mission-management.md#implementation-status) | Delivered. `MISSION-FE-004.1-S1`–`S3` verify diagnostic formatting and flush timing, repeated feedback in order, and clear-route silence. The user reported separate exact `stdout` and `stderr` checks with exit `0` for the direct network-disabled Docker run (`MISSION-INFRA-004.3-S1`). |
