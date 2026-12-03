# 03 — System Scope and Context

## System Scope

The Mars Rover System simulates the movement of a single rover on a grid that contains obstacles.

**Inside scope:**

- Accepting the rover's initial position and orientation.
- Accepting a map that defines the locations of obstacles on the grid.
- Accepting and processing a sequence of movement and rotation commands.
- Enforcing obstacle avoidance: preventing the rover from moving into an obstacle position.
- Reporting the rover's resulting position and orientation.

**Outside scope:**

- Persistent storage of rover state or mission history between runs.
- Multiple concurrent rovers or missions.
- A graphical or web-based user interface.
- Network communication or remote access.
- Real hardware rover control or sensor integration.

---

## Business Context

The single external actor is the **User**, who interacts with the Mars Rover System directly through the CLI.

| Direction | Actor | Information |
|-----------|-------|-------------|
| Input | User → Mars Rover System | Initial rover position (x, y) and orientation (N, E, S, W) |
| Input | User → Mars Rover System | Map of obstacle locations on the grid |
| Input | User → Mars Rover System | Sequence of commands: move forward, turn left 90°, turn right 90° |
| Output | Mars Rover System → User | Resulting rover position and orientation after command processing |

There are no other external actors, systems, or integrations.

---

## Technical Context

The Mars Rover System is accessed exclusively through a Python command-line interface running as a single local process.

| Interaction | Technology | Description |
|-------------|------------|-------------|
| User input | Command-line arguments (`argv`) | The user supplies the initial position, orientation, obstacle locations (if any), and command sequence as arguments. The CLI does not read mission input from standard input. |
| System output | CLI (stdout) | The system prints the rover's resulting position and orientation to standard output. |
| Diagnostics | CLI (stderr) | The CLI reports an occupied starting position ([OD-003](11-risks-and-technical-debts.md#od-003-resolution)), blocked movement ([OD-004](11-risks-and-technical-debts.md#od-004-resolution)), and malformed input ([OD-005](11-risks-and-technical-debts.md#od-005-resolution)) on standard error. |

No external APIs, databases, message brokers, or network services are involved. All state exists in memory for the duration of a single run and is discarded when the process exits.

---

## C4 System Context Diagram

The diagram below shows the Mars Rover System as a whole, the User as the sole external actor, and the interactions between them.

![Mars Rover System Context](diagrams/c4-context.svg)

*Source: `docs/architecture/diagrams/c4-context.puml`*
