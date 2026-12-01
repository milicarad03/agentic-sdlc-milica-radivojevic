# Agentic SDLC: Building a Software Factory

This repository contains my work and progress for the Agentic SDLC: Building a Software Factory course.

## Course Progress

- [x] Module 1: Git — workflow agent
- [x] Module 2: Software Architecture — arc42 design agent
- [x] Module 3: Software Requirements — user story derivation agent
- [x] Module 4: CI/CD — deployment pipeline agent
- [ ] Module 5: TDD/BDD — multi-agent test system
- [ ] Module 6: Final Project — individual kata using all agents

## Run the Mars Rover locally

From the repository root, run:

```sh
python mars_rover.py --position 0 0 --orientation N --commands FRF --obstacle 0 1
```

This starts the rover at `(0, 0)` facing North with an obstacle directly ahead.
The first forward move is blocked, then the rover turns East and moves forward.
The CLI prints the final state:

```text
Final position: (1, 0); orientation: E
```

See [OD-002](docs/architecture/11-risks-and-technical-debts.md#od-002-resolution)
for the argument format.
