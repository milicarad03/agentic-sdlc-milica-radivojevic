import subprocess  # nosec B404
import sys
from pathlib import Path


def test_mission_story_002_s1_mission_fe_004_1_s3_clear_route_is_silent():
    # GIVEN: A Rover at (0, 0) facing North, with no obstacles.
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    args = ["--position", "0", "0", "--orientation", "N", "--commands", "FRF"]

    # WHEN: The user runs forward, right, forward through the CLI.
    result = subprocess.run(  # nosec B603
        [sys.executable, str(entry_point), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    # THEN: The mission succeeds and reports its final state with no diagnostic.
    assert result.returncode == 0, result.stderr  # nosec B101
    assert result.stdout == "Final position: (1, 1); orientation: E\n"  # nosec B101
    assert result.stderr == ""  # nosec B101


def test_mission_story_002_s2_blocked_move_does_not_end_mission():
    # GIVEN: A Rover at (0, 0) facing North, with an obstacle at (0, 1).
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    args = ["--position", "0", "0", "--orientation", "N", "--commands", "FRF"]
    args.extend(["--obstacle", "0", "1"])

    # WHEN: The user runs forward, right, forward through the CLI.
    result = subprocess.run(  # nosec B603
        [sys.executable, str(entry_point), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    # THEN: The mission skips the blocked move and reports the state after the detour.
    assert result.returncode == 0, result.stderr  # nosec B101
    assert result.stdout == "Final position: (1, 0); orientation: E\n"  # nosec B101


def test_mission_story_002_s3_mixed_commands_report_final_state():
    # GIVEN: A Rover at (0, 0) facing North, with an obstacle at (0, 1).
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    args = ["--position", "0", "0", "--orientation", "N", "--commands", "FRFLF"]
    args.extend(["--obstacle", "0", "1"])

    # WHEN: The user runs forward, right, forward, left, forward through the CLI.
    result = subprocess.run(  # nosec B603
        [sys.executable, str(entry_point), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    # THEN: The rover skips the blocked move and finishes one cell east and north.
    assert result.returncode == 0, result.stderr  # nosec B101
    assert result.stdout == "Final position: (1, 1); orientation: N\n"  # nosec B101
