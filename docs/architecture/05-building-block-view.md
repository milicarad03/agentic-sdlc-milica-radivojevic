# 05 — Building Block View

## Overview

The Mars Rover System is a single Python CLI application. The Mars Rover CLI is the system's only deployable unit. Mission Controller, Rover, and Map are logical components within this application, not independently deployable processes or services.

This chapter describes the system's static structure at two levels of detail:

- **Level 1 (Container):** the single application within the system boundary.
- **Level 2 (Component):** the three logical components inside that application.

---

## Level 1: Container View

The Mars Rover System contains exactly one container: the Mars Rover CLI application. The User interacts with it directly through the command line.

![Mars Rover Container Diagram](diagrams/c4-container.svg)

| Element | Type | Description |
|---------|------|-------------|
| User | Person | Provides the initial rover position and orientation, the obstacle map, and the command sequence. Receives the resulting position and orientation. |
| Mars Rover CLI | Python application | The single runnable application. Accepts all inputs, executes the command sequence, enforces obstacle avoidance, and reports the result. Runs locally as a single process with no external dependencies. |

---

## Level 2: Component View

The Mars Rover CLI contains the CLI entry point and three logical mission
components: Mission Controller, Rover, and Map. The entry point is the application
boundary for terminal I/O. All four elements run in the same process; none is
deployed separately.

![Mars Rover Component Diagram](diagrams/c4-component.svg)

### CLI Entry Point

**Responsibility:** Parse command-line arguments, validate mission input, and
format diagnostics and final output.

- Rejects malformed arguments and invalid command sequences under
  [OD-005](11-risks-and-technical-debts.md#od-005-resolution) before creating
  mission state or calling the OD-003 occupancy check.
- Creates the Rover, Map, and Mission Controller after validation succeeds.
  Asks the controller to check the starting cell and, if it is clear, to execute
  the validated command sequence.
- Writes diagnostics to `stderr`, including synchronous, flushed blocked-movement
  feedback under [OD-004](11-risks-and-technical-debts.md#od-004-resolution).
  Writes the final position and orientation to `stdout` when execution completes.

OD-005 was implemented and verified in
[MISSION-STORY-005](../user-stories/mission-management.md#verification-results-1)
and merged into `main` in [PR #31](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/31)
at `fa38780`.

### Mission Controller

**Responsibility:** Mission startup and command execution coordination.

- Receives the initialized Rover and Map from the CLI, then receives the validated command sequence when execution is requested. It does not parse command-line arguments or format diagnostics.
- At mission startup, checks the requested initial position against the Map using its existing occupancy query. An occupied start is rejected before command dispatch under [OD-003](11-risks-and-technical-debts.md#od-003-resolution); the CLI formats the startup diagnostic.
- Iterates over the command sequence, dispatching each command.
- For each move-forward command, queries the Map to determine whether the target position is free before instructing the Rover to move. If blocked, reports the target coordinates to the CLI through a synchronous callback and continues.
- For rotation commands, instructs the Rover directly without consulting the Map.
- Returns the rover's resulting position and orientation to the CLI for reporting.

The Mission Controller holds no domain logic for movement or grid rules. Its role is coordination.

### Rover

**Responsibility:** Position, orientation, and movement calculations.

- Maintains the rover's current position (x, y) and orientation (N, E, S, W) as mutable state.
- Given the current position and orientation, calculates the potential next position for a move-forward command without updating state.
- Applies a forward movement when the Mission Controller confirms the target position is clear. The rover's position is not updated when a movement is blocked.
- Applies left and right rotation commands, updating orientation by 90° in the requested direction.

The Rover encodes movement and rotation rules but makes no decisions about obstacle avoidance.

### Map

**Responsibility:** Obstacle storage and occupancy queries.

- Stores the set of obstacle positions provided at startup as an in-memory collection.
- Answers queries from the Mission Controller: given a position, is it occupied by an obstacle?
- The obstacle set is populated once from user input and treated as read-only during command processing.

The Map holds no knowledge of the rover's current position or the commands being executed.

---

## Component Interactions

| Interaction | From | To | Description |
|-------------|------|----|-------------|
| Initialize mission state | CLI Entry Point | Rover, Map | Builds the initial rover state and obstacle set from validated arguments. |
| Check start and execute | CLI Entry Point | Mission Controller | Requests the starting-cell check before asking the controller to execute the sequence. |
| Report a blocked target | Mission Controller | CLI Entry Point | Passes blocked coordinates through a callback before processing continues. The CLI formats and flushes the diagnostic. |
| Calculate next position | Mission Controller | Rover | Before each move-forward, the Mission Controller asks the Rover to calculate the potential next position. |
| Query obstacle occupancy | Mission Controller | Map | Checks the rover's starting cell at startup and candidate cells during forward commands. |
| Apply movement | Mission Controller | Rover | If the Map reports the position is clear, the Mission Controller instructs the Rover to apply the move. |
| Apply rotation | Mission Controller | Rover | For turn commands, the Mission Controller instructs the Rover to update its orientation. |

There is no direct dependency between Rover and Map. The Mission Controller mediates all interactions between them.

---

## Design Notes

- When a move-forward command is blocked by an obstacle, the rover remains at its current position and orientation. The blocked movement is skipped, and the Mission Controller continues processing the remaining commands in sequence.
- The CLI entry point and the three mission components run in the same process. Mission state stays in memory; there are no network calls, serialization, or inter-process communication.
- The number of Python source files used to implement these components is an implementation detail and is not constrained by this document.
