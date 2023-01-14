"""
This source implements the Board class.
The Board is used to
    - keep track of Config
        - GraphConstructor[A] takes Config[A]
    - application of high level game logic
    - and state
Not all boards implement ascii out or numpy out.
    - no graph -> numpy yet (could concat A and X)
    - to ascii is easy if ^ is provided
"""

from pydantic import BaseModel

from game2048.logic import *


class Board:
    """2d Euclidean grid board"""

    def __init__(self, size=(4, 4)):
        self.size = size
        self.g = init(size)
        add_random(self.g)
        add_random(self.g)

    def __str__(self):
        return f"Board:\n{self.arr}"

    def apply_move(self, mv):
        apply_move(self.g, mv)

    def add_random(self):
        add_random(self.g)

    @property
    def game_over(self):
        return game_over(self.g)

    @property
    def arr(self):
        return to_numpy(self.g)

    @property
    def score(self):
        return self.arr.sum()
