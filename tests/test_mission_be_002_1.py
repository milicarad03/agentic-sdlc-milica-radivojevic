from unittest.mock import Mock, call

from map import Map
from mission_controller import MissionController
from rover import Rover


def test_mission_be_002_1_s1_dispatches_each_command_in_order():
    # GIVEN: A Rover at (0, 0) facing North on an empty Map.
    rover = Rover(x=0, y=0, orientation="N")
    rover_spy = Mock(wraps=rover)
    controller = MissionController(rover=rover_spy, grid_map=Map())

    # WHEN: The controller executes forward, right, forward.
    controller.execute(["F", "R", "F"])

    # THEN: Each action runs exactly once per command, in order.
    # Candidate-position queries are not dispatched actions.
    actions = [
        action for action in rover_spy.method_calls if action[0] != "candidate_position"
    ]
    assert actions == [  # nosec B101
        call.move_forward(),
        call.rotate_right(),
        call.move_forward(),
    ]
    assert (rover.x, rover.y, rover.orientation) == (1, 1, "E")  # nosec B101
