# Mission Management — User Stories

## MISSION-STORY-004: Avoid Obstacles and Continue Processing

**Domain:** MISSION
**Priority:** Core — Pareto-guided selection (2 of 8 stories; 25% Core)
**Status:** Complete (Approved) — Manual Exercise
**Architecture Components:** Mission Controller, Rover, Map

### Original User Story

**AS A** rover operator
**I WANT** the rover to avoid obstacles and continue processing subsequent commands
**SO THAT** I can navigate safely without terminating the entire command sequence when a movement is blocked.

### Architecture References

- `docs/architecture/01-introduction-and-goals.md` — FR-4, FR-5, FR-6
- `docs/architecture/05-building-block-view.md` — Component Interactions
- `docs/architecture/06-runtime-view.md` — Scenarios 2, 3, 4
- `docs/architecture/09-architecture-decisions.md` — ADR-002

### Acceptance Criteria

#### SCENARIO 1: Prevent Movement into an Obstacle

**Scenario ID:** `MISSION-STORY-004-S1`

**GIVEN**
- The rover is at a valid position P, facing North.
- The cell immediately north of P contains an obstacle.

**WHEN**
- The Mission Controller processes a move-forward command.

**THEN**
- The Mission Controller detects that the target cell is occupied.
- The rover does not enter the occupied cell.
- The rover's position remains P.
- The rover's orientation remains North.

**Architecture References:** [Chapter 6 — Scenario 2: Blocked Forward Movement](../architecture/06-runtime-view.md#scenario-2--blocked-forward-movement)
and [OD-001 — Unbounded integer grid](../architecture/11-risks-and-technical-debts.md#od-001-resolution).

#### SCENARIO 2: Continue Executing Commands After a Blocked Movement

**Scenario ID:** `MISSION-STORY-004-S2`

**GIVEN**
- The rover starts at a valid position P, facing North.
- The cell immediately north of P contains an obstacle.
- The cell immediately east of P is unoccupied.
- The command sequence consists of move-forward, turn-right, and move-forward.

**WHEN**
- The Mission Controller processes the complete command sequence.

**THEN**
- The first move-forward command is blocked.
- The rover remains at P after the blocked movement.
- The turn-right command changes the rover's orientation to East.
- The final move-forward command moves the rover one cell east of P.
- The rover's final orientation is East.
- All three commands are processed in their original order.

**Architecture References:** Chapter 6 — Scenarios 2, 3, 4; ADR-002.

---

## Frontend Sub-Stories

### MISSION-FE-004.1: Display Blocked Movement Feedback

**Parent Story:** `MISSION-STORY-004`
**Layer:** Frontend — CLI
**Architecture References:** [OD-004 Resolution](../architecture/11-risks-and-technical-debts.md#od-004-resolution), [OD-002 Resolution](../architecture/11-risks-and-technical-debts.md#od-002-resolution), and [QS-U2](../architecture/10-quality-requirements.md#usability).

The CLI owns output formatting. Rover and Map do not print diagnostics. Invalid-input
handling remains out of scope for this story; see
[`MISSION-STORY-005`](#mission-story-005-receive-feedback-for-invalid-input).

**AS A** rover operator
**I WANT** the CLI to indicate when a movement is blocked
**SO THAT** I can understand why the rover did not change its position.

#### SCENARIO 1: Blocked Movement Is Communicated

**Scenario ID:** `MISSION-FE-004.1-S1`

**GIVEN**
- The rover starts at `(0, 0)` facing North, with an obstacle at `(0, 1)` and the cell `(1, 0)` clear.

**WHEN**
- The operator runs the command sequence `FRF`.

**THEN**
- Immediately after detecting the block, and before processing `R`, the CLI writes and flushes exactly `Blocked movement: obstacle at (0, 1)` followed by a newline to `stderr`. This is the only `stderr` line.
- After all commands complete, `stdout` contains exactly `Final position: (1, 0); orientation: E` followed by a newline.
- The CLI exits with code `0`.

#### SCENARIO 2: Every Blocked Attempt Is Reported in Command Order

**Scenario ID:** `MISSION-FE-004.1-S2`

**GIVEN**
- The rover starts at `(0, 0)` facing North, with obstacles at `(0, 1)` and `(2, 0)` and the cell `(1, 0)` clear.

**WHEN**
- The operator runs the command sequence `FFRFF`.

**THEN**
- `stderr` contains exactly these three newline-terminated lines in order, including both attempts against `(0, 1)`:
  ```text
  Blocked movement: obstacle at (0, 1)
  Blocked movement: obstacle at (0, 1)
  Blocked movement: obstacle at (2, 0)
  ```
- Each line is emitted and flushed immediately upon detection, before the next command or, for the last command, before the final result is printed.
- `stdout` contains exactly `Final position: (1, 0); orientation: E` followed by a newline, and the CLI exits with code `0`.

#### SCENARIO 3: A Clear Route Produces No Blocked-Movement Feedback

**Scenario ID:** `MISSION-FE-004.1-S3`

**GIVEN**
- The rover starts at `(0, 0)` facing North with an empty obstacle map.

**WHEN**
- The operator runs the command sequence `FRF`.

**THEN**
- `stderr` contains no blocked-movement feedback.
- `stdout` contains exactly `Final position: (1, 1); orientation: E` followed by a newline, and the CLI exits with code `0`.

---

## Backend Sub-Stories

### MISSION-BE-004.1: Check Obstacle Occupancy Before Movement

**Parent Story:** `MISSION-STORY-004`
**Layer:** Backend — Domain Logic
**Architecture Reference:** Chapter 5 — Component Interactions

**AS A** rover operator
**I WANT** the system to check whether a target cell is occupied before moving
**SO THAT** the rover never enters a cell containing an obstacle.

#### SCENARIO 1: Target Cell Is Occupied

**Scenario ID:** `MISSION-BE-004.1-S1`

**GIVEN**
- The rover has a valid current position and orientation.
- The next cell in its current direction is occupied by an obstacle.

**WHEN**
- The Mission Controller receives a move-forward command.

**THEN**
- The Rover calculates the candidate position without changing its state.
- The Mission Controller queries the Map for that position.
- The Map reports that the position is occupied.
- The Mission Controller does not instruct the Rover to move.
- The Rover's position and orientation remain unchanged.

**Architecture Reference:** Chapter 6 — Runtime Invariants: Position Integrity and No Direct Rover–Map Dependency.

---

### MISSION-BE-004.2: Continue Processing After Blocked Movement

**Parent Story:** `MISSION-STORY-004`
**Layer:** Backend — Command Coordination
**Architecture Reference:** Chapter 9 — ADR-002

**AS A** rover operator
**I WANT** the system to continue processing subsequent commands after a blocked movement
**SO THAT** one obstacle does not cancel the remaining command sequence.

#### SCENARIO 1: Skip Only the Blocked Command

**Scenario ID:** `MISSION-BE-004.2-S1`

**GIVEN**
- The current command is move-forward.
- The target cell contains an obstacle.
- Additional valid commands remain in the sequence.

**WHEN**
- The Mission Controller processes the blocked movement.

**THEN**
- The blocked movement is skipped.
- The Rover's state remains unchanged for that movement.
- The Mission Controller proceeds to the next command.
- The remaining valid commands are processed in their original order.

**Architecture Reference:** Chapter 6 — Scenario 2; ADR-002.

---

## Infrastructure Sub-Stories

### MISSION-INFRA-004.1: Build the Image and Run the CLI and pytest in Local Docker

**Parent Story:** `MISSION-STORY-004`
**Layer:** Infrastructure — Execution
**Architecture References:**
- [Deployment View — Runtime Environment](../architecture/07-deployment-view.md#runtime-environment) and [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state) — single local Python CLI with in-memory state and no external runtime services
- [Technical Constraints](../architecture/02-constraints.md#technical-constraints) — TC-2 (testing tools are not application runtime dependencies), TC-3 (in-memory state), TC-4 (single local process, no network communication)
- [Quality Scenarios — Testability](../architecture/10-quality-requirements.md#testability) — QS-T1, QS-T2, QS-T3; [RISK-005](../architecture/11-risks-and-technical-debts.md#risk-005-insufficient-test-coverage) — test coverage
- [Dockerfile](../../Dockerfile), [requirements.txt](../../requirements.txt), and [CI workflow](../../.github/workflows/ci.yml) — existing image, test dependencies, and `build-and-test` job

**Module 6 deployment requirement (Issue #13):** Local Docker is mandatory for deployment
verification, including a direct CLI run, as documented in the [Deployment View](../architecture/07-deployment-view.md#deployment-steps).
This packaging and execution requirement does not change ADR-001 or the single-process
CLI architecture. No HTTP interface, AWS or other cloud infrastructure, database, or
external runtime service is introduced.

**AS A** developer
**I WANT** to build the image locally and run the Mars Rover CLI and pytest separately inside Docker
**SO THAT** I can verify the application and its tests in the same reproducible environment
without adding application runtime dependencies.

#### SCENARIO 1: Run the Mars Rover CLI Directly Inside Local Docker

**Scenario ID:** `MISSION-INFRA-004.1-S1`

**GIVEN**
- The `kata-tests` image was built locally in `MISSION-INFRA-004.1-S2`.
- The rover starts at `(0, 0)` facing North, with an obstacle at `(0, 1)`, and the command
  sequence is `FRF`.

**WHEN**
- The developer runs:
  ```sh
  docker run --rm --network none kata-tests python mars_rover.py --position 0 0 --orientation N --commands FRF --obstacle 0 1
  ```

**THEN**
- Docker runs the CLI instead of the image's default pytest command, with container
  networking disabled.
- The CLI skips the blocked move, completes the sequence, and prints
  `Final position: (1, 0); orientation: E` to standard output.
- The container exits with code `0` without requiring HTTP, a database, an external service,
  or an application framework.

*Architecture references: [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state),
[ADR-002](../architecture/09-architecture-decisions.md#adr-002-continue-command-processing-after-a-blocked-movement),
[OD-002 Resolution](../architecture/11-risks-and-technical-debts.md#od-002-resolution),
and [Correctness — QS-C6](../architecture/10-quality-requirements.md#correctness).
The Docker invocation uses the existing [Dockerfile](../../Dockerfile).*

---

#### SCENARIO 2: Docker Image Builds Successfully With Dependencies Installed

**Scenario ID:** `MISSION-INFRA-004.1-S2`

**GIVEN**
- Docker is installed and its daemon is accessible locally.
- The repository root contains a `Dockerfile` based on `python:3.12-slim`.
- The repository root contains a `requirements.txt` listing `pytest>=8,<10`.
- The `.dockerignore` excludes `.git/`, `.venv/`, `__pycache__/`, and other non-essential paths.

**WHEN**
- The command `docker build -t kata-tests .` is executed from the repository root.

**THEN**
- The Docker build exits with code `0`.
- The `pip install --no-cache-dir -r requirements.txt` step completes, installing pytest
  into the image.
- The image tagged `kata-tests` is available locally.
- pytest is installed for testing only; the CLI requires no third-party runtime dependencies,
  consistent with TC-2.

*Architecture references: [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state)
and [TC-2](../architecture/02-constraints.md#technical-constraints) distinguish application
runtime from testing tools. The [Dockerfile](../../Dockerfile) defines the build.*

**Historical evidence:** Module 5 CI run `46171607891` built the Docker image. This is not
verification of the Module 6 working tree.

---

#### SCENARIO 3: pytest Discovers and Executes Tests Inside the Docker Container

**Scenario ID:** `MISSION-INFRA-004.1-S3`

**GIVEN**
- The Docker image `kata-tests` has been built successfully (see MISSION-INFRA-004.1-S2).
- The image contains `tests/` with at least one pytest-discoverable test file
  (a file named `test_*.py` or `*_test.py`).

**WHEN**
- The developer runs `docker run --rm kata-tests` without a command override.

**THEN**
- The image's default command, `python -m pytest tests/ -v --tb=short`, starts pytest
  inside the container.
- pytest collects at least one test under `tests/`, executes the collected tests, and reports
  the results on standard output.
- The container returns pytest's exit code: `0` for a successful run or non-zero on failure,
  including when no tests are collected.
- No network connection, database, or external service is required.

*Architecture references: [QS-T1, QS-T2, QS-T3](../architecture/10-quality-requirements.md#testability),
[RISK-005](../architecture/11-risks-and-technical-debts.md#risk-005-insufficient-test-coverage),
and [Crosscutting Concepts — Testability](../architecture/08-cross-cutting-concepts.md#testability).
See the [Dockerfile](../../Dockerfile) default command and the [CI workflow](../../.github/workflows/ci.yml)
`Run tests inside Docker` step.*

**Module 4 status — blocked:** The `tests/` directory did not exist at the end of Module 4.
This scenario could not pass at that stage.

**Module 5 historical evidence — verified passed:** During Module 5, the `tests/` directory was created
and pytest tests were implemented under `tests/test_mission_be_002_2.py`. The Docker CI
pipeline (`build-and-test` job, run ID 46171607891) executed the `Run tests inside Docker`
step successfully on branch `feature/rover-move-forward`, with all tests passing and the
job completing with status `success`. This is not a fresh Module 6 test run.

---

### MISSION-INFRA-004.2: Store Obstacle Data in Memory

**Parent Story:** `MISSION-STORY-004`
**Layer:** Infrastructure — Data Storage
**Architecture References:** Chapter 5 — Map; Chapter 9 — ADR-001

**AS A** developer
**I WANT** the system to store obstacle positions in memory during execution
**SO THAT** obstacle detection does not require persistent storage.

#### SCENARIO 1: Query In-Memory Obstacle Data

**Scenario ID:** `MISSION-INFRA-004.2-S1`

**GIVEN**
- The CLI is running inside the local Docker container described in `MISSION-INFRA-004.1-S1`.
- The Map contains an in-memory collection of obstacle positions.

**WHEN**
- The Mission Controller queries whether a position is occupied.

**THEN**
- The Map returns the correct occupancy result.
- No database access is performed.
- The obstacle collection remains unchanged.

**Architecture Reference:** Chapter 6 — Runtime Invariant: Obstacle Immutability.

---

### MISSION-INFRA-004.3: Provide Local Observability

**Parent Story:** `MISSION-STORY-004`
**Layer:** Infrastructure — Monitoring and Observability
**Architecture References:** [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps), [OD-004 Resolution](../architecture/11-risks-and-technical-debts.md#od-004-resolution), and [QS-U2](../architecture/10-quality-requirements.md#usability).

**AS A** developer
**I WANT** the application's CLI output to make obstacle avoidance observable
**SO THAT** I can inspect its behavior during local execution.

#### SCENARIO 1: Observe the Result of a Blocked Movement

**Scenario ID:** `MISSION-INFRA-004.3-S1`

**GIVEN**
- The CLI feedback scenarios `MISSION-FE-004.1-S1` through `MISSION-FE-004.1-S3` are GREEN, and the local `kata-tests` image contains that implementation.

**WHEN**
- The developer repeats the exact direct CLI invocation in `MISSION-INFRA-004.1-S1` with container networking disabled and captures `stdout` and `stderr` separately.

**THEN**
- `stdout` contains exactly `Final position: (1, 0); orientation: E` followed by a newline.
- `stderr` contains exactly `Blocked movement: obstacle at (0, 1)` followed by a newline.
- The container exits with code `0`.
- No centralized monitoring service is required.

**Verification dependency:** Full observability verification runs only after the FE implementation is GREEN. The shared `MISSION-INFRA-004.1` checks can run before FE and do not require blocked-movement feedback. The FE scenarios own feedback timing and formatting; this check verifies that the two streams remain observable in local Docker.

### Infrastructure Scope

| Concern | Approach |
|---|---|
| Deployment / execution | Local Docker is required: build the image (`MISSION-INFRA-004.1-S2`), run the CLI with networking disabled (`MISSION-INFRA-004.1-S1`), and run pytest separately (`MISSION-INFRA-004.1-S3`). |
| Data Store | In-memory obstacle collection |
| Event Handling | Not applicable — synchronous command processing |
| Monitoring | CLI feedback in local Docker (`MISSION-INFRA-004.3-S1`), verified after the OD-004 FE scenarios are GREEN. |
| External Services | None |

---

## Traceability Summary

| Scenario ID | Architecture Reference |
|---|---|
| MISSION-STORY-004-S1 | `MISSION-STORY-004` — [Chapter 6: Blocked Forward Movement](../architecture/06-runtime-view.md#scenario-2--blocked-forward-movement), [OD-001](../architecture/11-risks-and-technical-debts.md#od-001-resolution) |
| MISSION-STORY-004-S2 | `MISSION-STORY-004` — Chapter 6: Command Sequence Completion; ADR-002 |
| MISSION-FE-004.1-S1 | `MISSION-STORY-004` / `MISSION-FE-004.1` — [OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution), [QS-U2](../architecture/10-quality-requirements.md#usability) |
| MISSION-FE-004.1-S2 | `MISSION-STORY-004` / `MISSION-FE-004.1` — [OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution): ordered feedback for every blocked attempt |
| MISSION-FE-004.1-S3 | `MISSION-STORY-004` / `MISSION-FE-004.1` — [OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution): silence on successful commands; [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution): final result |
| MISSION-BE-004.1-S1 | `MISSION-STORY-004` / `MISSION-BE-004.1` — Chapter 5: Component Interactions; Chapter 6: Runtime Invariants |
| MISSION-BE-004.2-S1 | `MISSION-STORY-004` / `MISSION-BE-004.2` — Chapter 6: Blocked Forward Movement; ADR-002 |
| MISSION-INFRA-004.1-S1 | `MISSION-STORY-004` / `MISSION-INFRA-004.1` — [ADR-001 and ADR-002](../architecture/09-architecture-decisions.md), [OD-002 Resolution](../architecture/11-risks-and-technical-debts.md#od-002-resolution), [QS-C6](../architecture/10-quality-requirements.md#correctness), [Dockerfile](../../Dockerfile) — direct CLI run with networking disabled |
| MISSION-INFRA-004.1-S2 | `MISSION-STORY-004` / `MISSION-INFRA-004.1` — [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state), [TC-2](../architecture/02-constraints.md#technical-constraints), [Dockerfile](../../Dockerfile) and [requirements.txt](../../requirements.txt) — image build |
| MISSION-INFRA-004.1-S3 | `MISSION-STORY-004` / `MISSION-INFRA-004.1` — [QS-T1, QS-T2, QS-T3](../architecture/10-quality-requirements.md#testability), [RISK-005](../architecture/11-risks-and-technical-debts.md#risk-005-insufficient-test-coverage), [Dockerfile](../../Dockerfile) and [CI workflow](../../.github/workflows/ci.yml) — pytest run |
| MISSION-INFRA-004.2-S1 | `MISSION-STORY-004` / `MISSION-INFRA-004.2` — [Map](../architecture/05-building-block-view.md#map), [Runtime Invariants](../architecture/06-runtime-view.md#runtime-invariants), [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state) |
| MISSION-INFRA-004.3-S1 | `MISSION-STORY-004` / `MISSION-INFRA-004.3` — [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps), [OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution), [QS-U2](../architecture/10-quality-requirements.md#usability) |

---

## Decisions and Constraints

All five tracked decisions are [resolved](../architecture/11-risks-and-technical-debts.md#architectural-decisions-and-open-questions).
OD-001 defines the unbounded grid assumption. OD-003 governs occupied starts with otherwise
valid input; OD-005 governs malformed input before startup. Neither startup rejection is
an in-mission blocked move.

[OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution) and
[OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution) are resolved
and govern the CLI fixtures and feedback expectations.

The application must remain consistent with ADR-001 and ADR-002.

## Implementation Status

**Module 6 — implemented and verified: all 12 approved scenarios.** At implementation
revision `2ead8b3`, all 19 tests passed locally and in Docker. GitHub Actions
[run #46935490426][story-004-final-ci] verified the image build and containerized pytest,
not the separate direct CLI invocation.

| Scenario | Verification and TDD classification | Increment / CI |
|---|---|---|
| `MISSION-INFRA-004.1-S1` | Verification only. The user ran the direct CLI in local Docker with `--network none`, observed the expected final `stdout` and exit code `0`. The [CLI entry-point test](../../tests/test_mission_infra_004_1.py) also checks the final controller state. | User-provided local Docker evidence below |
| `MISSION-INFRA-004.1-S2` | Verification only. The [Dockerfile](../../Dockerfile) builds `kata-tests` and installs pytest as a test dependency, not a CLI runtime dependency. | User-provided local build and [CI #46935490426][story-004-final-ci] |
| `MISSION-INFRA-004.1-S3` | Verification only. The image's default pytest command collected and passed all 19 tests, exiting successfully. | [CI #46935490426][story-004-final-ci] |
| `MISSION-INFRA-004.2-S1` | Coverage-only GREEN. The [storage test](../../tests/test_mission_infra_004_2.py) checks occupied and clear lookups and an unchanged obstacle set; the lookup is in memory with no database access. | `01ab367` / [CI #46932655702](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46932655702) |
| `MISSION-INFRA-004.3-S1` | Verification only. The user verified exact `stdout`, exact `stderr`, and exit code `0` in the direct network-disabled Docker CLI run. | User-provided local Docker evidence below |
| `MISSION-BE-004.1-S1` | Coverage-only GREEN. The [occupied-target test](../../tests/test_mission_be_004_1.py) checks the non-mutating candidate calculation, exact occupied lookup, no movement call, and unchanged position and heading. | `0de990e` / [CI #46933769409](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46933769409) |
| `MISSION-BE-004.2-S1` | Coverage-only GREEN. The [continuation test](../../tests/test_mission_be_004_2.py) checks unchanged state at the block and that the turn and clear move run in order. | `89029d3` / [CI #46934085814](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46934085814) |
| `MISSION-FE-004.1-S1` | Genuine RED → GREEN. The [flush-before-turn test](../../tests/test_mission_fe_004_1.py) initially found no diagnostic before `R`. The controller now reports blocked coordinates synchronously; the CLI writes and flushes the exact `stderr` line and preserves final `stdout`. The [blocked-route subprocess test](../../tests/test_mission_story_002.py) checks exit code `0`. | `b1e44ec` / [CI #46934611518](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46934611518) |
| `MISSION-FE-004.1-S2` | Coverage-only GREEN. The [ordered-feedback test](../../tests/test_mission_fe_004_1.py) checks all three `FFRFF` diagnostics, including duplicates, flush timing, and exact `stdout`. A separate direct CLI check confirmed exit code `0`. | `bab7f63` / [CI #46935022644](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46935022644) |
| `MISSION-FE-004.1-S3` | Coverage-only GREEN. The existing [clear-route subprocess test](../../tests/test_mission_story_002.py) now checks empty `stderr` alongside exact `stdout` and exit code `0`. | `a72a74c` / [CI #46935105351](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46935105351) |
| `MISSION-STORY-004-S1` | Coverage-only GREEN. The North-facing case of the [occupied-target test](../../tests/test_mission_be_004_1.py) checks one blocked `F`, no movement call, and unchanged North-facing state. | `2ead8b3` / [CI #46935490426][story-004-final-ci] |
| `MISSION-STORY-004-S2` | Verification only. The [FE-S1 test](../../tests/test_mission_fe_004_1.py) observes the block before the turn; the [continuation test](../../tests/test_mission_be_004_2.py) checks intermediate state, command order and final state; the [blocked-route subprocess test](../../tests/test_mission_story_002.py) checks final `stdout` and exit code `0`. | Existing tests / [CI #46935490426][story-004-final-ci]; no separate commit |

Coverage-only GREEN tests passed on their first run against existing behavior, with no RED
phase or production changes. No refactoring was needed for these increments or for FE-S1.
Verification-only scenarios did not require new tests or separate commits.

**User-provided local Docker evidence:** At `2ead8b3`, the user built image `c2d1db29b093`
as `kata-tests:latest` in an Ubuntu terminal. The documented `FRF` invocation with
`--network none` exited `0`. Byte-for-byte comparisons confirmed `stdout` was exactly
`Final position: (1, 0); orientation: E` and `stderr` was exactly
`Blocked movement: obstacle at (0, 1)`, each with its trailing newline.

[story-004-final-ci]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46935490426

---

## MISSION-STORY-002: Execute Command Sequence and Receive Final State

**Domain:** MISSION
**Priority:** Core — Pareto 25%
**Status:** Complete (Approved) — Module 3
**Architecture Components:** Mission Controller, Rover, Map

### Original User Story

**AS A** rover operator
**I WANT** to submit a sequence of movement and rotation commands and receive the rover's final
position and orientation
**SO THAT** I can determine where the rover ends up after a complete mission run.

### Architecture References

- [`../architecture/01-introduction-and-goals.md`](../architecture/01-introduction-and-goals.md) — FR-4, FR-6
- [`../architecture/05-building-block-view.md`](../architecture/05-building-block-view.md) — Mission Controller, Component Interactions
- [`../architecture/06-runtime-view.md`](../architecture/06-runtime-view.md) — Scenario 1 (Successful Forward Movement), Scenario 3 (Rotation), Scenario 4 (Command Sequence Completion)
- [`../architecture/08-cross-cutting-concepts.md`](../architecture/08-cross-cutting-concepts.md) — Command Processing, State Management
- [`../architecture/09-architecture-decisions.md`](../architecture/09-architecture-decisions.md) — ADR-001, ADR-002
- [`../architecture/10-quality-requirements.md`](../architecture/10-quality-requirements.md) — QS-C1, QS-C2, QS-C3, QS-C6, QS-C7, QS-T3, QS-U1

### Acceptance Criteria

#### SCENARIO 1: All Commands Execute Successfully With No Obstacles

**Scenario ID:** `MISSION-STORY-002-S1`

**GIVEN**
- The rover is initialised at a known position and orientation.
- No obstacles are present at any position the rover will visit.
- A command sequence containing at least one move-forward and one rotation command is provided.

**WHEN**
- The Mission Controller processes the complete command sequence.

**THEN**
- Each command is executed in the order it was provided.
- The rover's position is updated after each unblocked move-forward command.
- The rover's orientation is updated after each rotation command.
- The final position and orientation are returned to the user.

*Architecture reference: Ch. 6 Scenario 4 — Command Sequence Completion; Ch. 6 Scenario 1 —
Successful Forward Movement; Ch. 6 Scenario 3 — Rotation.*

---

#### SCENARIO 2: Command Sequence Containing a Blocked Move Completes Fully

**Scenario ID:** `MISSION-STORY-002-S2`

**GIVEN**
- The rover is initialised at a starting position P facing North, with an obstacle at the
  cell immediately north of P (test fixture from Ch. 10 QS-C6: P = (0, 0), obstacle at (0, 1)).
- The command sequence is: Forward, Right, Forward.

**WHEN**
- The Mission Controller processes the complete command sequence.

**THEN**
- The first Forward command is blocked; the rover remains at P facing North.
- The Right command changes the rover's orientation to East.
- The second Forward command moves the rover one step east of P.
- The final state returned reflects that outcome.
- All three commands are processed; the sequence does not terminate early.

*Architecture reference: Ch. 10 QS-C6; ADR-002 — Continue Command Processing After a Blocked
Movement. The specific coordinate values in QS-C6 are used as the stated test fixture; no
general coordinate convention beyond those scenarios is assumed.*

*Note: The obstacle-blocking mechanism is defined in MISSION-STORY-004. This scenario focuses
on full sequence completion and correct final state reporting.*

---

#### SCENARIO 3: Multi-Step Sequence With Mixed Commands Produces Correct Final State

**Scenario ID:** `MISSION-STORY-002-S3`

**GIVEN**
- The rover is initialised at a starting position P facing North, with an obstacle at the
  cell immediately north of P (test fixture from Ch. 10 QS-C7: P = (0, 0), obstacle at (0, 1)).
- The command sequence is: Forward, Right, Forward, Left, Forward.

**WHEN**
- The Mission Controller processes the complete command sequence.

**THEN**
- The first Forward is blocked; the rover remains at P facing North.
- Right changes orientation to East.
- The second Forward moves the rover one step east of P.
- Left changes orientation to North.
- The third Forward moves the rover one step north from that position.
- The final state returned reflects that outcome.

*Architecture reference: Ch. 10 QS-C7. Coordinate values are from the QS-C7 test fixture.*

---

## Frontend Sub-Stories

### MISSION-FE-002.1: Receive the Rover's Final Position and Orientation

**Parent Story:** `MISSION-STORY-002`
**Layer:** Frontend — CLI
**Architecture Reference:** [`../architecture/01-introduction-and-goals.md`](../architecture/01-introduction-and-goals.md) — FR-6, Quality Goal 5 (Usability); [`../architecture/10-quality-requirements.md`](../architecture/10-quality-requirements.md) — QS-U1

**AS A** rover operator
**I WANT** the CLI to display the rover's final position and orientation after the command
sequence completes
**SO THAT** I can read the result of the mission run directly from the terminal.

#### SCENARIO 1: Final State Is Displayed After a Completed Sequence

**Scenario ID:** `MISSION-FE-002.1-S1`

**GIVEN**
- The Mission Controller has finished processing all commands in the sequence.
- The rover has a definite final position and orientation.

**WHEN**
- The application completes execution.

**THEN**
- The final position and orientation are printed to standard output in a human-readable format.
- The output correctly represents the rover's actual final state.
- The output is produced before the process exits.

**Resolved Decision:** [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution)
documents the approved CLI arguments and final output format.

*Architecture reference: Ch. 10 QS-U1 — human-readable output; Ch. 3 — Output direction:
Mars Rover System → User via CLI (stdout); FR-6 (Ch. 1) — report resulting position and
orientation when command processing ends.*

---

## Backend Sub-Stories

### MISSION-BE-002.1: Process Each Command in Sequence Order

**Parent Story:** `MISSION-STORY-002`
**Layer:** Backend — Command Coordination
**Architecture Reference:** [`../architecture/05-building-block-view.md`](../architecture/05-building-block-view.md) — Mission Controller; [`../architecture/06-runtime-view.md`](../architecture/06-runtime-view.md) — Scenario 4; [`../architecture/08-cross-cutting-concepts.md`](../architecture/08-cross-cutting-concepts.md) — Command Processing

**AS A** rover operator
**I WANT** the Mission Controller to execute each command in the order it was provided
**SO THAT** the rover's final state reflects the intended command sequence without reordering
or skipping valid commands.

#### SCENARIO 1: Commands Are Dispatched in Submission Order

**Scenario ID:** `MISSION-BE-002.1-S1`

**GIVEN**
- The Mission Controller holds a command sequence of two or more commands.
- The rover is in a known initial state.
- No command in the sequence is blocked by an obstacle.

**WHEN**
- The Mission Controller iterates over the command sequence.

**THEN**
- Each command is dispatched exactly once, in the order it appears in the sequence.
- No command is skipped, repeated, or reordered.
- After the final command, the rover's state reflects all commands having been applied in order.

*Architecture reference: Ch. 6 Scenario 4 step 1 — "processes each command in sequence in
order"; Ch. 8 — "Commands are processed one at a time, in order, from first to last."*

---

### MISSION-BE-002.2: Apply a Move-Forward Command to the Rover

**Parent Story:** `MISSION-STORY-002`
**Layer:** Backend — Domain Logic
**Architecture Reference:** [`../architecture/05-building-block-view.md`](../architecture/05-building-block-view.md) — Component Interactions; [`../architecture/06-runtime-view.md`](../architecture/06-runtime-view.md) — Scenario 1; [`../architecture/10-quality-requirements.md`](../architecture/10-quality-requirements.md) — QS-C1

**AS A** rover operator
**I WANT** a move-forward command to advance the rover one step in its current direction when
the target position is clear
**SO THAT** the rover moves through the grid as commanded.

#### SCENARIO 1: Rover Advances One Step on an Unblocked Move-Forward

**Scenario ID:** `MISSION-BE-002.2-S1`

**GIVEN**
- The rover is at a known position P with a known orientation.
- The Mission Controller receives a move-forward command.
- The Map reports that the candidate position is not occupied by an obstacle.

**WHEN**
- The Mission Controller instructs the Rover to apply the movement.

**THEN**
- The Rover updates its position to the candidate position.
- The Rover's orientation remains unchanged.
- The Mission Controller proceeds to the next command.

*Architecture reference: Ch. 6 Scenario 1 steps 4–6; Ch. 6 Runtime Invariant — Position
Integrity; Ch. 10 QS-C1.*

---

### MISSION-BE-002.3: Apply a Rotation Command to the Rover

**Parent Story:** `MISSION-STORY-002`
**Layer:** Backend — Domain Logic
**Architecture Reference:** [`../architecture/05-building-block-view.md`](../architecture/05-building-block-view.md) — Component Interactions; [`../architecture/06-runtime-view.md`](../architecture/06-runtime-view.md) — Scenario 3; [`../architecture/10-quality-requirements.md`](../architecture/10-quality-requirements.md) — QS-C2, QS-C3

**AS A** rover operator
**I WANT** a rotation command to change the rover's orientation by 90 degrees without moving it
**SO THAT** the rover faces the intended direction for subsequent move-forward commands.

#### SCENARIO 1: Left Rotation Updates Orientation Without Changing Position

**Scenario ID:** `MISSION-BE-002.3-S1`

**GIVEN**
- The rover is at a known position with a known orientation.
- The Mission Controller receives a rotate-left command.

**WHEN**
- The Mission Controller instructs the Rover to rotate left.

**THEN**
- The Rover's orientation changes 90 degrees to the left (e.g. North → West).
- The Rover's position remains unchanged.
- No Map query is made.
- The Mission Controller proceeds to the next command.

*Architecture reference: Ch. 6 Scenario 3; Ch. 8 — "No Map query is required. Rotation does
not change the rover's position"; Ch. 10 QS-C2.*

#### SCENARIO 2: Right Rotation Updates Orientation Without Changing Position

**Scenario ID:** `MISSION-BE-002.3-S2`

**GIVEN**
- The rover is at a known position with a known orientation.
- The Mission Controller receives a rotate-right command.

**WHEN**
- The Mission Controller instructs the Rover to rotate right.

**THEN**
- The Rover's orientation changes 90 degrees to the right (e.g. North → East).
- The Rover's position remains unchanged.
- No Map query is made.
- The Mission Controller proceeds to the next command.

*Architecture reference: Ch. 6 Scenario 3; Ch. 10 QS-C3.*

---

### MISSION-BE-002.4: Retrieve Final Rover State After All Commands Are Processed

**Parent Story:** `MISSION-STORY-002`
**Layer:** Backend — Domain Logic
**Architecture Reference:** [`../architecture/06-runtime-view.md`](../architecture/06-runtime-view.md) — Scenario 4; [`../architecture/01-introduction-and-goals.md`](../architecture/01-introduction-and-goals.md) — FR-6

**AS A** rover operator
**I WANT** the Mission Controller to retrieve and return the rover's position and orientation
once all commands have been processed
**SO THAT** the final state of the mission is available to report to the user.

#### SCENARIO 1: Final State Is Retrieved After Full Sequence Execution

**Scenario ID:** `MISSION-BE-002.4-S1`

**GIVEN**
- The Mission Controller has dispatched and processed every command in the sequence.
- The Rover holds the definitive final position and orientation in memory.

**WHEN**
- The Mission Controller retrieves the rover's current state.

**THEN**
- The returned position and orientation reflect all commands that were applied.
- The state is consistent with the runtime invariants: position updated only on permitted
  moves, orientation updated on each rotation.
- The retrieved state is passed to the output layer for reporting.

*Architecture reference: Ch. 6 Scenario 4 steps 2–3; Ch. 6 Runtime Invariants — Position
Integrity; FR-6 (Ch. 1) — report resulting position and orientation when command processing
ends.*

---

## Infrastructure Sub-Stories

### MISSION-INFRA-002.1: Deploy and Execute in Local Docker

**Parent Story:** `MISSION-STORY-002`
**Layer:** Infrastructure — Deployment / Execution
**Architecture References:** [`../architecture/07-deployment-view.md`](../architecture/07-deployment-view.md) — Runtime Environment; [`../architecture/09-architecture-decisions.md`](../architecture/09-architecture-decisions.md) — ADR-001; [`../architecture/02-constraints.md`](../architecture/02-constraints.md) — TC-2

**Shared infrastructure reference — not an independent sub-story.**

This entry records that the deployment and execution concern for MISSION-STORY-002 is covered
by `MISSION-INFRA-004.1`, the canonical infrastructure sub-story defined in the
MISSION-STORY-004 bundle.

Module 6 requires three separate checks, consistent with ADR-001 and TC-2:

- **Image build (`MISSION-INFRA-004.1-S2`):** Build `kata-tests` locally with test dependencies.
- **CLI execution (`MISSION-INFRA-004.1-S1`):** Override the image's default pytest command
  to run the single Python CLI process with container networking disabled.
- **Test execution (`MISSION-INFRA-004.1-S3`):** Run the image's default command to discover
  and execute tests in pytest. The Module 5 Docker CI pass is historical evidence.

No separate scenario is defined here; doing so would duplicate requirements already specified
and traceable in those sub-stories.

---

### MISSION-INFRA-002.2: Maintain Rover State in Memory During Command Processing

**Parent Story:** `MISSION-STORY-002`
**Layer:** Infrastructure — Data Storage / State
**Architecture Reference:** [`../architecture/08-cross-cutting-concepts.md`](../architecture/08-cross-cutting-concepts.md) — State Management; [`../architecture/09-architecture-decisions.md`](../architecture/09-architecture-decisions.md) — ADR-001; [`../architecture/02-constraints.md`](../architecture/02-constraints.md) — TC-3

**AS A** developer
**I WANT** the rover's position and orientation to be held in memory throughout command
sequence execution
**SO THAT** each command operates on the current accumulated state without requiring any
external storage.

#### SCENARIO 1: Rover State Is Updated and Readable In-Memory Throughout Execution

**Scenario ID:** `MISSION-INFRA-002.2-S1`

**GIVEN**
- The CLI is running as a single Python process inside the local Docker container described
  in `MISSION-INFRA-004.1-S1`.
- The Rover has been initialised with a known position and orientation.
- The Mission Controller is processing a command sequence.

**WHEN**
- One or more commands are applied to the Rover.

**THEN**
- The Rover's updated position and orientation are immediately available in memory for the
  next command.
- No file system write, database write, or network call is performed at any point during
  execution.
- When the process exits, all state is discarded.

*Architecture reference: Ch. 8 State Management table — "Rover position: updated after each
permitted move-forward, discarded on process exit"; ADR-001 — in-memory state; TC-3 — no
database or file-based persistence.*

---

### MISSION-INFRA-002.3: Event Handling

**Parent Story:** `MISSION-STORY-002`
**Layer:** Infrastructure — Event Handling

**Not applicable.** The Mars Rover System processes commands synchronously within a single
process using direct in-memory calls. There is no event bus, message broker, asynchronous
dispatch, or inter-process communication. Command processing is a sequential loop inside
the Mission Controller.

*Architecture reference: Ch. 6 — "All behavior occurs within a single process... through
direct in-memory calls with no network communication or asynchronous messaging"; ADR-001 —
single local process.*

---

### MISSION-INFRA-002.4: Local Observability of Command Sequence Execution

**Parent Story:** `MISSION-STORY-002`
**Layer:** Infrastructure — Monitoring / Observability
**Architecture Reference:** [`../architecture/10-quality-requirements.md`](../architecture/10-quality-requirements.md) — QS-U1; [`../architecture/01-introduction-and-goals.md`](../architecture/01-introduction-and-goals.md) — Quality Goal 5 (Usability)

**AS A** developer
**I WANT** the application's standard output to make the result of a command sequence run
observable
**SO THAT** I can verify correct execution during local development and testing without a
monitoring service.

#### SCENARIO 1: Final State Is Observable From Standard Output

**Scenario ID:** `MISSION-INFRA-002.4-S1`

**GIVEN**
- The application has completed processing a command sequence.
- The CLI is running inside the local Docker container described in `MISSION-INFRA-004.1-S1`,
  with container standard output visible in the local terminal.

**WHEN**
- The application prints its result and exits.

**THEN**
- The final rover position and orientation appear on standard output.
- No external monitoring service, log aggregator, or telemetry system is required.
- The output is sufficient to verify the result of the run.

*Architecture reference: Ch. 10 QS-U1; Ch. 3 — Output: Mars Rover System → User via CLI
(stdout); Ch. 7 — "The User runs the application from a terminal... prints the result, and
exits."*

### Infrastructure Scope

| Concern | Approach |
|---------|----------|
| Deployment / execution | Shared with `MISSION-INFRA-004.1`: local image build (S2), direct CLI execution with networking disabled (S1), and separate pytest execution inside Docker (S3). |
| Data store / state | In-memory rover position and orientation — MISSION-INFRA-002.2 |
| Event handling | Not applicable — synchronous, single-process execution |
| Monitoring / observability | Container standard output in the local terminal — `MISSION-INFRA-002.4`. |
| External services | None |

---

## Traceability Table

| Scenario ID | Parent story | Architecture reference |
|-------------|--------------|------------------------|
| MISSION-STORY-002-S1 | MISSION-STORY-002 | Ch. 6 Scenarios 1, 3, 4; FR-4, FR-6 (Ch. 1) |
| MISSION-STORY-002-S2 | MISSION-STORY-002 | Ch. 10 QS-C6; ADR-002; Ch. 6 Scenario 2 |
| MISSION-STORY-002-S3 | MISSION-STORY-002 | Ch. 10 QS-C7 |
| MISSION-FE-002.1-S1 | MISSION-FE-002.1 | Ch. 10 QS-U1; FR-6 (Ch. 1); Ch. 3 output direction |
| MISSION-BE-002.1-S1 | MISSION-BE-002.1 | Ch. 6 Scenario 4 step 1; Ch. 8 Command Processing |
| MISSION-BE-002.2-S1 | MISSION-BE-002.2 | Ch. 6 Scenario 1 steps 4–6; Ch. 10 QS-C1 |
| MISSION-BE-002.3-S1 | MISSION-BE-002.3 | Ch. 6 Scenario 3; Ch. 10 QS-C2 |
| MISSION-BE-002.3-S2 | MISSION-BE-002.3 | Ch. 6 Scenario 3; Ch. 10 QS-C3 |
| MISSION-BE-002.4-S1 | MISSION-BE-002.4 | Ch. 6 Scenario 4 steps 2–3; FR-6 (Ch. 1) |
| MISSION-INFRA-002.1 | MISSION-INFRA-002.1 | Shared with `MISSION-INFRA-004.1`: S2 (image build), S1 (direct CLI with networking disabled), S3 (pytest) — no independent scenario; [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state), [TC-2 and TC-4](../architecture/02-constraints.md#technical-constraints), [Dockerfile](../../Dockerfile) |
| MISSION-INFRA-002.2-S1 | MISSION-INFRA-002.2 | [State Management](../architecture/08-cross-cutting-concepts.md#state-management), [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state), [TC-3](../architecture/02-constraints.md#technical-constraints); Docker execution shared via `MISSION-INFRA-004.1-S1` |
| MISSION-INFRA-002.4-S1 | MISSION-INFRA-002.4 | [QS-U1](../architecture/10-quality-requirements.md#usability), [Business Context](../architecture/03-context-and-scope.md#business-context), [Deployment View — Overview](../architecture/07-deployment-view.md#overview); container stdout via `MISSION-INFRA-004.1-S1` |

---

## Decisions and Assumptions

The following decisions from
[`../architecture/11-risks-and-technical-debts.md`](../architecture/11-risks-and-technical-debts.md)
affect this story. Open decisions must not be resolved implicitly through its scenarios.

| OD | Affects this story | Treatment |
|----|-------------------|-----------|
| OD-001 | MISSION-BE-002.2: grid extent for forward movement | [Resolved as an approved project assumption](../architecture/11-risks-and-technical-debts.md#od-001-resolution): the integer grid is unbounded, negative coordinates are valid, and moving across zero into a clear cell is ordinary movement. There is no grid edge to check. |
| OD-002 | MISSION-FE-002.1: exact CLI output format for final state | Resolved in the [architecture](../architecture/11-risks-and-technical-debts.md#od-002-resolution): `Final position: (X, Y); orientation: D` |
| OD-004 | Blocked-movement feedback during sequence execution | [Resolved](../architecture/11-risks-and-technical-debts.md#od-004-resolution); covered by `MISSION-FE-004.1` and `MISSION-INFRA-004.3-S1`, not re-specified here |
| OD-005 | Error handling for invalid commands in the sequence | Resolved; outside this bundle. See [`MISSION-STORY-005`](#mission-story-005-receive-feedback-for-invalid-input) |

**Assumptions:**
- The command sequence is non-empty and all commands are valid. Invalid-command handling is
  out of scope here (OD-005, MISSION-STORY-005).
- The rover's initial position and obstacle map have been provided and accepted before
  execution begins. Input acceptance is out of scope here (MISSION-STORY-001, MISSION-STORY-006).
- Obstacle-avoidance mechanics (Map query, blocked-move skip, continued processing) are
  defined in MISSION-STORY-004 and referenced but not re-specified in this bundle.

---

## Implementation Status

**Module 3 status — requirements documented, not implemented at that stage.**

**Module 5 status — `MISSION-STORY-002` implemented and tested end-to-end.**

The [documented local CLI](../../README.md#run-the-mars-rover-locally) runs the
mission and prints the final rover position and orientation. All three original
acceptance scenarios are tested against the real CLI in separate subprocesses.

| Scenario ID | Status | Verification evidence |
|---|---|---|
| `MISSION-STORY-002-S1` | Implemented and tested | [Original acceptance tests](../../tests/test_mission_story_002.py): clear `FRF` route reports `(1, 1), E`. |
| `MISSION-STORY-002-S2` | Implemented and tested | [Original acceptance tests](../../tests/test_mission_story_002.py): blocked `FRF` mission continues and reports `(1, 0), E`. |
| `MISSION-STORY-002-S3` | Implemented and tested | [Original acceptance tests](../../tests/test_mission_story_002.py): blocked `FRFLF` mission reports `(1, 1), N`. |
| `MISSION-BE-002.1-S1` | Implemented and tested | [Dispatch test](../../tests/test_mission_be_002_1.py) verifies that commands are dispatched exactly once and in submission order. |
| `MISSION-BE-002.2-S1` | Implemented and tested | [Forward tests](../../tests/test_mission_be_002_2.py) verify an unblocked move and continuation to the next command. |
| `MISSION-BE-002.3-S1`, `MISSION-BE-002.3-S2` | Implemented and tested | [Rotation tests](../../tests/test_mission_be_002_3.py) verify relative left and right turns without changing position. |
| `MISSION-BE-002.4-S1` | Implemented and tested | [Final-state test](../../tests/test_mission_be_002_4.py) verifies the position and orientation returned after the full sequence. |
| `MISSION-FE-002.1-S1` | Implemented and tested | [CLI output test](../../tests/test_mission_fe_002_1.py) verifies the exact OD-002 stdout format and actual final state. |
| `MISSION-INFRA-004.1-S1` (shared via `MISSION-INFRA-002.1`) | Module 6 local Docker pass (reported) | The CLI ran with `--network none` and printed `Final position: (1, 0); orientation: E`. |
| `MISSION-INFRA-004.1-S2` (shared via `MISSION-INFRA-002.1`) | Module 6 local Docker pass (reported) | `sudo docker build -t kata-tests .` built the image successfully on Ubuntu. |
| `MISSION-INFRA-004.1-S3` (shared via `MISSION-INFRA-002.1`) | Module 6 local Docker pass (reported) | All 13 pytest tests passed inside Docker. |
| `MISSION-INFRA-002.2-S1` | Module 5 behavior verified | The [original acceptance tests](../../tests/test_mission_story_002.py) verify accumulated state within each process; inspection confirms that state is process-local with no application persistence or network calls. |
| `MISSION-INFRA-002.4-S1` | Module 5 behavior verified; Module 6 Docker stdout observed (reported) | The Module 6 direct CLI run printed the final state without container networking. The [CLI output test](../../tests/test_mission_fe_002_1.py) and [subprocess acceptance tests](../../tests/test_mission_story_002.py) also cover stdout behavior. |

`MISSION-INFRA-002.3` remains not applicable. At implementation revision
`a5bfa6e`, all 13 pytest tests passed locally and were reported passing in
Docker. The Module 6 results above were reported from a local Ubuntu terminal,
not from GitHub Actions. The earlier Module 5 CI run remains historical evidence.

This is the second of two Core story bundles for Module 3. With this bundle, the Module 3
Core documentation is complete.

---

## MISSION-STORY-003: Define Obstacle Positions

**Domain:** MISSION — logical domain within the local CLI\
**Priority:** Supporting — rank 5\
**Documentation status:** Approved\
**Implementation status:** The CLI parses optional, repeatable obstacle coordinates and
initializes the Map. Existing tests cover empty, single, and multiple-obstacle inputs.
The negative-coordinate E2E scenario is verified; no production change was needed.

**AS A** rover operator\
**I WANT** to supply obstacle coordinates when starting a mission\
**SO THAT** the rover avoids the cells I marked as occupied.

**Dependencies:** The CLI accepts optional, repeatable `--obstacle X Y` arguments under
[OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution). The Map stores
those positions in memory for the run, and the Mission Controller queries it before a
forward move. See [FR-2](../architecture/01-introduction-and-goals.md#functional-requirements)
and the [Map component](../architecture/05-building-block-view.md#map).

### Acceptance Criteria — E2E

### SCENARIO 1: Use obstacle positions on the negative axes
**Scenario ID:** `MISSION-STORY-003-S1`

**GIVEN**
- The rover starts at `(-2, 0)` facing South.
- The operator supplies `--obstacle -2 -1` and `--obstacle -3 0`. Neither obstacle is at the
  starting position.

**WHEN**
- The operator runs `FRF` through the CLI.

**THEN**
- The first forward attempt is blocked at `(-2, -1)`. The rover turns West, and the second
  forward attempt is blocked at `(-3, 0)`.
- The CLI exits with code `0`. `stdout` is exactly `Final position: (-2, 0); orientation: W`
  followed by a newline.
- Under [OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution), `stderr`
  contains exactly the following two lines in this order, each followed by a newline:

  ```text
  Blocked movement: obstacle at (-2, -1)
  Blocked movement: obstacle at (-3, 0)
  ```

### FE and BE Coverage

**FE:** No new sub-story. The [clear-route and blocked-route subprocess tests](../../tests/test_mission_story_002.py)
cover omitted and single `--obstacle` inputs. The [existing multi-obstacle test](../../tests/test_mission_fe_004_1.py)
for `MISSION-FE-004.1-S2` verifies that two supplied obstacles block their respective moves
and that the clear cell remains traversable. Reuse that scenario for feedback order and
flush timing.

**BE:** No new sub-story. Reuse [`MISSION-BE-004.1-S1`](#mission-be-0041-check-obstacle-occupancy-before-movement)
for the exact occupied-cell lookup, no movement call, and unchanged rover state.

### INFRA Coverage

| Concern | Shared evidence or applicability |
|---|---|
| Deployment / execution | Reuse `MISSION-INFRA-004.1-S2` (local Docker image build), `MISSION-INFRA-004.1-S1` (direct CLI with `--network none`), and `MISSION-INFRA-004.1-S3` (containerized pytest). Verify them separately for the delivery revision using the [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps). A containerized pytest run does not replace the direct CLI check. |
| Data store / state | Reuse [`MISSION-INFRA-004.2-S1`](#mission-infra-0042-store-obstacle-data-in-memory) and its [storage test](../../tests/test_mission_infra_004_2.py) for occupied and clear queries against the unchanged in-memory obstacle set. |
| Event handling | Not applicable. [Command Processing](../architecture/08-cross-cutting-concepts.md#command-processing) is synchronous within one process. |
| Monitoring / observability | Reuse [`MISSION-INFRA-002.4-S1`](#mission-infra-0024-local-observability-of-command-sequence-execution) for final-state output and [`MISSION-INFRA-004.3-S1`](#mission-infra-0043-provide-local-observability) for blocked-move feedback in local Docker. |

### Traceability

| Scenario or reference | Parent story | Architecture evidence |
|---|---|---|
| `MISSION-STORY-003-S1` | `MISSION-STORY-003` | [FR-2 and FR-5](../architecture/01-introduction-and-goals.md#functional-requirements), [OD-001](../architecture/11-risks-and-technical-debts.md#od-001-resolution), [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution), [OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution) |
| `MISSION-FE-004.1-S2`, `MISSION-BE-004.1-S1` | `MISSION-STORY-004` | OD-002, OD-004, [Runtime Scenario 2](../architecture/06-runtime-view.md#scenario-2--blocked-forward-movement) |
| `MISSION-INFRA-004.2-S1` | `MISSION-STORY-004` | [Map](../architecture/05-building-block-view.md#map), [Obstacle Immutability](../architecture/06-runtime-view.md#runtime-invariants) |
| `MISSION-INFRA-004.1-S2`, `MISSION-INFRA-004.1-S1`, `MISSION-INFRA-004.1-S3` | `MISSION-STORY-004` | [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps), [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state) |
| `MISSION-INFRA-004.3-S1` | `MISSION-STORY-004` | OD-004, [QS-U2](../architecture/10-quality-requirements.md#usability) |
| `MISSION-INFRA-002.4-S1` | `MISSION-STORY-002` | [QS-U1](../architecture/10-quality-requirements.md#usability), OD-002 |

### Decisions and Verification Status

[OD-003 and OD-005](../architecture/11-risks-and-technical-debts.md#architectural-decisions-and-open-questions)
are resolved. OD-003 applies when the initial rover position coincides with an
obstacle; the scenario explicitly excludes that overlap. Malformed input remains outside
this valid-input scenario under OD-005. Neither decision blocks this bundle.

**Coverage-only GREEN:** The [E2E test](../../tests/test_mission_story_003.py) for
`MISSION-STORY-003-S1` passed on its first run against unchanged production code
(`6e2836a`). It checks exit code `0` and exact `stdout` and ordered `stderr`, including
trailing newlines. No RED phase, production change, or refactoring occurred. All 26
local regression tests and applicable Git hooks passed.

**GitHub Actions:** [Run #46966666705](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46966666705)
built the Docker image and passed all 26 containerized tests for `6e2836a`.

**User-provided local Docker evidence:** The user built image `6f733376f1f8` in
Ubuntu and ran containerized pytest: 26 passed in 0.31s. The separate direct
`--network none` run of `MISSION-STORY-003-S1` reported the two blocks at
`(-2, -1)` and `(-3, 0)` in order, finished at `(-2, 0)` facing West, and
exited `0`. The shared `MISSION-INFRA-004.1-S1` direct network-disabled `FRF`
run reported the block at `(0, 1)`, finished at `(1, 0)` facing East, and
exited `0`. The direct CLI runs are separate evidence from CI's build and pytest.

---

## MISSION-STORY-001: Set Initial Rover Position and Orientation

**Domain:** MISSION — logical domain within the local CLI\
**Priority:** Supporting — rank 6\
**Documentation status:** Approved\
**Implementation status:** Valid initial positions and headings are accepted and covered by
existing tests. The OD-003 startup guard is implemented and verified locally and in Docker.

**AS A** rover operator\
**I WANT** to set the rover's initial position and heading before a mission\
**SO THAT** its commands start from the cell and direction I intended.

**Dependencies:** A position and cardinal heading supplied under
[OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution), the obstacle
map from [`MISSION-STORY-003`](#mission-story-003-define-obstacle-positions), and the
existing final-state reporting contract. See
[FR-1](../architecture/01-introduction-and-goals.md#functional-requirements) and
[Business Context](../architecture/03-context-and-scope.md#business-context).

### Acceptance Criteria — E2E

### SCENARIO 1: Reject a mission that starts on an obstacle
**Scenario ID:** `MISSION-STORY-001-S1`

**GIVEN**
- The operator supplies initial position `(2, 3)`, heading `N`, obstacle `(2, 3)`,
  and command `F`. All input is otherwise valid.

**WHEN**
- The operator starts the mission through the CLI.

**THEN**
- The mission is rejected before any command is dispatched.
- The CLI exits with code `1` and `stdout` is empty.
- `stderr` is exactly `Invalid initial position: obstacle at (2, 3)` followed by a
  newline.

### FE and BE Coverage

**FE:** Reuse [`MISSION-FE-002.1-S1`](#mission-fe-0021-receive-the-rovers-final-position-and-orientation)
for successful final-state reporting. The startup diagnostic is covered by
`MISSION-STORY-001-S1`; no separate FE sub-story applies.

**BE:** Reuse [`MISSION-INFRA-004.2-S1`](#mission-infra-0042-store-obstacle-data-in-memory)
and the [Map occupancy test evidence](../../tests/test_mission_infra_004_2.py). The
distinct requirement is the timing of the lookup and rejection: mission startup uses
the existing Map occupancy query before dispatch. The Rover does not query the Map.
This is verified under `MISSION-STORY-001-S1`; no separate BE scenario is needed.

**Valid-start evidence:** The [rotation CLI tests](../../tests/test_rover_story_002.py)
assert successful turns from the supplied position `(2, 3)` and different headings.
The [negative-obstacle CLI test](../../tests/test_mission_story_003.py) verifies that
the supplied start at `(-2, 0)` facing South determines both blocked target cells
and the resulting heading. No new valid-start scenario is needed.

### INFRA Coverage

| Concern | Shared evidence or applicability |
|---|---|
| Deployment / execution | Verify the delivery revision using `MISSION-INFRA-004.1-S2` (local Docker image build), `MISSION-INFRA-004.1-S1` (direct CLI with `--network none`), and `MISSION-INFRA-004.1-S3` (containerized pytest). Run the three checks separately per [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps); pytest does not replace the direct CLI check. |
| Data store / state | Reuse [`MISSION-INFRA-002.2-S1`](#mission-infra-0022-maintain-rover-state-in-memory-during-command-processing) for in-memory rover state and `MISSION-INFRA-004.2-S1` for in-memory obstacle state. |
| Event handling | Not applicable. [Command Processing](../architecture/08-cross-cutting-concepts.md#command-processing) is synchronous within one process. |
| Monitoring / observability | Reuse [`MISSION-INFRA-002.4-S1`](#mission-infra-0024-local-observability-of-command-sequence-execution) for successful final-state output. The new startup diagnostic is verified by `MISSION-STORY-001-S1`. |

### Traceability and Verification

| Scenario or reference | Parent story | Verification and architecture evidence |
|---|---|---|
| `MISSION-STORY-001-S1` — CLI contract | `MISSION-STORY-001` | Run the approved fixture through a CLI subprocess and assert exit code `1`, empty `stdout`, and exact newline-terminated `stderr`. [FR-1](../architecture/01-introduction-and-goals.md#functional-requirements), [DC-3](../architecture/02-constraints.md#domain-constraints), [OD-003](../architecture/11-risks-and-technical-debts.md#od-003-resolution). |
| `MISSION-STORY-001-S1` — no dispatch | `MISSION-STORY-001` | Use the same fixture in a focused startup-path check. Observe the mission dispatch entry point and assert zero calls. Do not infer no dispatch from subprocess output alone. [Mission Controller](../architecture/05-building-block-view.md#mission-controller), [Input Validation and Error Handling](../architecture/08-cross-cutting-concepts.md#input-validation-and-error-handling), OD-003. |
| `ROVER-STORY-002-S1`, `MISSION-STORY-003-S1` | `ROVER-STORY-002`, `MISSION-STORY-003`, respectively | Reused valid-start evidence. FR-1, [Business Context](../architecture/03-context-and-scope.md#business-context), [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution). |
| `MISSION-FE-002.1-S1`, `MISSION-INFRA-002.4-S1` | `MISSION-STORY-002` | OD-002 and [QS-U1](../architecture/10-quality-requirements.md#usability). |
| `MISSION-INFRA-002.2-S1` | `MISSION-STORY-002` | [State Management](../architecture/08-cross-cutting-concepts.md#state-management), [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state). |
| `MISSION-INFRA-004.2-S1` | `MISSION-STORY-004` | [Map](../architecture/05-building-block-view.md#map), [Runtime Invariants](../architecture/06-runtime-view.md#runtime-invariants), ADR-001. |
| `MISSION-INFRA-004.1-S2`, `MISSION-INFRA-004.1-S1`, `MISSION-INFRA-004.1-S3` | `MISSION-STORY-004` | [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps), ADR-001. |

### Decisions and Verification Status

[OD-003](../architecture/11-risks-and-technical-debts.md#od-003-resolution) is an approved
project decision for occupied starts with otherwise valid input. It does not change
OD-002 successful output or OD-004 in-mission feedback.
[OD-005](../architecture/11-risks-and-technical-debts.md#od-005-resolution) is resolved
and applies before the OD-003 startup check. Its implementation and verification are
tracked separately under [`MISSION-STORY-005`](#mission-story-005-receive-feedback-for-invalid-input).

The [scenario test](../../tests/test_mission_story_001.py) verifies the exact CLI contract
in a subprocess and observes the dispatch entry point separately in-process.

- **RED (unchanged production code at `4e68f6a`):** The CLI exited `0`, printed
  `Final position: (2, 4); orientation: N` to `stdout`, and left `stderr` empty.
  The dispatch spy recorded one call to `MissionController.execute`.
- **GREEN (`19fbc4b`):** The CLI exited `1` with empty `stdout` and exactly
  `Invalid initial position: obstacle at (2, 3)` plus a newline on `stderr`.
  The dispatch spy recorded zero calls. All 27 local tests and applicable Git hooks
  passed. No production refactoring was needed.

**User-provided Ubuntu Docker verification for `19fbc4b`:** The agent could not access
`/var/run/docker.sock`; the user completed the following checks from their own terminal.

| Check | Result |
|---|---|
| Shared `MISSION-INFRA-004.1-S2` — image build | Built image `f2705da2b601`. |
| Shared `MISSION-INFRA-004.1-S3` — containerized pytest | 27 passed in 0.31s. |
| `MISSION-STORY-001-S1` — direct CLI with `--network none` | With start `(2, 3)`, heading `N`, command `F`, and obstacle `(2, 3)`, the terminal displayed `Invalid initial position: obstacle at (2, 3)`; exit `1`. |
| Shared `MISSION-INFRA-004.1-S1` — direct CLI with `--network none` | With start `(0, 0)`, heading `N`, commands `FRF`, and obstacle `(0, 1)`, the terminal displayed `Final position: (1, 0); orientation: E`, then `Blocked movement: obstacle at (0, 1)`; exit `0`. |

Terminal display order is not evidence of emission order across `stdout` and `stderr`.
The automated tests separately verify the rejection streams and the OD-004 diagnostic
stream, ordering, and flush timing.

---

## MISSION-STORY-006: Provide a Command Sequence

**Domain:** MISSION — logical domain within the local CLI\
**Priority:** Supporting — rank 7\
**Documentation status:** Approved\
**Implementation status:** Existing valid command-sequence input was verified without
production changes, new tests, or a new RED/GREEN cycle.

**AS A** rover operator\
**I WANT** to provide an ordered command sequence when starting a mission\
**SO THAT** the rover attempts my instructions in the order I intended.

**Dependencies:** An accepted initial position and orientation from
[`MISSION-STORY-001`](#mission-story-001-set-initial-rover-position-and-orientation)
and an obstacle map as defined by
[`MISSION-STORY-003`](#mission-story-003-define-obstacle-positions). This story supplies the
input that [`MISSION-STORY-002`](#mission-story-002-execute-command-sequence-and-receive-final-state)
executes.

### Acceptance Criteria — Existing Scenarios

- With otherwise valid mission inputs and a clear starting cell, the CLI accepts
  `--commands SEQUENCE` as one non-empty string of uppercase `F` (forward), `L` (left),
  and `R` (right) with no separators. Both single-command and mixed sequences are
  supported under [FR-3](../architecture/01-introduction-and-goals.md#functional-requirements)
  and [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution).
- The CLI passes the submitted sequence to the Mission Controller, which processes
  commands in submission order. An obstacle-blocked move is skipped without ending
  the sequence, and the completed mission reports the final state under the existing
  OD-002 output contract.

This bundle references approved GIVEN–WHEN–THEN scenarios below; it introduces none.

### FE and BE Coverage

- **FE:** No separate sub-story. The existing E2E scenarios exercise the actual
  `--commands` option. `MISSION-FE-002.1-S1` covers exact final-state stdout.
- **BE:** No separate sub-story. `MISSION-BE-002.1-S1` observes dispatch order and
  count directly. `MISSION-STORY-002-S2` covers continuation after a blocked move.

### INFRA Coverage

| Concern | Shared coverage or applicability |
|---|---|
| Deployment / execution | Reuse `MISSION-INFRA-004.1-S2` (local `docker build -t kata-tests .`), `MISSION-INFRA-004.1-S1` (direct CLI override with `--network none` and `--commands FRF`, expected final stdout and exit `0`), and `MISSION-INFRA-004.1-S3` (`docker run --rm kata-tests`, default pytest command and exit status). Record separate evidence for the delivery revision per the [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps). Neither CI nor a host run replaces the direct local Docker CLI check. If Docker is unavailable, report verification as blocked. |
| Data store / state | Reuse `MISSION-INFRA-002.2-S1` for in-memory state. There is no command history or persistence. |
| Event handling | Not applicable. [Command Processing](../architecture/08-cross-cutting-concepts.md#command-processing) is synchronous within one process. |
| Monitoring / observability | Reuse `MISSION-INFRA-002.4-S1` for final stdout and `MISSION-INFRA-004.3-S1` for local blocked-movement feedback. |

### Traceability and Verification

| Existing scenario | Parent story | Evidence and architecture reference |
|---|---|---|
| `MISSION-STORY-002-S1`, `MISSION-STORY-002-S3` | `MISSION-STORY-002` | [CLI subprocess tests](../../tests/test_mission_story_002.py) submit `FRF` and `FRFLF`, assert exit `0`, and check exact final stdout for `(1, 1), E` and `(1, 1), N` respectively. The mixed sequence exercises all three symbols and repeated `F`. [FR-3](../architecture/01-introduction-and-goals.md#functional-requirements), [Business Context](../architecture/03-context-and-scope.md#business-context), OD-002, [QS-C7](../architecture/10-quality-requirements.md#correctness). |
| `ROVER-STORY-001-S1`, `ROVER-STORY-002-S1` | `ROVER-STORY-001`, `ROVER-STORY-002`, respectively | [Forward](../../tests/test_rover_story_001.py) and [rotation](../../tests/test_rover_story_002.py) subprocess tests cover single-command `F`, `L`, and `R` inputs with exit `0` and exact final stdout. FR-3, OD-002. |
| `MISSION-FE-002.1-S1` | `MISSION-STORY-002` | [CLI output test](../../tests/test_mission_fe_002_1.py) asserts exact final-state stdout. OD-002, [QS-U1](../architecture/10-quality-requirements.md#usability). |
| `MISSION-BE-002.1-S1` | `MISSION-STORY-002` | [Dispatch test](../../tests/test_mission_be_002_1.py) observes `move_forward`, `rotate_right`, and `move_forward`, once per submitted command in order. This is controller evidence, not CLI parsing evidence. [Mission Controller](../architecture/05-building-block-view.md#mission-controller), [Runtime Scenario 4](../architecture/06-runtime-view.md#scenario-4--command-sequence-completion). |
| `MISSION-STORY-002-S2` | `MISSION-STORY-002` | The [blocked-route subprocess test](../../tests/test_mission_story_002.py) submits `FRF` and checks exit `0` and exact final stdout for `(1, 0), E`. [ADR-002](../architecture/09-architecture-decisions.md#adr-002-continue-command-processing-after-a-blocked-movement), [QS-C6](../architecture/10-quality-requirements.md#correctness). |
| `MISSION-INFRA-004.1-S2`, `MISSION-INFRA-004.1-S1`, `MISSION-INFRA-004.1-S3` | `MISSION-STORY-004` | Shared local Docker checks as above. [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps), [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state). |
| `MISSION-INFRA-002.2-S1`, `MISSION-INFRA-002.4-S1` | `MISSION-STORY-002` | Shared runtime state and final stdout. [State Management](../architecture/08-cross-cutting-concepts.md#state-management), ADR-001, [QS-U1](../architecture/10-quality-requirements.md#usability). |
| `MISSION-INFRA-004.3-S1` | `MISSION-STORY-004` | Shared local blocked-movement feedback. [OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution), [QS-U2](../architecture/10-quality-requirements.md#usability). |

### Verification Results

**Verification-only at `f4376ca`:** All 14 focused tests and all 27 regression tests
passed. The referenced assertions cover valid single and mixed CLI sequences, ordered
dispatch, continuation after a blocked move, and final output. [Push CI](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46978430802)
also built the Docker image and passed all 27 containerized tests.

**User-reported local Ubuntu Docker checks at clean revision `f4376ca`:**

| Shared scenario | Result |
|---|---|
| `MISSION-INFRA-004.1-S2` — image build | Built image `cd2af7945dab`. |
| `MISSION-INFRA-004.1-S1` — direct CLI with `--network none` | With start `(0, 0)`, heading `N`, commands `FRF`, and obstacle `(0, 1)`, the terminal displayed `Blocked movement: obstacle at (0, 1)` and `Final position: (1, 0); orientation: E`; exit `0`. |
| `MISSION-INFRA-004.1-S3` — containerized pytest | All 27 tests passed in 0.33s. |

The Docker terminal output confirms the displayed lines and exit status. The existing
automated OD-004 tests separately verify diagnostic output, order, and flush timing.
The verification follow-up changes only the story and inventory Markdown; runtime code,
tests, dependencies, and Docker configuration are unchanged from `f4376ca`, so the
reported local Docker evidence applies without a repeat run.

### Decision Scope

OD-002 defines valid command-sequence input. The resolved
[OD-005](../architecture/11-risks-and-technical-debts.md#od-005-resolution) defines
rejection of malformed input, including omitted or invalid command sequences. That
behavior is outside this valid-input bundle; see
[`MISSION-STORY-005`](#mission-story-005-receive-feedback-for-invalid-input).

---

## MISSION-STORY-005: Receive Feedback for Invalid Input

**Domain:** MISSION — logical domain within the local CLI\
**Priority:** Supporting — rank 8\
**Documentation status:** Approved — Module 6\
**Implementation status:** OD-005 implemented in two separate scenario commits for
[Issue #30](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/30)
and merged into `main` via [PR #31](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/31)
at `fa38780b490aca1de83988e0e129e4eb7d43c0dd`.\
**Verification status:** Both scenarios passed local tests and push CI. The user
completed the shared local Docker checks on the implementation revision; see
[Verification Results](#verification-results-1).

**AS A** rover operator\
**I WANT** the CLI to tell me why my input is invalid before the mission starts\
**SO THAT** I can correct it and retry without any part of the rejected mission running.

**Dependencies:** The valid input contracts in
[`MISSION-STORY-001`](#mission-story-001-set-initial-rover-position-and-orientation),
[`MISSION-STORY-003`](#mission-story-003-define-obstacle-positions), and
[`MISSION-STORY-006`](#mission-story-006-provide-a-command-sequence) define what the CLI
validates. The OD-003 occupied-start check runs only after validation succeeds.

**Architecture:** [OD-005 Resolution](../architecture/11-risks-and-technical-debts.md#od-005-resolution),
[FR-1–FR-3](../architecture/01-introduction-and-goals.md#functional-requirements),
[Input Validation and Error Handling](../architecture/08-cross-cutting-concepts.md#input-validation-and-error-handling),
and [RISK-002](../architecture/11-risks-and-technical-debts.md#risk-002-malformed-cli-input-reaching-mission-execution).

### Acceptance Criteria — E2E

### SCENARIO 1: Reject malformed CLI arguments before mission startup
**Scenario ID:** `MISSION-STORY-005-S1`

**GIVEN**
- The operator prepares a CLI invocation with one of the malformed argument forms below;
  other arguments are valid.

| Input | Malformed argument forms |
|---|---|
| `--position X Y` | Required option missing, wrong number of values, or a non-integer coordinate. Exactly two integers are required; negative coordinates remain valid. |
| `--orientation D` | Required option missing, missing or extra value, or a value other than `N`, `E`, `S`, or `W`. |
| `--obstacle X Y` | A supplied occurrence has the wrong number of values or a non-integer coordinate. Omission is valid, and the option is repeatable with exactly two integers per occurrence. |
| `--commands SEQUENCE` | Required option missing or supplied without a value. Invalid sequence values are covered by S2. |
| Unsupported arguments | An unknown option, an abbreviated long option (e.g. `--comm` in place of `--commands`), or a stray positional argument. |

**WHEN**
- The operator invokes the CLI.

**THEN**
- The CLI rejects the input before mission startup: no OD-003 occupancy check runs and
  zero commands are dispatched.
- The process exits with code `2`, leaves `stdout` empty, and writes a human-readable
  diagnostic identifying the input error to `stderr`, without a traceback.
- If the requested start would also be occupied, the CLI reports the input error,
  not the OD-003 startup diagnostic.

### SCENARIO 2: Reject the entire invalid command sequence before dispatch
**Scenario ID:** `MISSION-STORY-005-S2`

**GIVEN**
- Position, orientation, and any obstacle arguments are syntactically valid.
- The `--commands` value is empty or contains something other than uppercase `F`, `L`,
  or `R`: for example, `f`, `F,R`, `F R`, or `FXR`.
- In the overlap example, the operator starts at `(2, 3)` facing `N`, supplies an
  obstacle at `(2, 3)`, and passes `FXR`.

**WHEN**
- The operator invokes the CLI.

**THEN**
- The CLI validates the entire command value before startup, rejects the mission
  without an OD-003 occupancy check, and dispatches zero commands. It neither skips
  the invalid character to continue nor executes a valid prefix.
- The process exits with code `2`, leaves `stdout` empty, and writes a human-readable
  diagnostic to `stderr` without a traceback. The diagnostic contains exactly this
  stable reason as part of its text:

  ```text
  --commands must be a non-empty string containing only F, L, and R
  ```

- In the overlap example, the CLI reports the invalid command sequence, not the
  OD-003 startup diagnostic.

### Decision Scope and Layer Coverage

- **OD-005** is an approved project decision, not an original kata requirement. Reuse
  the existing CLI parser and its error path, disable long-option abbreviations, and
  preserve existing help and repeated-option behavior. The usage banner and
  implementation-specific wording other than the stable reason are not fixed.
- **FE (CLI):** Both original scenarios cover validation and the observable exit code
  and output streams. The CLI owns parsing, validation, and diagnostic formatting;
  no separate FE sub-story is needed.
- **BE:** No new component rule or API. The original scenarios require zero startup
  occupancy checks and zero dispatch for malformed input. The Mission Controller,
  Rover, and Map retain their existing responsibilities.
- **Unchanged behavior:** With otherwise valid input and an occupied start,
  `MISSION-STORY-001-S1` still requires exit `1`, empty `stdout`, and exactly
  `Invalid initial position: obstacle at (X, Y)` followed by a newline on `stderr`,
  with zero dispatch. Valid missions still exit `0` with
  `Final position: (X, Y); orientation: D` followed by a newline on `stdout`.
  OD-004 feedback remains non-fatal and unchanged: one immediate, flushed `stderr`
  line per obstacle-blocked forward attempt. No tracked architectural decision remains open.

### INFRA Coverage

| Concern | Shared coverage or applicability |
|---|---|
| Deployment / execution | Use the shared [`MISSION-INFRA-004.1` scenarios](#mission-infra-0041-build-the-image-and-run-the-cli-and-pytest-in-local-docker) for the delivery revision. The [Dockerfile](../../Dockerfile), [requirements.txt](../../requirements.txt), and [.dockerignore](../../.dockerignore) match the shared scenarios and the [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps). |
| Data store / state | No new storage requirement. Reuse `MISSION-INFRA-002.2-S1` and `MISSION-INFRA-004.2-S1` for accepted missions. Rejection occurs before mission startup; [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state) still requires a single local Python CLI with in-memory state and no external runtime services or third-party runtime dependencies. |
| Event handling | Not applicable. [Command Processing](../architecture/08-cross-cutting-concepts.md#command-processing) is synchronous within one process. |
| Monitoring / observability | The two original scenarios cover local rejection diagnostics. Reuse `MISSION-INFRA-002.4-S1` and `MISSION-INFRA-004.3-S1` for existing local observability of valid missions. No new monitoring service or standalone INFRA scenario applies. |

Record separate results for the mandatory Module 6 local Docker checks (Issue #13):

| Shared scenario | Delivery verification | Current evidence |
|---|---|---|
| `MISSION-INFRA-004.1-S2` | Run `docker build -t kata-tests .` from the repository root; confirm exit `0`, installation of the declared test dependencies, and the local `kata-tests` image. pytest is a test dependency only. | User reported a successful build of image `b0d05282d2d6`, tagged `kata-tests:latest`. |
| `MISSION-INFRA-004.1-S1` | Run `docker run --rm --network none kata-tests python mars_rover.py --position 0 0 --orientation N --commands FRF --obstacle 0 1`; confirm exit `0` and `stdout` includes `Final position: (1, 0); orientation: E`. This is the valid-mission baseline, not a malformed-input check. | User reported the expected final state, blocked-movement diagnostic, and exit `0`. |
| `MISSION-INFRA-004.1-S3` | Run `docker run --rm kata-tests` with no override; confirm the default `python -m pytest tests/ -v --tb=short` collects at least one test, runs the suite, reports results, and returns pytest's exit code. | User reported all 52 tests passed in 0.83 s. |

Host runs, CI, and prior delivery results do not replace these local checks. Containerized
pytest does not replace the separate network-disabled direct CLI run.

### Traceability

| Scenario or reference | Parent story | Architecture evidence |
|---|---|---|
| `MISSION-STORY-005-S1` | `MISSION-STORY-005` | [OD-005](../architecture/11-risks-and-technical-debts.md#od-005-resolution), [FR-1–FR-3](../architecture/01-introduction-and-goals.md#functional-requirements), [Input Validation and Error Handling](../architecture/08-cross-cutting-concepts.md#input-validation-and-error-handling), [RISK-002](../architecture/11-risks-and-technical-debts.md#risk-002-malformed-cli-input-reaching-mission-execution) |
| `MISSION-STORY-005-S2` | `MISSION-STORY-005` | [OD-005](../architecture/11-risks-and-technical-debts.md#od-005-resolution), [OD-003](../architecture/11-risks-and-technical-debts.md#od-003-resolution), [Input Validation and Error Handling](../architecture/08-cross-cutting-concepts.md#input-validation-and-error-handling), [Mission Controller](../architecture/05-building-block-view.md#mission-controller) |
| `MISSION-STORY-001-S1` | `MISSION-STORY-001` | [OD-003](../architecture/11-risks-and-technical-debts.md#od-003-resolution) — occupied-start rejection for otherwise valid input |
| `MISSION-STORY-002-S1`, `MISSION-STORY-002-S2`, `MISSION-INFRA-002.2-S1`, `MISSION-INFRA-002.4-S1` | `MISSION-STORY-002` | [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution), [State Management](../architecture/08-cross-cutting-concepts.md#state-management), [QS-U1](../architecture/10-quality-requirements.md#usability) — existing valid-mission behavior, state, and output |
| `MISSION-STORY-003-S1` | `MISSION-STORY-003` | [OD-001](../architecture/11-risks-and-technical-debts.md#od-001-resolution), [OD-002](../architecture/11-risks-and-technical-debts.md#od-002-resolution) — valid negative coordinates and repeatable obstacle input |
| `MISSION-FE-004.1-S1` through `MISSION-FE-004.1-S3`, `MISSION-INFRA-004.3-S1` | `MISSION-STORY-004` | [OD-004](../architecture/11-risks-and-technical-debts.md#od-004-resolution), [QS-U2](../architecture/10-quality-requirements.md#usability) — unchanged blocked-movement feedback |
| `MISSION-INFRA-004.1-S2`, `MISSION-INFRA-004.1-S1`, `MISSION-INFRA-004.1-S3`, `MISSION-INFRA-004.2-S1` | `MISSION-STORY-004` | [Deployment Steps](../architecture/07-deployment-view.md#deployment-steps), [Map](../architecture/05-building-block-view.md#map), [ADR-001](../architecture/09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state) — shared Docker checks and in-memory obstacle state |

### Verification Results

| Scenario | RED before implementation | GREEN and refactoring | Commit and push CI |
|---|---|---|---|
| `MISSION-STORY-005-S1` | At `4e52f57`, 4 cases failed and 15 already passed. `NE` and an empty heading reached dispatch and raised `KeyError`. `--comm` on a clear start reached occupancy checking and dispatch and exited `0`; on an occupied start it reached the occupancy check and returned the OD-003 diagnostic with exit `1`. | Disabled abbreviation and made heading choices exact. All 19 focused tests and 46 total tests passed. No refactoring needed. | `cc61aad6b199cc4d627a0d9a52690af5b8a99247` / [CI #47162384423](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47162384423) |
| `MISSION-STORY-005-S2` | At `cc61aad`, all 6 cases failed. The 5 clear-start inputs reached dispatch and exited `0`; occupied-start `FXR` reached the occupancy check and exited `1` with the OD-003 diagnostic. | Validated the entire command value through the parser error path before startup. All 6 S2 tests and 52 total tests passed; formatting-only cleanup was retested. | `ffd7f2f4b300804327515c01324e6e10ef678b19` / [CI #47162579774](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47162579774) |

Applicable hooks passed for both commits. Each commit was pushed separately and its
exact push CI run passed the Docker build and containerized pytest. The
[scenario tests](../../tests/test_mission_story_005.py) assert exit `2`, empty `stdout`,
the relevant diagnostic on `stderr` without a traceback, and directly observe zero
occupancy-check and dispatch calls, including with occupied starts. The full suite
retains the [OD-003 rejection](../../tests/test_mission_story_001.py) and valid-mission
regressions. Host CLI comparisons also confirmed unchanged help and repeated-option
behavior for the inputs exercised.

**User-reported local Docker evidence at clean revision `ffd7f2f`:** The image build,
default containerized pytest, and separate direct network-disabled `FRF` run passed as
recorded above. The user also reported these network-disabled direct CLI results:

| Input | Result |
|---|---|
| Abbreviated `--comm` | Argparse diagnostic, exit `2`. |
| `--commands FXR` | Required OD-005 diagnostic, exit `2`. |
| `--commands FXR`, occupied start `(2, 3)` | Required OD-005 diagnostic instead of OD-003, exit `2`. |

The agent's Docker socket access was denied; the user completed the local checks.
Direct CLI observations supplement but do not replace the automated stream and
no-call assertions.

**Post-merge CI:** [Run #47165907643](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47165907643)
built the Docker image and passed all 52 containerized pytest cases at `fa38780`.
The changes between `ffd7f2f` and that merge revision were Markdown-only; the
runtime, tests, and Docker configuration were unchanged. The direct CLI
observations above are user-reported evidence from `ffd7f2f`, not from this CI run.
