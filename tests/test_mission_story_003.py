import subprocess  # nosec B404
import sys
from pathlib import Path


def test_mission_story_003_s1_negative_obstacles_block_both_moves():
    # GIVEN: A rover at (-2, 0) facing South with obstacles one cell South and West.
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    args = "--position -2 0 --orientation S --obstacle -2 -1 --obstacle -3 0"

    # WHEN: The operator runs forward, right, forward through the CLI.
    result = subprocess.run(  # nosec B603
        [sys.executable, str(entry_point), *args.split(), "--commands", "FRF"],
        capture_output=True,
        check=False,
        timeout=10,
    )

    # THEN: Both supplied obstacles block moves in order, with exact output and exit 0.
    assert result.returncode == 0, result.stderr  # nosec B101
    assert result.stdout == b"Final position: (-2, 0); orientation: W\n"  # nosec B101
    expected_stderr = (
        b"Blocked movement: obstacle at (-2, -1)\n"
        b"Blocked movement: obstacle at (-3, 0)\n"
    )
    assert result.stderr == expected_stderr  # nosec B101
