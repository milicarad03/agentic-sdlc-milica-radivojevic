class MissionController:
    def __init__(self, rover, grid_map, *, on_blocked=None):
        self._rover = rover
        self._map = grid_map
        self._on_blocked = on_blocked

    def is_initial_position_occupied(self):
        return self._map.is_occupied(self._rover.x, self._rover.y)

    def execute(self, commands):
        """Run commands in order and return the final (x, y, orientation)."""
        for command in commands:
            if command == "F":
                cx, cy = self._rover.candidate_position()
                if not self._map.is_occupied(cx, cy):
                    self._rover.move_forward()
                elif self._on_blocked is not None:
                    self._on_blocked(cx, cy)
            elif command == "L":
                self._rover.rotate_left()
            elif command == "R":
                self._rover.rotate_right()

        return self._rover.x, self._rover.y, self._rover.orientation
