class Map:
    def __init__(self, obstacles=None):
        self._obstacles = set(obstacles) if obstacles else set()

    def is_occupied(self, x, y):
        """Return True if (x, y) contains an obstacle."""
        return (x, y) in self._obstacles
