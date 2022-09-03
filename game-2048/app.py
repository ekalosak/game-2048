from enum import IntEnum, auto
import numpy as np
from loguru import logger

""" CONSTANTS """
N_START = 2  # number of blocks to start with
BOARD_SHAPE = (4, 4)
BLOCK_ADD_PROBABILITIES = {2: 0.9, 4: 0.1}

class Move(IntEnum):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()

""" FUNCTIONS """
def add_random(vs: dict[int, float], bd: np.ndarray):
    """ add a random value from <vs.keys> with probability <vs.values> to <bd>
    inplace; add to uniformly random empty spot; """
    val = np.random.choice(list(vs.keys()), p=list(vs.values()))
    olocs = np.argwhere(bd == 0.)
    logger.debug(f"n open spaces: {len(olocs)}")
    _loc = olocs[np.random.choice(olocs.shape[0])]
    loc = tuple(_loc)
    logger.debug(
        f"modifying in place <bd> at {loc}: {bd[loc]} -> {val}"
    )
    bd[loc] = val

def apply_move(mv: Move, bd):
    """ apply the move to the board inplace """
    for row in bd:
        for elm in bd:

def init():
    """ create a new board """
    bd = np.zeros(BOARD_SHAPE)
    for _ in range(N_START):
        add_random(BLOCK_ADD_PROBABILITIES, bd)
    return bd

def lose_condition(bd) -> bool:
    """ return true if player lost """
    return no_valid_moves(bd)

def main():
    bd = init()
    print(bd)
    for mv in Move:
        print(repr(mv))
    _mv = int(input("move: "))
    mv = Move(_mv)
    bd = apply_move(mv)
    add_random(BLOCK_ADD_PROBABILITIES, bd)
    lose_condition(bd)

if __name__ == "__main__":
    main()
