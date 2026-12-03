import argparse
import re
import sys

from map import Map
from mission_controller import MissionController
from rover import Rover


def _report_blocked_move(x, y):
    print(f"Blocked movement: obstacle at ({x}, {y})", file=sys.stderr, flush=True)


def main():
    parser = argparse.ArgumentParser(
        description="Run a Mars Rover mission.", allow_abbrev=False
    )
    parser.add_argument(
        "--position", nargs=2, type=int, metavar=("X", "Y"), required=True
    )
    parser.add_argument(
        "--orientation", choices=tuple("NESW"), metavar="D", required=True
    )
    parser.add_argument("--commands", metavar="SEQUENCE", required=True)
    parser.add_argument(
        "--obstacle", nargs=2, type=int, metavar=("X", "Y"), action="append"
    )
    args = parser.parse_args()

    if not re.fullmatch(r"[FLR]+", args.commands):
        parser.error(
            "--commands must be a non-empty string containing only F, L, and R"
        )

    x, y = args.position
    rover = Rover(x, y, args.orientation)
    grid_map = Map(tuple(position) for position in args.obstacle or ())
    controller = MissionController(rover, grid_map, on_blocked=_report_blocked_move)
    if controller.is_initial_position_occupied():
        print(f"Invalid initial position: obstacle at ({x}, {y})", file=sys.stderr)
        raise SystemExit(1)

    final_x, final_y, orientation = controller.execute(args.commands)
    print(f"Final position: ({final_x}, {final_y}); orientation: {orientation}")


if __name__ == "__main__":
    main()
