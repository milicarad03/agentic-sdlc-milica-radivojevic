# Project Verification

All eight Mars Rover stories were implemented, verified, and merged into
`main`. The [story inventory](user-stories/README.md) records **29 unique
acceptance scenarios**: 11 original/E2E, 4 frontend (CLI), 7 backend, and
7 infrastructure. Shared and verification-only scenarios reuse evidence where
appropriate. The automated suite has **25 test functions and 52 pytest cases**,
including parameterized cases; those counts are separate from the scenario count.

## Multi-agent workflow

The Architecture Agent maintained the arc42 chapters, diagrams, and decisions.
The Requirements Agent mapped approved stories and scenarios to that
architecture. The TDD/BDD Agent tested each behavior against the existing code,
implemented missing behavior, and ran regressions. The CI/CD Agent maintained
the Docker build-and-test workflow. The Git Agent coordinated issues, branches,
commits, CI checks, and PR delivery. Human review approved scope and merges;
the user supplied direct local Docker evidence where agent access was blocked.

## Story delivery and evidence

**Genuine RED → GREEN** means a test first failed for missing or incorrect
behavior and then passed after a fix. Refactoring was reviewed, not assumed:
several increments needed none, and invalid-input S2 had formatting-only cleanup
followed by a retest. **Coverage-only** tests passed against existing behavior.
**Verification-only** work reused existing tests or direct checks without a new
scenario implementation.

| Story | Issue → merged PR | TDD classification and evidence |
|---|---|---|
| `MISSION-STORY-002` | [#11][i11] → [#12][p12] | Genuine RED → GREEN for forward motion (`0a43f15`), state retrieval (`56e38c5`), relative turns, CLI entry, and final output. Dispatch, continuation, and E2E tests added coverage that passed first run. See the [Core verification record](user-stories/mission-management.md#implementation-status-1) and [PR CI][c12]. |
| `MISSION-STORY-004` | [#16][i16] → [#17][p17] | Genuine RED → GREEN for flushed blocked-movement feedback (`b1e44ec`, [CI][c17]); no refactor needed. The other increments were coverage-only or verification-only. See the [scenario evidence](user-stories/mission-management.md#implementation-status). |
| `ROVER-STORY-001` | [#20][i20] → [#21][p21] | Coverage-only South/West movement cases (`a0878a5`, [CI][c21]); see [forward verification](user-stories/rover.md#decisions-and-verification-status). |
| `ROVER-STORY-002` | [#22][i22] → [#23][p23] | Coverage-only controller and CLI rotation cases (`7b97066`, `7b18858`, `f0861ea`, [CI][c23]); see [rotation verification](user-stories/rover.md#decisions-and-verification-status-1). |
| `MISSION-STORY-003` | [#24][i24] → [#25][p25] | Coverage-only negative-coordinate obstacle case (`6e2836a`, [CI][c25]); see [obstacle verification](user-stories/mission-management.md#decisions-and-verification-status). |
| `MISSION-STORY-001` | [#26][i26] → [#27][p27] | Genuine RED → GREEN for rejecting an occupied start before dispatch (`19fbc4b`, [CI][c27]); no refactor needed. See [startup verification](user-stories/mission-management.md#decisions-and-verification-status-1). |
| `MISSION-STORY-006` | [#28][i28] → [#29][p29] | Verification-only; reused valid-input and dispatch tests (`f4376ca`, [CI][c29]). See [command input verification](user-stories/mission-management.md#verification-results). |
| `MISSION-STORY-005` | [#30][i30] → [#31][p31] | S1 had 4 genuine RED cases and 15 already passing (`cc61aad`, [CI][c31a]); S2 had 6 genuine RED cases (`ffd7f2f`, [CI][c31b]). See [invalid-input verification](user-stories/mission-management.md#verification-results-1). |

### Historical limitations

- Not every scenario had a distinct RED → GREEN → REFACTOR cycle or GREEN
  commit. Shared verification and already-passing behavior do not count as
  genuine RED. PR #12 introduced backend changes before the INFRA CLI
  increment; the full INFRA → BE → FE → E2E order is not demonstrated across
  every story.
- PR #12 retained its commits in the PR but was squash-merged. Earlier CI path
  filters did not cover all root-level Python changes, and available CI history
  does not substantiate every older GREEN SHA. The documented RED runs were
  local. Hook passes are recorded where available, but Git history does not
  independently prove that hooks ran for every historical commit.
- [PR #10][p10] merged with failing bootstrap CI before tests existed; that was
  not a scenario RED. At the audit, `main` had no enforced CI merge gate. The
  current Docker workflow runs on branch pushes and PRs to `main`; it does not
  exercise the separate direct CLI command. The baseline run also reported a
  non-blocking Node.js 20 deprecation warning for `actions/checkout@v4`.

## Docker verification

The user built `kata-tests:latest` (image `b0d05282d2d6`) from clean revision
`ffd7f2f`. Containerized pytest passed all **52 cases**. A separate
`--network none` `FRF` mission reported the blocked move and final state
`(1, 0)`, heading `E`, then exited `0`. Direct malformed-input checks exited
`2`, including when the requested starting cell was also occupied. See the
[local Docker record](user-stories/mission-management.md#verification-results-1).

Separately, [post-merge CI][baseline-ci] at `fa38780` built the image and passed
all **52 cases** in Docker. The architecture and requirements documentation
follow-up at `7d229c5` also passed [Docker CI][docs-ci].

## Fresh-clone verification on another Linux computer

**Pending.** From a fresh clone, follow the [README](../README.md) using Git and
Docker only. Record the exact revision, Linux and Docker versions, a fresh
image build, pytest totals, and stdout, stderr, and exit codes for the
network-disabled valid and malformed-input missions. The existing local Docker
run and CI do not establish this second-computer check.

## Sphinx and GitHub Pages

**Pending.** The Sphinx build and GitHub Pages deployment are not yet verified.
The expected site is
<https://milicarad03.github.io/agentic-sdlc-milica-radivojevic/>.
Overall delivery remains tracked in [Module 6 issue #13][i13].

[i11]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/11
[i13]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/13
[i16]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/16
[i20]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/20
[i22]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/22
[i24]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/24
[i26]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/26
[i28]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/28
[i30]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/issues/30
[p10]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/10
[p12]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/12
[p17]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/17
[p21]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/21
[p23]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/23
[p25]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/25
[p27]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/27
[p29]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/29
[p31]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/pull/31
[c12]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46445981668
[c17]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46934611518
[c21]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46955386431
[c23]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46962959520
[c25]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46966666705
[c27]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46972633969
[c29]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/46978430802
[c31a]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47162384423
[c31b]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47162579774
[baseline-ci]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47165907643
[docs-ci]: https://github.com/milicarad03/agentic-sdlc-milica-radivojevic/actions/runs/47176208050
