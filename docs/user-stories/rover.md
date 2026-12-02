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
OD-003 and OD-005 remain open and outside this valid-input scenario.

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
