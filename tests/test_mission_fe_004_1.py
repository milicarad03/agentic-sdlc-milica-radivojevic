from io import StringIO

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
