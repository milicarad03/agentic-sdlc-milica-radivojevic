import subprocess  # nosec B404
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("heading", "command", "expected_stdout"),
    [
        pytest.param("S", "L", "Final position: (2, 3); orientation: E\n", id="left"),
        pytest.param("W", "R", "Final position: (2, 3); orientation: N\n", id="right"),
    ],
)
def test_rover_story_002_s1_cli_reports_turn_in_place(
    heading, command, expected_stdout
):
    # GIVEN: The rover starts at (2, 3) with the given heading and no obstacles.
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    args = ["--position", "2", "3", "--orientation", heading, "--commands", command]

    # WHEN: The operator runs a single rotation command through the CLI.
    result = subprocess.run(  # nosec B603
        [sys.executable, str(entry_point), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    # THEN: The CLI succeeds and reports the unchanged position and new heading.
    assert result.returncode == 0, result.stderr  # nosec B101
    assert result.stdout == expected_stdout  # nosec B101
