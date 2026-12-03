# Mars Rover — User Story Inventory

## Project Overview

The Mars Rover System simulates the movement of a single rover on a grid containing obstacles.
The user provides an initial position, orientation, obstacle map, and command sequence.
The system executes the commands, enforces obstacle avoidance, and reports the rover's final state.

The system is a single local Python CLI application with no external dependencies, no persistent
storage, and no network communication. All state is held in memory for the duration of one run.

**Architecture documentation:** `docs/architecture/` (arc42 template, C4 model)
**Primary ADRs:** ADR-001 (Python CLI, in-memory state), ADR-002 (continue after blocked movement)

---

## Domains

The architecture defines three logical components (TC-5, ADR-001). These are not formal DDD bounded
contexts, but each has a distinct responsibility and forms a natural story domain.

| Domain | Architectural component | Responsibility |
|--------|------------------------|----------------|
| **ROVER** | Rover | Position, orientation, forward movement, rotation |
| **MAP** | Map | Obstacle storage and occupancy queries |
| **MISSION** | Mission Controller | Input acceptance, command coordination, obstacle avoidance, result reporting |

The CLI is the cross-cutting user interface of the application, not a separate architectural
component or deployable service. CLI interactions surface as FE sub-stories within the MISSION
domain bundles.

Stories in the ROVER and MAP domains cover component-level capabilities.
Stories in the MISSION domain cover end-to-end user interactions through the CLI.

*Reference: `../architecture/05-building-block-view.md` — Level 2: Component View*

---

## Story Inventory

### Summary

| Metric | Count | Percentage |
|--------|-------|------------|
| Total original stories | 8 | 100% |
| Core (Module 3) | 2 | 25% |
| Supporting (Final Project) | 6 | 75% |
| Core bundles documented | 2 | 100% of Core |
| Core bundles remaining | 0 | — |
| Supporting bundles documented | 6 | 100% of Supporting |
| Supporting bundles remaining | 0 | — |

The 25% Core figure is the closest sensible approximation of the 20% Pareto heuristic for an
8-story inventory (20% of 8 = 1.6). Selecting 2 Core stories satisfies the Module 3 goal of
documenting two Core bundles, both now complete.

### Documented Acceptance Scenarios

| Bundle | Original (E2E) | FE (CLI) | BE | INFRA | Total |
|--------|---------------:|---------:|---:|------:|------:|
| MISSION-STORY-002 | 3 | 1 | 5 | 2 | 11 |
| MISSION-STORY-004 | 2 | 3 | 2 | 5 | 12 |
| ROVER-STORY-001 | 1 | 0 | 0 | 0 | 1 |
| ROVER-STORY-002 | 1 | 0 | 0 | 0 | 1 |
| MISSION-STORY-003 | 1 | 0 | 0 | 0 | 1 |
| MISSION-STORY-001 | 1 | 0 | 0 | 0 | 1 |
| MISSION-STORY-005 | 2 | 0 | 0 | 0 | 2 |
| MISSION-STORY-006 (reference-only) | 0 | 0 | 0 | 0 | 0 |
| **Total** | **11** | **4** | **7** | **7** | **29** |

Shared scenarios are counted only in their defining bundles. The two examples in
each Rover E2E scenario count as one scenario. Reused BE examples do not add to the count.
Counts track documentation, not test results.

---

### All 8 Original Stories

#### ROVER Domain

| ID | Title | Architecture source | Priority | Class |
|----|-------|---------------------|----------|-------|
| ROVER-STORY-001 | [Move Rover Forward](rover.md#rover-story-001-move-rover-forward) | FR-3, FR-4; Ch. 6 Scenario 1; QS-C1; OD-001 | 3 | Supporting — Approved |
| ROVER-STORY-002 | [Rotate Rover 90 Degrees](rover.md#rover-story-002-rotate-rover-90-degrees) | FR-3, FR-4; Ch. 6 Scenario 3; QS-C2, QS-C3 | 4 | Supporting — Approved |

#### MISSION Domain

| ID | Title | Architecture source | Priority | Class |
|----|-------|---------------------|----------|-------|
| MISSION-STORY-001 | [Set Initial Rover Position and Orientation](mission-management.md#mission-story-001-set-initial-rover-position-and-orientation) | FR-1; Ch. 3; Ch. 5 Mission Controller; OD-002; OD-003 | 6 | Supporting — Approved |
| MISSION-STORY-002 | Execute Command Sequence and Receive Final State | FR-4, FR-6; Ch. 6 Scenario 4; QS-C6, QS-C7 | 1 | **Core** |
| MISSION-STORY-003 | [Define Obstacle Positions](mission-management.md#mission-story-003-define-obstacle-positions) | FR-2; Ch. 3; Ch. 5 Map and Mission Controller; OD-001; OD-002 | 5 | Supporting — Approved |
| MISSION-STORY-004 | Avoid Obstacles and Continue Processing | FR-4, FR-5; ADR-002; Ch. 6 Scenario 2 | 2 | **Core** *(authored)* |
| MISSION-STORY-005 | [Receive Feedback for Invalid Input](mission-management.md#mission-story-005-receive-feedback-for-invalid-input) | OD-005; FR-1–FR-3; RISK-002; Ch. 8 Input Validation and Error Handling | 8 | Supporting — Approved |
| MISSION-STORY-006 | [Provide a Command Sequence](mission-management.md#mission-story-006-provide-a-command-sequence) | FR-3; Ch. 3; Ch. 5 Mission Controller; OD-002 | 7 | Supporting — Approved |

---

### Priority Ranking and Rationale

| Rank | Story ID | Rationale |
|------|----------|-----------|
| 1 | MISSION-STORY-002 | Delivers the system's end-to-end user value. Only story covering FR-4 and FR-6 together. Exercises the full component chain (Mission Controller → Rover → Map). Quality scenarios QS-C6 and QS-C7 are both integration-level and require this story. Highest MVP criticality. |
| 2 | MISSION-STORY-004 | The kata's defining constraint. ADR-002 makes obstacle avoidance and continued processing architecturally central. All three components interact. Already fully authored. |
| 3 | ROVER-STORY-001 | Foundational movement capability. Required by every integration scenario. Surfaces as BE sub-stories within MISSION-STORY-002. |
| 4 | ROVER-STORY-002 | Rotation is required for directional navigation and all multi-step scenarios. Surfaces as BE sub-stories within MISSION-STORY-002. |
| 5 | MISSION-STORY-003 | Supplies the obstacle map used by Core missions. The approved bundle reuses Core occupancy and storage coverage and specifies one E2E scenario for negative obstacle coordinates. |
| 6 | MISSION-STORY-001 | Initial rover state is the entry point for every run. Surfaces as a precondition in MISSION-STORY-002 scenarios. OD-002 affects input format. |
| 7 | MISSION-STORY-006 | Command sequence acceptance is a prerequisite for execution. The approved reference-only bundle covers valid sequences defined by OD-002 and reuses Core and Rover scenarios. |
| 8 | MISSION-STORY-005 | Protects mission startup from malformed input. Ranked after the core valid-mission path and its input prerequisites; still required for Module 6. OD-005 now defines the rejection policy. |

---

## Dependencies

```
MISSION-STORY-001  (initial rover state)
MISSION-STORY-003  (obstacle positions)
MISSION-STORY-006  (command sequence)
        │
        └──► MISSION-STORY-002  (execute sequence, receive final state)  ← Core
                    │
                    ├── ROVER-STORY-001  (forward movement)      → BE sub-story
                    ├── ROVER-STORY-002  (rotation)              → BE sub-story
                    └── obstacle query                           → BE sub-story
                                │
                                └──► MISSION-STORY-004  (obstacle avoidance)  ← Core (authored)
```

MISSION-STORY-005 depends on the valid input contracts of MISSION-STORY-001,
MISSION-STORY-003, and MISSION-STORY-006. The OD-005 CLI validation step must succeed
before the OD-003 occupied-start check in MISSION-STORY-001 can run.

---

## Architectural Decisions Affecting Stories

All five decisions are resolved in the
[architecture decision list](../architecture/11-risks-and-technical-debts.md#architectural-decisions-and-open-questions).

| OD | Decision and status | Affects |
|----|-------------------|---------|
| OD-001 | [Resolved as a project assumption](../architecture/11-risks-and-technical-debts.md#od-001-resolution) — unbounded integer grid | `ROVER-STORY-001-S1` |
| OD-002 | [Resolved](../architecture/11-risks-and-technical-debts.md#od-002-resolution) — CLI arguments, command representation, and final `stdout` format | MISSION-STORY-001, MISSION-STORY-003, MISSION-STORY-006, final-state output |
| OD-003 | [Resolved](../architecture/11-risks-and-technical-debts.md#od-003-resolution) — reject an occupied start before dispatch | `MISSION-STORY-001-S1`; overlap remains outside `MISSION-STORY-003-S1` |
| OD-004 | [Resolved](../architecture/11-risks-and-technical-debts.md#od-004-resolution) — one immediate, flushed `stderr` line per obstacle-blocked forward attempt; final `stdout` unchanged | `MISSION-FE-004.1-S1` through `S3`; `MISSION-INFRA-004.3-S1` verifies Docker observability after FE is GREEN |
| OD-005 | [Resolved as an approved project decision](../architecture/11-risks-and-technical-debts.md#od-005-resolution) — reject malformed CLI input before OD-003 occupancy checking or command dispatch; exit `2`, empty `stdout`, diagnostic on `stderr` | `MISSION-STORY-005-S1` and `MISSION-STORY-005-S2`, implemented, verified, and merged into `main` via [PR #31](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/31) at `fa38780` |

Scenarios in all story bundles use technology-neutral wording and do not prescribe specific
command characters, symbols, or error message formats unless a decision has been approved.

---

## Module 3 Scope — Core Story Bundles

| Story ID | Title | Bundle file | Status |
|----------|-------|-------------|--------|
| MISSION-STORY-004 | Avoid Obstacles and Continue Processing | `mission-management.md` | **Complete — Authored** |
| MISSION-STORY-002 | Execute Command Sequence and Receive Final State | `mission-management.md` | **Complete — Module 3** |

Both bundles are in `docs/user-stories/mission-management.md`. Module 3 Core documentation
is complete.

---

## Final Project Scope — Supporting Stories

All six Supporting bundles were approved individually. All six stories have been
delivered without changing the original Pareto classification.

| Story ID | Title | Documentation status |
|----------|-------|------------|
| ROVER-STORY-001 | Move Rover Forward | [Approved](rover.md#rover-story-001-move-rover-forward) |
| ROVER-STORY-002 | Rotate Rover 90 Degrees | [Approved](rover.md#rover-story-002-rotate-rover-90-degrees) |
| MISSION-STORY-001 | Set Initial Rover Position and Orientation | [Approved](mission-management.md#mission-story-001-set-initial-rover-position-and-orientation) |
| MISSION-STORY-003 | Define Obstacle Positions | [Approved](mission-management.md#mission-story-003-define-obstacle-positions) |
| MISSION-STORY-006 | Provide a Command Sequence | [Approved — reference-only](mission-management.md#mission-story-006-provide-a-command-sequence); invalid input is covered separately by MISSION-STORY-005 |
| MISSION-STORY-005 | Receive Feedback for Invalid Input | [Approved](mission-management.md#mission-story-005-receive-feedback-for-invalid-input) |

---

## Documentation Progress

| Phase | Stories | Bundles documented | Bundles remaining | Status |
|-------|---------|-------------------|-------------------|--------|
| Module 3 | 2 Core | 2 | 0 | **Complete** |
| Final Project | 6 Supporting | 6 | 0 | **Complete** |
| **Total** | **8** | **8** | **0** | **Complete** |

This table tracks documentation progress only.

## Implementation and Verification

All eight stories are implemented, verified, and merged into `main`. The
[post-merge CI run at `fa38780`](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47165907643)
built the Docker image and passed all 52 containerized pytest cases. The 29 acceptance
scenarios include shared and verification-only scenarios; the pytest count is separate.

> For Module 6, all 12 `MISSION-STORY-004` scenarios are
> verified; see the [implementation evidence](mission-management.md#implementation-status).
> `ROVER-STORY-001` reuses existing North and East evidence; its South and West
> E2E examples are [verified](rover.md#decisions-and-verification-status).
> `ROVER-STORY-002` reuses existing rotation tests; its new E2E and controller-level
> examples are [verified](rover.md#decisions-and-verification-status-1).
> `MISSION-STORY-003` reuses existing obstacle coverage; its negative-coordinate E2E
> scenario is [verified](mission-management.md#decisions-and-verification-status).
> `MISSION-STORY-001` reuses valid-start coverage. Its OD-003 startup rejection is
> implemented and [verified locally and in Docker](mission-management.md#decisions-and-verification-status-1)
> under [Issue #26](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/26).
> `MISSION-STORY-006` reuses existing valid-input coverage. [Verification-only results](mission-management.md#verification-results)
> record 14 focused and 27 regression tests passing and the shared local Docker checks
> under [Issue #28](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/28).
> Both `MISSION-STORY-005` scenarios under
> [Issue #30](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/30)
> were implemented, verified, and merged in PR #31.
> The [verification results](mission-management.md#verification-results-1) record
> separate TDD cycles and push CI runs, all 52 regression tests passing, and the
> user-reported local Docker checks.

---

## File Map

| File | Contents | Status |
|------|----------|--------|
| `docs/user-stories/README.md` | This file — full inventory, Pareto analysis, progress tracking | Exists |
| `docs/user-stories/mission-management.md` | MISSION-STORY-004 and MISSION-STORY-002 (Core); MISSION-STORY-003, MISSION-STORY-001, MISSION-STORY-006, and MISSION-STORY-005 (Supporting — approved) | Exists |
| `docs/user-stories/rover.md` | ROVER-STORY-001 and ROVER-STORY-002 (Supporting — approved) | Exists |
