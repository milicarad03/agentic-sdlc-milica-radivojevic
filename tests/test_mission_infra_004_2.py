from map import Map
from mission_controller import MissionController
from rover import Rover


def test_mission_infra_004_2_s1_occupancy_queries_preserve_obstacles(monkeypatch):
    # GIVEN: The rover faces an obstacle, with a clear cell to its east.
    obstacles = {(0, 1), (2, 2)}
    grid_map = Map(obstacles)
    controller = MissionController(Rover(0, 0, "N"), grid_map)
    queries = []
    is_occupied = grid_map.is_occupied

    def record_occupancy(x, y):
        occupied = is_occupied(x, y)
        queries.append(((x, y), occupied))
        return occupied

    monkeypatch.setattr(grid_map, "is_occupied", record_occupancy)

    # WHEN: The controller runs FRF and queries the map before each forward move.
    controller.execute("FRF")

    # THEN: The map reports both cells correctly without altering its stored data.
    assert queries == [((0, 1), True), ((1, 0), False)]  # nosec B101
    assert grid_map._obstacles == {(0, 1), (2, 2)}  # nosec B101
