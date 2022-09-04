import pytest
import numpy as np
from loguru import logger

from game2048.app import *

@pytest.mark.parametrize("bs,ns,bap", [((1, 8), 2, {6: 1})])
def test_init(bs, ns, bap):
    bd = init(bs, ns, bap)
    assert isinstance(bd, np.ndarray)
    assert bd.shape == bs
    locs = np.argwhere(bd != 0.)
    assert locs.shape[0] == ns
    assert any(k in bd for k in bap.keys())


@pytest.mark.parametrize("bap", [{2:0.5, 4:0.5}])
def test_add_random(bd, bap):
    """ add until it's full """
    for i in range(len(bd.ravel()) - (bd != 0).sum()):
        logger.debug(bd)
        add_random(bd, bap)
        assert any(k in bd for k in bap.keys())


@pytest.mark.parametrize(
    "board,moves",
    [
        (
            np.array([
                [0, 1, 2],
                [1, 2, 3],
                [2, 3, 4]
            ]),
            {Move.UP, Move.LEFT}
        ), (
            np.array([
                [2, 1, 0],
                [1, 2, 3],
                [2, 3, 4]
            ]),
            {Move.UP, Move.RIGHT}
        ), (
            np.array([
                [2, 1, 2],
                [1, 0, 3],
                [2, 3, 4]
            ]),
            {Move.UP, Move.RIGHT, Move.DOWN, Move.LEFT}
        ), (
            np.array([
                [2, 4, 2],
                [1, 4, 3],
                [2, 1, 4]
            ]),
            {Move.UP, Move.DOWN}
        )
    ],
)
def test_get_valid_moves(board, moves):
    assert get_valid_moves(board) == moves

def test_apply_move(bd):
    ...
