from map import Map
from mission_controller import MissionController
from rover import Rover


def test_mission_be_002_2_s1_move_forward_unblocked_advances_position():
    # GIVEN: Rover at (0, 0) facing North; map has no obstacles;
    # Mission Controller is ready to process a move-forward command.
    rover = Rover(x=0, y=0, orientation="N")
    grid_map = Map(obstacles=[])
    controller = MissionController(rover=rover, grid_map=grid_map)

    # WHEN: The Mission Controller processes a move-forward command.
    controller.execute(["F"])

    # THEN: Rover advances one step north to (0, 1); orientation unchanged.
    assert (rover.x, rover.y, rover.orientation) == (0, 1, "N")  # nosec B101


def test_mission_be_002_2_s1_controller_proceeds_to_next_command():
    # GIVEN: Rover at (0, 0) facing North; map has no obstacles;
    # a two-command sequence of consecutive forward moves is provided.
    rover = Rover(x=0, y=0, orientation="N")
    grid_map = Map(obstacles=[])
    controller = MissionController(rover=rover, grid_map=grid_map)

    # WHEN: The Mission Controller processes both forward commands in order.
    controller.execute(["F", "F"])

    # THEN: Rover has advanced two steps north to (0, 2), confirming the
    # controller processed the second command after the first.
    assert (rover.x, rover.y, rover.orientation) == (0, 2, "N")  # nosec B101
