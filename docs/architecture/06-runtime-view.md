# 06 — Runtime View

This chapter describes a mission invocation from CLI input through startup and
execution. The four numbered scenarios cover command processing after a
successful startup: forward movement, blocked forward movement, rotation, and
sequence completion.

All behavior occurs within a single process. The CLI entry point, Mission
Controller, Rover, and Map interact through direct calls with no network
communication or asynchronous messaging.

---

## Sequence Diagram

The diagram shows a mission invocation, including malformed-input rejection,
occupied-start rejection, and execution from a clear starting cell. It does not
show the help path or individual parser error cases.

![Mars Rover Command Processing Sequence](diagrams/command-processing-sequence.svg)

### Startup and Validation

1. The CLI parses the command-line arguments and validates the entire command
   sequence. Under [OD-005](11-risks-and-technical-debts.md#od-005-resolution),
   malformed input produces a diagnostic on `stderr` and exits `2` with empty
   `stdout`. Neither the occupancy check nor command dispatch runs.
2. After validation succeeds, the CLI initializes the Rover and Map, then
   creates the Mission Controller with a synchronous blocked-movement callback.
   The CLI asks the controller to check the starting cell using the Map.
3. Under [OD-003](11-risks-and-technical-debts.md#od-003-resolution), an occupied
   start produces a CLI diagnostic on `stderr` and exits `1` with empty `stdout`
   and no command dispatch. Only a clear start proceeds to execution.

---

## Scenario 1 — Successful Forward Movement

The rover advances one step in its current direction.

1. The Mission Controller receives a move-forward command from the command sequence.
2. The Mission Controller asks the Rover to calculate its potential next position, based on its current position and orientation. The Rover returns the candidate position without modifying its state.
3. The Mission Controller queries the Map with the candidate position.
4. The Map reports that the position is not occupied by an obstacle.
5. The Mission Controller instructs the Rover to apply the movement.
6. The Rover updates its position to the candidate position.

---

## Scenario 2 — Blocked Forward Movement

The rover encounters an obstacle and the move is skipped.

1. The Mission Controller receives a move-forward command.
2. The Mission Controller asks the Rover to calculate its potential next position. The Rover returns the candidate position without modifying its state.
3. The Mission Controller queries the Map with the candidate position.
4. The Map reports that the position is occupied by an obstacle.
5. The Mission Controller does not instruct the Rover to move.
6. The Rover's position and orientation remain unchanged.
7. The Mission Controller passes the blocked target coordinates to the CLI
   through its synchronous callback. Under
   [OD-004](11-risks-and-technical-debts.md#od-004-resolution), the CLI writes and
   flushes `Blocked movement: obstacle at (X, Y)` followed by a newline to
   `stderr` before the next command or, if this was the last command, before the
   final result. The controller skips only the blocked move.

---

## Scenario 3 — Rotation

The rover turns left or right without changing its grid position.

1. The Mission Controller receives a rotation command (left or right).
2. The Mission Controller instructs the Rover to rotate in the specified direction.
3. The Rover updates its orientation by 90°. No separate confirmation is emitted.
4. No Map query is made, because rotation does not change the rover's position and cannot result in a collision.

---

## Scenario 4 — Command Sequence Completion

The application returns its result after all commands have been processed.

1. The Mission Controller processes each command in the sequence in order, applying Scenarios 1, 2, or 3 as appropriate for each command.
2. When all commands have been processed, the Mission Controller reads the
   Rover's final position and orientation and returns them to the CLI.
3. The CLI writes `Final position: (X, Y); orientation: D` followed by a newline
   to `stdout` under [OD-002](11-risks-and-technical-debts.md#od-002-resolution).
   The process exits `0`, including when a forward move was blocked.

---

## Runtime Invariants

The following properties hold throughout command processing:

| Invariant | Description |
|-----------|-------------|
| Position integrity | The Rover's position is updated only when the Mission Controller explicitly instructs it to move, after the Map has confirmed the target is clear. |
| Obstacle immutability | The Map's obstacle set is populated once at startup and is not modified during command processing. |
| No direct Rover–Map dependency | The Rover never queries the Map. All obstacle checks are performed by the Mission Controller. |
| Continued processing | A blocked move does not terminate the command sequence. Subsequent commands are always processed. |
| In-memory only | No state is persisted to disk at any point during execution. |
