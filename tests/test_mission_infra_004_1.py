import runpy
from pathlib import Path

from mission_controller import MissionController


def test_mission_infra_004_1_s1_runs_obstacle_workflow_locally(monkeypatch):
    # GIVEN: The documented invocation starts North with an obstacle ahead.
    entry_point = Path(__file__).resolve().parents[1] / "mars_rover.py"
    argv = [
        str(entry_point),
        "--position",
        "0",
        "0",
        "--orientation",
        "N",
        "--commands",
        "FRF",
        "--obstacle",
        "0",
        "1",
    ]
    monkeypatch.setattr("sys.argv", argv)
    final_states = []
    execute = MissionController.execute

    def record_final_state(controller, commands):
        state = execute(controller, commands)
        final_states.append(state)
        return state

    monkeypatch.setattr(MissionController, "execute", record_final_state)

    # WHEN: Python runs the application's entry point.
    runpy.run_path(str(entry_point), run_name="__main__")

    # THEN: The real controller skips the blocked move and finishes facing East.
    assert final_states == [(1, 0, "E")]  # nosec B101
