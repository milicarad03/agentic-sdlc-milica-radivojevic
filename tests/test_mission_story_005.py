import sys
from unittest.mock import patch

import pytest

from mars_rover import main
from mission_controller import MissionController

_POSITION = ("--position", "2", "3")
_ORIENTATION = ("--orientation", "N")
_COMMANDS = ("--commands", "F")
_OCCUPIED = ("--obstacle", "2", "3")


def _run_cli(args, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["mars_rover.py", *args])
    with (
        patch.object(
            MissionController,
            "is_initial_position_occupied",
            autospec=True,
            side_effect=MissionController.is_initial_position_occupied,
        ) as occupancy,
        patch.object(
            MissionController,
            "execute",
            autospec=True,
            side_effect=MissionController.execute,
        ) as dispatch,
    ):
        try:
            main()
        except SystemExit as exc:
            code = exc.code
        else:
            code = 0

    stdout, stderr = capsys.readouterr()
    return (code, stdout, occupancy.call_count, dispatch.call_count), stderr


@pytest.mark.parametrize(
    ("args", "diagnostic"),
    [
        pytest.param(_ORIENTATION + _COMMANDS, "--position", id="missing-position"),
        pytest.param(
            ("--position", "2") + _ORIENTATION + _COMMANDS,
            "--position",
            id="short-position",
        ),
        pytest.param(
            _POSITION + ("4",) + _ORIENTATION + _COMMANDS, "4", id="extra-coordinate"
        ),
        pytest.param(
            ("--position", "x", "3") + _ORIENTATION + _COMMANDS,
            "--position",
            id="noninteger-position",
        ),
        pytest.param(_POSITION + _COMMANDS, "--orientation", id="missing-orientation"),
        pytest.param(
            _POSITION + ("--orientation",) + _COMMANDS,
            "--orientation",
            id="missing-heading",
        ),
        pytest.param(
            _POSITION + _ORIENTATION + ("E",) + _COMMANDS, "E", id="extra-heading"
        ),
        pytest.param(
            _POSITION + ("--orientation", "Q") + _COMMANDS,
            "--orientation",
            id="unknown-heading",
        ),
        pytest.param(
            _POSITION + ("--orientation", "NE") + _COMMANDS,
            "--orientation",
            id="multicharacter-heading",
        ),
        pytest.param(
            _POSITION + ("--orientation", "") + _COMMANDS,
            "--orientation",
            id="empty-heading",
        ),
        pytest.param(
            _POSITION + _ORIENTATION + _COMMANDS + ("--obstacle", "2"),
            "--obstacle",
            id="short-obstacle",
        ),
        pytest.param(
            _POSITION + _ORIENTATION + _COMMANDS + _OCCUPIED + ("4",),
            "4",
            id="extra-obstacle-coordinate",
        ),
        pytest.param(
            _POSITION + _ORIENTATION + _COMMANDS + _OCCUPIED + ("--obstacle", "2", "y"),
            "--obstacle",
            id="noninteger-second-obstacle",
        ),
        pytest.param(_POSITION + _ORIENTATION, "--commands", id="missing-commands"),
        pytest.param(
            _POSITION + _ORIENTATION + ("--commands",),
            "--commands",
            id="missing-command-value",
        ),
        pytest.param(
            _POSITION + _ORIENTATION + _COMMANDS + ("--unknown",),
            "--unknown",
            id="unknown-option",
        ),
        pytest.param(
            _POSITION + _ORIENTATION + ("--comm", "F"),
            "--commands",
            id="abbreviated-command-option",
        ),
        pytest.param(
            _POSITION + _ORIENTATION + ("--comm", "F") + _OCCUPIED,
            "--commands",
            id="abbreviation-with-occupied-start",
        ),
        pytest.param(
            _POSITION + _ORIENTATION + _COMMANDS + ("stray",),
            "stray",
            id="stray-positional",
        ),
    ],
)
def test_mission_story_005_s1_rejects_bad_args(args, diagnostic, monkeypatch, capsys):
    # GIVEN: The argument example has one malformed input and otherwise valid values.

    # WHEN: The operator invokes the CLI.
    outcome, stderr = _run_cli(args, monkeypatch, capsys)

    # THEN: Input rejection exits 2 without output, an occupancy check, or dispatch.
    assert outcome == (2, "", 0, 0), stderr  # nosec B101
    assert stderr and diagnostic in stderr.splitlines()[-1]  # nosec B101
    assert "Traceback" not in stderr  # nosec B101


@pytest.mark.parametrize(
    ("sequence", "obstacle"),
    [
        pytest.param("", (), id="empty-command-value"),
        pytest.param("f", (), id="lowercase-command"),
        pytest.param("F,R", (), id="comma-separator"),
        pytest.param("F R", (), id="space-separator"),
        pytest.param("FXR", (), id="valid-prefix"),
        pytest.param("FXR", _OCCUPIED, id="invalid-sequence-with-occupied-start"),
    ],
)
def test_mission_story_005_s2_rejects_sequence(sequence, obstacle, monkeypatch, capsys):
    # GIVEN: Valid syntax but an invalid command value, even at an occupied start.
    args = _POSITION + _ORIENTATION + ("--commands", sequence) + obstacle

    # WHEN: The operator invokes the CLI.
    outcome, stderr = _run_cli(args, monkeypatch, capsys)

    # THEN: The CLI rejects the sequence before checking occupancy or dispatching.
    assert outcome == (2, "", 0, 0), stderr  # nosec B101
    reason = "--commands must be a non-empty string containing only F, L, and R"
    assert reason in stderr  # nosec B101
    assert "Invalid initial position:" not in stderr  # nosec B101
    assert "Traceback" not in stderr  # nosec B101
