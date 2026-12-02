from unittest.mock import Mock

import pytest

from map import Map
from mission_controller import MissionController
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


@pytest.mark.parametrize(
    ("heading", "command", "expected_heading"),
    [
        pytest.param("W", "L", "S", id="mission_be_002_3_s1_left_from_west"),
        pytest.param("S", "R", "W", id="mission_be_002_3_s2_right_from_south"),
    ],
)
def test_mission_be_002_3_s1_s2_turn_keeps_position_without_map_query(
    heading, command, expected_heading
):
    # GIVEN: The rover starts at (2, 3) and Map queries are observable.
    rover = Rover(2, 3, heading)
    grid_map = Mock(spec=Map)
    controller = MissionController(rover, grid_map)

    # WHEN: The controller processes a single turn command.
    controller.execute(command)

    # THEN: The rover only changes heading, and the controller never queries the Map.
    assert (rover.x, rover.y, rover.orientation) == (
        2,
        3,
        expected_heading,
    )  # nosec B101
    grid_map.is_occupied.assert_not_called()
