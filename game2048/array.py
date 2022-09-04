from enum import IntEnum, auto

import numpy as np
from loguru import logger

N_START = 2  # number of blocks to start with
BOARD_SHAPE = (4, 4)
BLOCK_ADD_PROBABILITIES = {2: 0.9, 4: 0.1}


class Move(IntEnum):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()


def add_random(bd: np.ndarray, vs: dict[int, float]):
    """add a random value from <vs.keys> with probability <vs.values> to <bd>
    inplace; add to uniformly random empty spot;"""
    val = np.random.choice(list(vs.keys()), p=list(vs.values()))
    olocs = np.argwhere(bd == 0.0)
    logger.debug(f"n open spaces: {len(olocs)}")
    _loc = olocs[np.random.choice(olocs.shape[0])]
    loc = tuple(_loc)
    logger.debug(f"modifying in place <bd> at {loc}: {bd[loc]} -> {val}")
    bd[loc] = val


def get_valid_moves(bd) -> set[Move]:
    """valid moves are:
    - if there's any empty spot
    - if any neighbors are identical
    """
    # first empty spots
    olocs = np.argwhere(bd == 0.0)
    for loc in olocs:
        breakpoint()
    raise NotImplementedError
    return set()


def apply_move(mv: Move, bd):
    """apply the move to the board inplace"""
    if mv not in get_valid_moves(bd):
        raise ValueError(f"invalid move {mv} on board {bd}")


def game_over(bd) -> bool:
    ...


def init(bs=BOARD_SHAPE, ns=N_START, bap=BLOCK_ADD_PROBABILITIES):
    """create a new board"""
    bd = np.zeros(bs)
    for _ in range(ns):
        add_random(bd, bap)
    return bd


def main():
    bd = init()
    while not game_over(bd):
        print("\nScore: {bd.sum()}")
        print("\nBoard:")
        print(bd)
        vmvs = get_valid_moves(bd)
        print("\nValid moves:")
        for mv in vmvs:
            print(repr(mv))
        _mv = int(input("move: "))
        mv = Move(_mv)
        apply_move(mv, bd)
        add_random(BLOCK_ADD_PROBABILITIES, bd)
    print(f"Game over! Final score: {bd.sum()}")


if __name__ == "__main__":
    main()
