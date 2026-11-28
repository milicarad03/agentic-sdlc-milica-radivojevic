class Rover:
    def __init__(self, x, y, orientation):
        self.x = x
        self.y = y
        self.orientation = orientation

    def rotate_left(self):
        self.orientation = "W"

    def rotate_right(self):
        self.orientation = "E"
