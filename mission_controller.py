class MissionController:
    def __init__(self, rover, grid_map):
        self._rover = rover
        self._map = grid_map

    def execute(self, commands):
        """Process each command in submission order."""
        for command in commands:
            if command == "F":
                cx, cy = self._rover.candidate_position()
                if not self._map.is_occupied(cx, cy):
                    self._rover.move_forward()
            elif command == "L":
                self._rover.rotate_left()
            elif command == "R":
                self._rover.rotate_right()
