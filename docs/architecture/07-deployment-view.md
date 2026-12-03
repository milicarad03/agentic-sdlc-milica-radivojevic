# 07 — Deployment View

## Overview

Mars Rover is a single local Python CLI application. [Issue #13](https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/13) requires local Docker for Module 6 deployment and acceptance verification. Running directly with host Python remains supported for development, but neither a host run nor a containerized pytest run substitutes for running the CLI itself in Docker.

Docker packages the same application; it does not change [ADR-001](09-architecture-decisions.md#adr-001-use-python-cli-with-in-memory-state). Each invocation starts one CLI process, processes commands, prints the result, and exits. No HTTP service, published ports, AWS infrastructure, database, or external runtime service is needed.

---

## Deployment Diagram

The diagram shows two alternative ways to run the same CLI on one Linux
computer. For Module 6 acceptance, a local Docker container supplies Python
from the `kata-tests` image; the direct CLI run uses `--network none` and
publishes no ports. For development, the user can run the CLI directly with
host Python. Each path starts one process with the same CLI entry point and
three mission components. The two paths are not separate deployment units and
do not communicate with each other.

![Mars Rover Deployment](diagrams/deployment.svg)

---

## Runtime Environment

The following environment is required to run the application.

| Requirement | Description |
|-------------|-------------|
| Python interpreter | For direct development runs, use a host interpreter compatible with the repository's [Python requirement](../../pyproject.toml) (`>=3.12`). For Docker, the [Dockerfile](../../Dockerfile) supplies Python via `python:3.12-slim`; no host Python is needed for the Docker commands below. |
| Python standard library | The application uses only the Python standard library. No third-party packages need to be installed. |
| Docker | Module 6 requires access to the Docker daemon on the local Linux computer. The build may need network access to fetch the base image and install test dependencies; the direct CLI acceptance run disables container networking and publishes no ports. |
| Terminal | The user interacts with the application through a command-line terminal. |
| Local file system | The application source files must be accessible to the Python interpreter. No write access to the file system is required at runtime. |

The CLI needs no network connection at runtime. pytest is installed in the image for testing only, in line with [TC-2](02-constraints.md#technical-constraints).

---

## Deployment Structure

The three logical components — Mission Controller, Rover, and Map — are not independently deployed. They execute together inside the single Mars Rover CLI process on the local computer.

| Element | Deployment location | Notes |
|---------|--------------------:|-------|
| Mars Rover CLI | Local computer, single application process | The only deployable unit. Runs inside Docker for Module 6 deployment or directly with host Python for development. |
| Mission Controller | Inside the Mars Rover CLI process | Coordinates command execution for the duration of one run. |
| Rover | Inside the Mars Rover CLI process | Holds position and orientation in memory. State is discarded on exit. |
| Map | Inside the Mars Rover CLI process | Holds obstacle locations in memory. Populated at startup, read-only during execution. |

All rover state and obstacle information exist only in memory. When the process exits, all state is discarded. There is no persistence between runs.

---

## Deployment Steps

Run the three operations separately from the repository root, regardless of
where it was cloned. They map to the shared
[`MISSION-INFRA-004.1` scenarios](../user-stories/mission-management.md#mission-infra-0041-build-the-image-and-run-the-cli-and-pytest-in-local-docker).

### 1. Build the Docker image (`MISSION-INFRA-004.1-S2`)

```sh
docker build -t kata-tests .
```

The [Dockerfile](../../Dockerfile) sets `/app` as the working directory, installs the test dependencies from [`requirements.txt`](../../requirements.txt) (`pytest>=8,<10`), then copies the project into the image. A successful build exits with code `0` and leaves the `kata-tests` image available locally.

### 2. Run the CLI with networking disabled (`MISSION-INFRA-004.1-S1`)

```sh
docker run --rm --network none kata-tests python mars_rover.py --position 0 0 --orientation N --commands FRF --obstacle 0 1
```

The explicit command overrides the image's default pytest command.
`--network none` disables container networking, and `--rm` removes the
container when it exits. The CLI skips the blocked first move and continues
as specified by [ADR-002](09-architecture-decisions.md#adr-002-continue-command-processing-after-a-blocked-movement).
Verify exit code `0` and that stdout includes
`Final position: (1, 0); orientation: E`. The baseline check does not require
blocked-movement feedback; its [OD-004](11-risks-and-technical-debts.md#od-004-resolution)
diagnostic is verified separately under `MISSION-INFRA-004.3-S1`.

### 3. Run pytest in the container (`MISSION-INFRA-004.1-S3`)

```sh
docker run --rm kata-tests
```

With no override, the image runs `python -m pytest tests/ -v --tb=short`. Verify that pytest collects at least one test, runs the suite, reports results, and returns its exit code through Docker (`0` for success; non-zero for failures or if no tests are collected).

## Local Development and GitHub Actions CI

For day-to-day development, the [host Python workflow](../../README.md#run-the-mars-rover-locally) runs the same CLI without building an image. For Module 6 acceptance, run all three Docker operations locally and record their results separately.

On matching push or pull request events, the [`build-and-test` GitHub Actions job](../../.github/workflows/ci.yml) runs on `ubuntu-latest`. It builds the same `kata-tests` image and runs the default pytest command in Docker. It does not run the separate CLI command with `--network none` or deploy the application anywhere. A green CI run does not replace local CLI verification.
