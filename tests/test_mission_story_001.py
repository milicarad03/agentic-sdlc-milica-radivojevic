import subprocess  # nosec B404
import sys
from contextlib import suppress
from pathlib import Path
from unittest.mock import patch

from mars_rover import main
from mission_controller import MissionController


def test_mission_story_001_s1_occupied_start_is_rejected_before_dispatch(monkeypatch):
    # GIVEN: A rover at (2, 3) facing North, with an obstacle on its starting cell.
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    args = ["--position", "2", "3", "--orientation", "N", "--commands", "F"]
    args.extend(["--obstacle", "2", "3"])
    monkeypatch.setattr(sys, "argv", [str(entry_point), *args])

    # WHEN: The operator starts the mission via the CLI, observing dispatch separately.
    result = subprocess.run(  # nosec B603
        [sys.executable, str(entry_point), *args],
        capture_output=True,
        check=False,
        timeout=10,
    )
    with (
        patch.object(
            MissionController,
            "execute",
            autospec=True,
            side_effect=MissionController.execute,
        ) as dispatch,
        suppress(SystemExit),
    ):
        main()

    # THEN: The CLI rejects the start with the exact diagnostic and no dispatch.
    assert {  # nosec B101
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "dispatch_calls": dispatch.call_count,
    } == {
        "exit_code": 1,
        "stdout": b"",
        "stderr": b"Invalid initial position: obstacle at (2, 3)\n",
        "dispatch_calls": 0,
    }
