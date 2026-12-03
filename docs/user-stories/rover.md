# Rover — User Stories

## ROVER-STORY-001: Move Rover Forward

**Domain:** ROVER — logical component within the local CLI\
**Priority:** Supporting — rank 3\
**Documentation status:** Approved\
**Implementation status:** Existing forward movement is verified for all four headings.
No production change was needed.

**AS A** rover operator\
**I WANT** the rover to advance one cell in its current heading when the target is clear\
**SO THAT** I can follow the intended route without changing the rover's heading.

**Dependencies:** A valid initial position and heading, an approved forward command, and the
existing occupancy check. The Rover calculates and applies movement; the Map answers occupancy
queries; the Mission Controller coordinates them. See
[FR-3 and FR-4](../architecture/01-introduction-and-goals.md#functional-requirements) and
[Component Interactions](../architecture/05-building-block-view.md#component-interactions).

### Acceptance Criteria — E2E

### SCENARIO 1: Report a forward move across zero
**Scenario ID:** `ROVER-STORY-001-S1`

**GIVEN**
- The rover starts at `(0, 0)` with an empty obstacle map and the heading shown below.

**WHEN**
- The operator runs one `F` command through the CLI.

**THEN**
- The CLI exits with code `0` and writes exactly the expected final state to `stdout`,
  followed by a newline.

| Heading | Expected `stdout` |
|---|---|
| South | `Final position: (0, -1); orientation: S` |
| West | `Final position: (-1, 0); orientation: W` |

### FE and BE Coverage

**FE:** No new sub-story. The E2E scenario uses the existing
[OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution) CLI contract.

**BE:** Reuse the approved Mission scenarios and their test evidence:

| Heading or behavior | Evidence |
|---|---|
| North | [`MISSION-BE-002.2-S1`](mission-management.md#mission-be-0022-apply-a-move-forward-command-to-the-rover): the [single-forward test](../../tests/test_mission_be_002_2.py) asserts `(0, 1, "N")` after one `F`. |
| East | [`MISSION-BE-004.2-S1`](mission-management.md#mission-be-0042-continue-processing-after-blocked-movement): the [continuation test](../../tests/test_mission_be_004_2.py) shows that the only applied `F` starts at `(0, 0)` facing East and ends at `(1, 0, "E")`. |
| South and West | The [parameterized CLI test](../../tests/test_rover_story_001.py) verifies both examples of `ROVER-STORY-001-S1` through the CLI, Mission Controller, Map, and Rover. |
| Occupied target | [`MISSION-STORY-004-S1`](mission-management.md#mission-story-004-avoid-obstacles-and-continue-processing) and [`MISSION-BE-004.1-S1`](mission-management.md#mission-be-0041-check-obstacle-occupancy-before-movement) cover the occupied lookup, no movement call, and unchanged rover state. |

### INFRA Coverage

| Concern | Shared evidence or applicability |
|---|---|
| Deployment / execution | Reuse `MISSION-INFRA-004.1-S2` (Docker image build), `MISSION-INFRA-004.1-S1` (direct CLI with `--network none`), and `MISSION-INFRA-004.1-S3` (containerized pytest). See [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps). Verify the delivery revision; containerized pytest does not replace the direct CLI check. |
| Data store / state | Reuse [`MISSION-INFRA-002.2-S1`](mission-management.md#mission-infra-0022-maintain-rover-state-in-memory-during-command-processing) for in-memory rover state. |
| Event handling | Not applicable. [Command Processing](../architecture/08-cross-cutting-concepts.md#command-processing) is synchronous within one process. |
| Monitoring / observability | Reuse [`MISSION-INFRA-002.4-S1`](mission-management.md#mission-infra-0024-local-observability-of-command-sequence-execution) for final-state observability. |

### Traceability

| Scenario or reference | Parent story | Architecture evidence |
|---|---|---|
| `ROVER-STORY-001-S1` | `ROVER-STORY-001` | [FR-3 and FR-4](../architecture/01-introduction-and-goals.md#functional-requirements), [Runtime Scenario 1](../architecture/06-runtime-view.md#scenario-1--successful-forward-movement), [OD-001](../architecture/11-risks-and-technical-debts.md#od-001-resolution), [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution) |
| `MISSION-BE-002.2-S1` | `MISSION-STORY-002` | [QS-C1](../architecture/10-quality-requirements.md#correctness), [Runtime Scenario 1](../architecture/06-runtime-view.md#scenario-1--successful-forward-movement) |
| `MISSION-BE-004.1-S1`, `MISSION-BE-004.2-S1`, `MISSION-STORY-004-S1` | `MISSION-STORY-004` | [Runtime Scenario 2](../architecture/06-runtime-view.md#scenario-2--blocked-forward-movement), [ADR-002](../architecture/09-architecture-decisions.md#adr-002-continue-command-processing-after-a-blocked-movement) |
| `MISSION-INFRA-004.1-S1`, `MISSION-INFRA-004.1-S2`, `MISSION-INFRA-004.1-S3` | `MISSION-STORY-004` | [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps) |
| `MISSION-INFRA-002.2-S1`, `MISSION-INFRA-002.4-S1` | `MISSION-STORY-002` | [State Management](../architecture/08-cross-cutting-concepts.md#state-management), [QS-U1](../architecture/10-quality-requirements.md#usability) |

### Decisions and Verification Status

[OD-001](../architecture/11-risks-and-technical-debts.md#od-001-resolution) records the
unbounded integer grid as an approved project assumption, not an explicit kata requirement.
[OD-003](../architecture/11-risks-and-technical-debts.md#od-003-resolution) and
[OD-005](../architecture/11-risks-and-technical-debts.md#od-005-resolution) are resolved
and outside this valid-input scenario. See the
[OD-005 verification results](mission-management.md#verification-results-1).

**Coverage-only GREEN:** Both `ROVER-STORY-001-S1` examples passed on their first run
against the existing implementation in `a0878a5`. The test asserts exit code `0` and
exact newline-terminated `stdout`. There was no RED phase, production change, or
refactoring. All 21 local regression tests and applicable Git hooks passed.

**GitHub Actions:** [Run #46955386431](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46955386431)
built the Docker image and passed all 21 containerized tests for `a0878a5`.

**User-provided local Docker evidence:** The user built `kata-tests` in Ubuntu (image
`ecfdd15e0d4d`) and ran the default containerized pytest command: 21 passed in 0.48s.
In separate direct CLI runs with `--network none`, one `F` from `(0, 0)` reported
`Final position: (0, -1); orientation: S` and
`Final position: (-1, 0); orientation: W` for South and West respectively.
This local CLI evidence is separate from the CI build and pytest run.

---

## ROVER-STORY-002: Rotate Rover 90 Degrees

**Domain:** ROVER — logical component within the local CLI\
**Priority:** Supporting — rank 4\
**Documentation status:** Approved\
**Implementation status:** Both turn directions are implemented and verified for all four
headings. No production change was needed.

**AS A** rover operator\
**I WANT** to turn the rover 90 degrees left or right without changing its position\
**SO THAT** it faces the intended direction for the next move.

**Dependencies:** A valid starting position and heading, the existing `L` and `R` commands,
and the final-state output defined by [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution).
The Mission Controller dispatches the turn; the Rover updates its heading without consulting the Map.
See [Component Interactions](../architecture/05-building-block-view.md#component-interactions).

### Acceptance Criteria — E2E

### SCENARIO 1: Turn in place and report the final heading
**Scenario ID:** `ROVER-STORY-002-S1`

**GIVEN**
- The rover is at `(2, 3)` on an empty obstacle map, facing the heading shown below.

**WHEN**
- The operator runs the single CLI command shown below.

**THEN**
- The CLI exits with code `0` and prints exactly the expected final state to `stdout`,
  followed by a newline. The position remains `(2, 3)`.

| Starting heading | Command | Expected `stdout` |
|---|---|---|
| South | `L` | `Final position: (2, 3); orientation: E` |
| West | `R` | `Final position: (2, 3); orientation: N` |

### FE and BE Coverage

**FE:** Reuse [`MISSION-FE-002.1-S1`](mission-management.md#mission-fe-0021-receive-the-rovers-final-position-and-orientation)
for final-state output. The E2E examples use OD-002; no new FE sub-story applies.

**BE:** Reuse [`MISSION-BE-002.3-S1` and `MISSION-BE-002.3-S2`](mission-management.md#mission-be-0023-apply-a-rotation-command-to-the-rover).
Both already require a 90-degree turn in the specified direction, unchanged position, no
Map query, and continued processing. The following are additional verification examples
of those approved scenarios, not new scenarios.

**GIVEN** the Mission Controller holds a Rover at `(2, 3)` with the heading shown below and
a Map whose queries can be observed.\
**WHEN** the controller processes the single rotation command in the row.\
**THEN** the rover remains at `(2, 3)`, faces the expected heading, and the controller
makes no Map query.

| Approved BE scenario | Starting heading | Command | Expected heading |
|---|---|---|---|
| `MISSION-BE-002.3-S1` | West | `L` | South |
| `MISSION-BE-002.3-S2` | South | `R` | West |

The [existing rotation tests](../../tests/test_mission_be_002_3.py) assert unchanged
position for left turns North → West and East → North, and right turns North → East and
East → South. They invoke the Rover directly, so they do not verify the absence of
controller Map queries. Reuse the [command-order test](../../tests/test_mission_be_002_1.py)
and [mixed-command CLI tests](../../tests/test_mission_story_002.py) for continuation after turns.

### INFRA Coverage

| Concern | Shared evidence or applicability |
|---|---|
| Deployment / execution | Reuse `MISSION-INFRA-004.1-S2` (local Docker build), `MISSION-INFRA-004.1-S1` (direct CLI with `--network none`), and `MISSION-INFRA-004.1-S3` (containerized pytest). Verify them separately for the delivery revision using the [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps). |
| Data store / state | Reuse [`MISSION-INFRA-002.2-S1`](mission-management.md#mission-infra-0022-maintain-rover-state-in-memory-during-command-processing) for in-memory rover state. |
| Event handling | Not applicable. [Command Processing](../architecture/08-cross-cutting-concepts.md#command-processing) is synchronous within one process. |
| Monitoring / observability | Reuse [`MISSION-INFRA-002.4-S1`](mission-management.md#mission-infra-0024-local-observability-of-command-sequence-execution) for final-state observability. |

### Traceability

| Scenario or reference | Parent story | Architecture evidence |
|---|---|---|
| `ROVER-STORY-002-S1` | `ROVER-STORY-002` | [FR-3, FR-4, FR-6](../architecture/01-introduction-and-goals.md#functional-requirements), [DC-2](../architecture/02-constraints.md#domain-constraints), [Runtime Scenario 3](../architecture/06-runtime-view.md#scenario-3--rotation), [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution) |
| `MISSION-BE-002.3-S1` (West → South), `MISSION-BE-002.3-S2` (South → West) | `MISSION-STORY-002` | [Runtime Scenario 3](../architecture/06-runtime-view.md#scenario-3--rotation), [Command Processing](../architecture/08-cross-cutting-concepts.md#command-processing), [QS-C2 and QS-C3](../architecture/10-quality-requirements.md#correctness) |
| `MISSION-FE-002.1-S1`, `MISSION-INFRA-002.4-S1` | `MISSION-STORY-002` | [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution), [QS-U1](../architecture/10-quality-requirements.md#usability) |
| `MISSION-INFRA-002.2-S1` | `MISSION-STORY-002` | [State Management](../architecture/08-cross-cutting-concepts.md#state-management), [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state) |
| `MISSION-INFRA-004.1-S1`, `MISSION-INFRA-004.1-S2`, `MISSION-INFRA-004.1-S3` | `MISSION-STORY-004` | [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps), [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state) |

### Decisions and Verification Status

No open decision blocks valid rotation. OD-001 does not affect a turn in place;
[OD-003](../architecture/11-risks-and-technical-debts.md#od-003-resolution) and
[OD-005](../architecture/11-risks-and-technical-debts.md#od-005-resolution) are resolved
and outside this story. See the
[OD-005 verification results](mission-management.md#verification-results-1).
[Runtime Scenario 3](../architecture/06-runtime-view.md#scenario-3--rotation)
specifies that rotation emits no separate confirmation. The CLI reports the final
heading in the mission result defined by OD-002.

**Coverage-only GREEN:** All four examples passed on their first run against existing
production code. There was no RED phase or production change. All 25 local regression
tests and applicable Git hooks passed.

| Scenario | Verification evidence | Commit and Docker CI |
|---|---|---|
| `MISSION-BE-002.3-S1` | [Controller test](../../tests/test_mission_be_002_3.py): West + `L` → South, unchanged `(2, 3)`, zero Map queries. | `7b97066` / [CI #46962763114](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46962763114): image built; 22 tests passed. |
| `MISSION-BE-002.3-S2` | [Controller test](../../tests/test_mission_be_002_3.py): South + `R` → West, unchanged `(2, 3)`, zero Map queries. | `7b18858` / [CI #46962851860](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46962851860): image built; 23 tests passed. |
| `ROVER-STORY-002-S1` | [Parameterized CLI test](../../tests/test_rover_story_002.py): both approved examples exit `0` and report exact newline-terminated `stdout`. | `f0861ea` / [CI #46962959520](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46962959520): image built; 25 tests passed. |

**User-provided local Docker evidence at `f0861ea`:** The user built image `ae221f48a5e2`
in Ubuntu and ran the containerized suite: 25 passed in 0.60s. Separate direct
`--network none` CLI runs at `(2, 3)` reported East for South + `L` and North for
West + `R`, preserving position and exiting `0` in both cases. The shared
`MISSION-INFRA-004.1-S1` invocation (`FRF` from `(0, 0)` facing North with the
obstacle at `(0, 1)`) reported `Blocked movement: obstacle at (0, 1)` and
`Final position: (1, 0); orientation: E`, and exited `0`. These local CLI runs
are separate from the CI build and containerized pytest results.
