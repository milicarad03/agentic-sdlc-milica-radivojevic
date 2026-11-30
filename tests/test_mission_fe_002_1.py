from mars_rover import main


def test_mission_fe_002_1_s1_prints_final_rover_state(monkeypatch, capsys):
    # GIVEN: The documented mission starts North with an obstacle ahead.
    command = (
        "mars_rover.py --position 0 0 --orientation N --commands FRF --obstacle 0 1"
    )
    monkeypatch.setattr("sys.argv", command.split())

    # WHEN: The CLI completes the mission.
    main()

    # THEN: Standard output shows the rover's actual final position and orientation.
    expected = "Final position: (1, 0); orientation: E\n"
    assert capsys.readouterr().out == expected  # nosec B101
