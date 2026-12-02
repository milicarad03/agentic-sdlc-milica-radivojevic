import runpy
from io import StringIO
from pathlib import Path

from mars_rover import main
from rover import Rover


def test_mission_fe_004_1_s1_flushes_block_before_turn(monkeypatch, capsys):
    # GIVEN: The CLI starts North with an obstacle ahead and a clear cell east.
    command = (
        "mars_rover.py --position 0 0 --orientation N --commands FRF --obstacle 0 1"
    )
    monkeypatch.setattr("sys.argv", command.split())
    stderr = StringIO()
    flushed = ""
    at_turn = []
    rotate_right = Rover.rotate_right

    def record_flush():
        nonlocal flushed
        flushed = stderr.getvalue()

    def record_right_turn(rover):
        at_turn.append((stderr.getvalue(), flushed))
        rotate_right(rover)

    monkeypatch.setattr(stderr, "flush", record_flush)
    monkeypatch.setattr("sys.stderr", stderr)
    monkeypatch.setattr(Rover, "rotate_right", record_right_turn)

    # WHEN: The operator runs the FRF mission.
    main()

    # THEN: The only diagnostic is already written and flushed when the turn starts.
    expected = "Blocked movement: obstacle at (0, 1)\n"
    assert at_turn == [(expected, expected)]  # nosec B101
    assert stderr.getvalue() == expected  # nosec B101
    final_output = "Final position: (1, 0); orientation: E\n"
    assert capsys.readouterr().out == final_output  # nosec B101


def test_mission_fe_004_1_s2_flushes_each_block_in_order(monkeypatch):
    # GIVEN: The rover can go east once, but is blocked to the north and farther east.
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    stdout = StringIO()
    stderr = StringIO()
    flushes = []
    before_command = []

    class ObservedCommands(str):
        def __iter__(self):
            for command in super().__iter__():
                before_command.append(flushes[-1][0] if flushes else "")
                yield command

    def record_flush():
        flushes.append((stderr.getvalue(), stdout.getvalue()))

    args = "--position 0 0 --orientation N --obstacle 0 1 --obstacle 2 0"
    argv = [str(entry_point), *args.split(), "--commands", ObservedCommands("FFRFF")]
    monkeypatch.setattr("sys.argv", argv)
    monkeypatch.setattr("sys.stdout", stdout)
    monkeypatch.setattr("sys.stderr", stderr)
    monkeypatch.setattr(stderr, "flush", record_flush)

    # WHEN: The CLI entry point runs the full mission and returns normally.
    runpy.run_path(str(entry_point), run_name="__main__")

    # THEN: Each diagnostic is flushed before the next command or final output.
    north = "Blocked movement: obstacle at (0, 1)\n"
    east = "Blocked movement: obstacle at (2, 0)\n"
    expected = north * 2 + east
    assert before_command == ["", north, north * 2, north * 2, north * 2]  # nosec B101
    assert (expected, "") in flushes  # nosec B101
    assert stderr.getvalue() == expected  # nosec B101
    final_output = "Final position: (1, 0); orientation: E\n"
    assert stdout.getvalue() == final_output  # nosec B101
