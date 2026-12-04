# Mars Rover Kata

Mars Rover is a command-line simulator for navigating an obstacle map. Give the
rover a starting position, a heading, and a sequence of instructions. It follows
the instructions in order, skips forward moves that would hit an obstacle, and
reports where it ends up. This is a software kata, not a controller for real
hardware.

This repository is the Module 6 final project for **Agentic SDLC: Building a
Software Factory**. It brings together the course work on Git, architecture,
requirements, CI/CD, and test-driven and behavior-driven development.
Final delivery is tracked in [issue #13](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/13).

## Course progress

| Module | Status |
|---|---|
| Module 1 — Git workflow | Completed |
| Module 2 — Architecture | Completed |
| Module 3 — Requirements | Completed |
| Module 4 — CI/CD | Completed |
| Module 5 — TDD/BDD | Completed; implementation merged in PR #12 |
| Module 6 — Final project | Implementation complete; final delivery and review tracked in issue #13 |

The completion status refers to delivered project work. Historical TDD
limitations and verification evidence are recorded in
[Project Verification](docs/verification.md).

## Features

- Navigate an unbounded integer grid, including negative coordinates.
- Move forward one cell or turn left or right 90° without changing position.
- Supply zero or more obstacles. Each blocked forward attempt is reported to
  standard error; the remaining commands still run.
- Reject malformed input or an occupied starting cell before running any
  commands. A completed mission prints its final position and heading to
  standard output.

## Stack and architecture

The application uses Python 3.12 and the standard library. Docker packages the
CLI and its test environment; pytest is a test dependency only. GitHub Actions
builds the image and runs the tests in Docker.

The CLI is a single local process. [`mars_rover.py`](mars_rover.py) parses and
validates arguments and formats output. The
[Mission Controller](mission_controller.py) checks the starting cell and
coordinates commands. The [Rover](rover.py) holds position and heading and
calculates moves. The [Map](map.py) stores obstacles and answers occupancy
queries. All mission state is in memory and discarded on exit. No database,
network service, or published port is needed.

## Quick start on Linux

You need **Git**, **Docker Engine** with a running local daemon, and permission
to access that daemon. The first build needs network access to pull the Python
base image and install pytest. You do not need host Python, a virtual
environment, a prebuilt image, or any untracked files.

```sh
git --version
docker version
```

`docker version` should show both **Client** and **Server**. If access to the
daemon socket is denied, use `sudo docker version` and prefix the other Docker
commands with `sudo` if your Linux account and local policy allow it. Do not run
`git clone` with `sudo`.

From any writable parent directory, clone the repository and build the image
from the checkout root:

```sh
git clone https://github.com/milicarad03/agentic-sdlc-milica-radivojevic.git
cd agentic-sdlc-milica-radivojevic
git rev-parse HEAD
docker build -t kata-tests .
```

### Run the CLI with networking disabled

```sh
docker run --rm --network none kata-tests python mars_rover.py --position 0 0 --orientation N --commands FRF --obstacle 0 1
```

The first `F` is blocked. The rover then turns right and moves one cell east.
The process exits `0`.

**Standard output:**

```text
Final position: (1, 0); orientation: E
```

**Standard error:**

```text
Blocked movement: obstacle at (0, 1)
```

This command overrides the image's default test command. `--network none`
disables container networking and `--rm` removes the container after it exits.

### Run the automated tests

```sh
docker run --rm kata-tests
```

With no command override, the container runs
`python -m pytest tests/ -v --tb=short` and returns pytest's exit code. The
delivered suite has 52 test cases. Running it does not replace the separate
network-disabled CLI check above.

### Interactive demo

From the repository root on Linux, run `bash scripts/demo.sh`. The menu covers
normal movement, obstacle avoidance, input rejection, crossing zero, turning
in place, and repeated blocks with multiple obstacles. Choose **10** to enter
your own starting coordinates, heading, commands, and obstacle coordinates
(enter `0` for no obstacles).

Missions run with networking disabled. The demo shows each command, its actual
output, and its exit code before returning to the menu. Successful missions
with a compact coordinate range also show initial and final ASCII grids on the
same viewport, with heading arrows, obstacles, coordinates, and a command
legend. The final state is taken from the actual CLI output; no route is
simulated. Colors are optional, and large coordinate ranges fall back to text.

Choose **11** for the project overview, CI/CD evidence, live documentation
links, and a suggested presentation order. Choose **5** to run all tests or
**6** to rebuild `kata-tests:demo` after updating the checkout. The script builds
the image if it is missing and offers to use `sudo` if it cannot access the
daemon. No host Python is required.

## CLI reference

| Argument | Accepted values |
|---|---|
| `--position X Y` | Required. Two integer coordinates, including negative values. |
| `--orientation D` | Required. One of `N`, `E`, `S`, or `W`. |
| `--commands SEQUENCE` | Required. A non-empty string of uppercase `F` (forward), `L` (left), and `R` (right), without spaces or separators. |
| `--obstacle X Y` | Optional and repeatable. Two integers per obstacle; omit for an empty map. |
| `-h`, `--help` | Show usage and exit without running a mission. |

| Exit code | Meaning |
|---|---|
| `0` | Mission completed. The final state is on stdout. Each blocked forward attempt produces one immediate stderr line but does not fail the mission. Help also exits `0`. |
| `1` | Valid input, but the starting cell is occupied. Stdout is empty. Stderr reports `Invalid initial position: obstacle at (X, Y)`. |
| `2` | Invalid arguments or command sequence. Stdout is empty. Stderr explains the error. No commands run, even if a valid command appears first. |

For example, this request has both a malformed sequence and an occupied
starting cell. Argument validation takes precedence, so it exits `2`, not `1`:

```sh
docker run --rm --network none kata-tests python mars_rover.py --position 2 3 --orientation N --commands FXR --obstacle 2 3
```

Stderr includes `--commands must be a non-empty string containing only F, L, and R`.
Unknown and abbreviated long options such as `--comm` are also rejected. See
[the architecture decisions](docs/architecture/11-risks-and-technical-debts.md#architectural-decisions-and-open-questions)
for the full CLI contract.

## Run the Mars Rover locally

For development without Docker, run the same mission from the repository root
with Python 3.12 or newer:

```sh
python mars_rover.py --position 0 0 --orientation N --commands FRF --obstacle 0 1
```

Host Python is optional and is not needed for the Docker steps.

## Repository structure

| Path | Contents |
|---|---|
| `mars_rover.py` | CLI entry point and input validation |
| `mission_controller.py`, `rover.py`, `map.py` | Mission coordination, rover behavior, and obstacle storage |
| `Dockerfile`, `requirements.txt` | Docker image definition and test dependencies |
| `tests/` | Automated component and CLI tests |
| `docs/architecture/` | Twelve arc42 chapters and diagram sources and renders |
| `docs/user-stories/` | Requirements inventory, acceptance scenarios, and verification evidence |
| `.github/workflows/` | GitHub Actions CI |
| `.kiro/agents/`, `.opencode/agents/`, `scripts/hooks/` | Course agent definitions and contributor hooks |

## Documentation

- [arc42 architecture](docs/architecture/01-introduction-and-goals.md)
  and [Linux deployment view](docs/architecture/07-deployment-view.md)
- [Story inventory](docs/user-stories/README.md): eight stories and 29 unique
  acceptance scenarios, with [Mission](docs/user-stories/mission-management.md)
  and [Rover](docs/user-stories/rover.md) story bundles
- [Live Sphinx documentation on GitHub Pages](https://milicarad03.github.io/agentic-sdlc-milica-radivojevic/)

## Author and license

Milica Radivojevic ([@milicarad03](https://github.com/milicarad03)).
Released under the [MIT License](LICENSE).
