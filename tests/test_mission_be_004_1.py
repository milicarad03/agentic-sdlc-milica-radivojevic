from unittest.mock import Mock

import pytest

from map import Map
from mission_controller import MissionController
from rover import Rover


@pytest.mark.parametrize(
    ("start", "target"),
    [
        pytest.param((3, 4, "E"), (4, 4), id="east"),
        pytest.param((3, 4, "N"), (3, 5), id="mission_story_004_s1_north"),
    ],
)
def test_mission_be_004_1_s1_occupied_target_blocks_move(monkeypatch, start, target):
    # GIVEN: The rover starts away from the boundary with an obstacle one cell ahead.
    rover = Rover(*start)
    grid_map = Map({target})
    controller = MissionController(rover, grid_map)
    observations = []
    candidate_position = rover.candidate_position
    is_occupied = grid_map.is_occupied
    move_forward = Mock(wraps=rover.move_forward)

    def record_candidate():
        candidate = candidate_position()
        state = (rover.x, rover.y, rover.orientation)
        observations.append(("candidate", candidate, state))
        return candidate

    def record_occupancy(x, y):
        occupied = is_occupied(x, y)
        observations.append(("occupancy", (x, y), occupied))
        return occupied

    monkeypatch.setattr(rover, "candidate_position", record_candidate)
    monkeypatch.setattr(grid_map, "is_occupied", record_occupancy)
    monkeypatch.setattr(rover, "move_forward", move_forward)

    # WHEN: The controller processes a single forward command.
    controller.execute("F")

    # THEN: The calculation preserves state, and the occupied target blocks movement.
    assert observations == [  # nosec B101
        ("candidate", target, start),
        ("occupancy", target, True),
    ]
    move_forward.assert_not_called()
    assert (rover.x, rover.y, rover.orientation) == start  # nosec B101
