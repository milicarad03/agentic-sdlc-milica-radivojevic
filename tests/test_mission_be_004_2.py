from map import Map
from mission_controller import MissionController
from rover import Rover


def test_mission_be_004_2_s1_continues_after_blocked_move(monkeypatch):
    # GIVEN: The rover faces a blocked cell to the north and a clear cell to the east.
    rover = Rover(0, 0, "N")
    controller = MissionController(rover, Map({(0, 1)}))
    actions = []
    rotate_right = rover.rotate_right
    move_forward = rover.move_forward

    def record_right_turn():
        actions.append(("R", rover.x, rover.y, rover.orientation))
        rotate_right()

    def record_forward_move():
        actions.append(("F", rover.x, rover.y, rover.orientation))
        move_forward()

    monkeypatch.setattr(rover, "rotate_right", record_right_turn)
    monkeypatch.setattr(rover, "move_forward", record_forward_move)

    # WHEN: The controller processes forward, right, forward.
    final_state = controller.execute("FRF")

    # THEN: Only the blocked move is skipped; the turn and clear move run in order.
    assert actions == [("R", 0, 0, "N"), ("F", 0, 0, "E")]  # nosec B101
    assert final_state == (1, 0, "E")  # nosec B101
