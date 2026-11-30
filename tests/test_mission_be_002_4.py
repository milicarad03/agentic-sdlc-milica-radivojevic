from map import Map
from mission_controller import MissionController
from rover import Rover


def test_mission_be_002_4_s1_returns_state_after_complete_sequence():
    # GIVEN: A Rover at (0, 0) facing North, with an obstacle directly ahead.
    rover = Rover(x=0, y=0, orientation="N")
    grid_map = Map(obstacles=[(0, 1)])
    controller = MissionController(rover=rover, grid_map=grid_map)

    # WHEN: The controller processes forward, right, forward.
    final_state = controller.execute(["F", "R", "F"])

    # THEN: The returned state reflects the blocked move, turn, and clear move.
    assert final_state == (1, 0, "E")  # nosec B101
