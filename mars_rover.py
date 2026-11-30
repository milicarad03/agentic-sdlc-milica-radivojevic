import argparse

from map import Map
from mission_controller import MissionController
from rover import Rover


def main():
    parser = argparse.ArgumentParser(description="Run a Mars Rover mission.")
    parser.add_argument(
        "--position", nargs=2, type=int, metavar=("X", "Y"), required=True
    )
    parser.add_argument("--orientation", choices="NESW", metavar="D", required=True)
    parser.add_argument("--commands", metavar="SEQUENCE", required=True)
    parser.add_argument(
        "--obstacle", nargs=2, type=int, metavar=("X", "Y"), action="append"
    )
    args = parser.parse_args()

    x, y = args.position
    rover = Rover(x, y, args.orientation)
    grid_map = Map(tuple(position) for position in args.obstacle or ())
    final_x, final_y, orientation = MissionController(rover, grid_map).execute(
        args.commands
    )
    print(f"Final position: ({final_x}, {final_y}); orientation: {orientation}")


if __name__ == "__main__":
    main()
