from rover import Rover


def test_mission_be_002_3_s1_left_turn_north_to_west_keeps_position():
    # GIVEN: Rover is at position (2, 3), facing North.
    rover = Rover(x=2, y=3, orientation="N")

    # WHEN: Rover rotates 90 degrees to the left.
    rover.rotate_left()

    # THEN: Rover faces West and its position remains unchanged.
    assert (rover.x, rover.y, rover.orientation) == (2, 3, "W")  # nosec B101


def test_mission_be_002_3_s1_left_turn_east_to_north_keeps_position():
    # GIVEN: Rover is at position (2, 3), facing East.
    rover = Rover(x=2, y=3, orientation="E")

    # WHEN: Rover rotates 90 degrees to the left.
    rover.rotate_left()

    # THEN: Rover faces North and its position remains unchanged.
    assert (rover.x, rover.y, rover.orientation) == (2, 3, "N")  # nosec B101


def test_mission_be_002_3_s2_right_turn_north_to_east_keeps_position():
    # GIVEN: Rover is at position (2, 3), facing North.
    rover = Rover(x=2, y=3, orientation="N")

    # WHEN: Rover rotates 90 degrees to the right.
    rover.rotate_right()

    # THEN: Rover faces East and its position remains unchanged.
    assert (rover.x, rover.y, rover.orientation) == (2, 3, "E")  # nosec B101


def test_mission_be_002_3_s2_right_turn_east_to_south_keeps_position():
    # GIVEN: Rover is at position (2, 3), facing East.
    rover = Rover(x=2, y=3, orientation="E")

    # WHEN: Rover rotates 90 degrees to the right.
    rover.rotate_right()

    # THEN: Rover faces South and its position remains unchanged.
    assert (rover.x, rover.y, rover.orientation) == (2, 3, "S")  # nosec B101
