class Rover:
    def __init__(self, x, y, orientation):
        self.x = x
        self.y = y
        self.orientation = orientation

    def rotate_left(self):
        left_of = {"N": "W", "W": "S", "S": "E", "E": "N"}
        self.orientation = left_of[self.orientation]

    def rotate_right(self):
        right_of = {"N": "E", "E": "S", "S": "W", "W": "N"}
        self.orientation = right_of[self.orientation]

    def candidate_position(self):
        """Return the (x, y) position one step ahead without moving."""
        moves = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}
        dx, dy = moves[self.orientation]
        return self.x + dx, self.y + dy

    def move_forward(self):
        """Advance one step in the current orientation."""
        self.x, self.y = self.candidate_position()
