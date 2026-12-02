import subprocess  # nosec B404
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("heading", "expected_stdout"),
    [
        pytest.param("S", "Final position: (0, -1); orientation: S\n", id="south"),
        pytest.param("W", "Final position: (-1, 0); orientation: W\n", id="west"),
    ],
)
def test_rover_story_001_s1_cli_moves_across_zero(heading, expected_stdout):
    # GIVEN: The rover starts at the origin with the given heading and no obstacles.
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    args = ["--position", "0", "0", "--orientation", heading, "--commands", "F"]

    # WHEN: The operator runs a single forward command through the CLI.
    result = subprocess.run(  # nosec B603
        [sys.executable, str(entry_point), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    # THEN: The CLI succeeds and reports the exact new position and unchanged heading.
    assert result.returncode == 0, result.stderr  # nosec B101
    assert result.stdout == expected_stdout  # nosec B101
