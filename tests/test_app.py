import numpy as np
import pytest
from loguru import logger

from game2048.array import Move, add_random, apply_move, get_valid_moves, init


@pytest.mark.parametrize("bs,ns,bap", [((1, 8), 2, {6: 1})])
def test_init(bs, ns, bap):
    bd = init(bs, ns, bap)
    assert isinstance(bd, np.ndarray)
    assert bd.shape == bs
    locs = np.argwhere(bd != 0.0)
    assert locs.shape[0] == ns
    assert any(k in bd for k in bap.keys())


@pytest.mark.parametrize("bap", [{2: 0.5, 4: 0.5}])
def test_add_random(bd, bap):
    """add until it's full"""
    for i in range(len(bd.ravel()) - (bd != 0).sum()):
        logger.debug(bd)
        add_random(bd, bap)
        assert any(k in bd for k in bap.keys())


# fmt: off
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
            {Move.UP, Move.RIGHT, Move.DOWN, Move.LEFT},
        ), (
            np.array([
                [2, 4, 2],
                [1, 4, 3],
                [2, 1, 4]
            ]),
            {Move.UP, Move.DOWN}
        ),
    ],
)
# fmt: on
def test_get_valid_moves(board, moves):
    assert get_valid_moves(board) == moves


# fmt: off
@pytest.mark.parametrize(
    "board,move,error,expected_result",
    [
        (
            np.array([
                [0, 1, 2],
                [1, 2, 3],
                [2, 3, 4]
            ]),
            Move.DOWN,
            ValueError,
            None,
        ),
        (
            np.array([
                [2, 1, 0],
                [1, 2, 3],
                [2, 3, 4]]),
            Move.LEFT,
            ValueError,
            None,
        ),
        (
            np.array([
                [2, 1, 2],
                [1, 0, 3],
                [2, 3, 4]
            ]),
            Move.DOWN,
            None,
            np.array([
                [2, 0, 2],
                [1, 1, 3],
                [2, 3, 4]
            ]),
        ),
        (
            np.array([
                [2, 4, 2],
                [1, 4, 3],
                [2, 1, 4]
            ]),
            Move.RIGHT,
            ValueError,
            None,
        ),
        (
            np.array([
                [2, 4, 2],
                [1, 4, 3],
                [2, 1, 4]
            ]),
            Move.RIGHT,
            ValueError,
            None,
        ),
    ],
)
# fmt: on
def test_apply_move(board, move, error, expected_result):
    """for expected_result, expected open can be open or not, expect one open
    spot to be filled with a random new node"""
    try:
        result = apply_move(board, move)
    except ValueError as e:
        assert isinstance(
            e, error
        ), "raised wrong error or raised error when unecxpected"
    else:
        assert error is None, "didn't raise expected error"
    olocs = np.argwhere(expected_result == 0)
    difloc = np.argwhere(result != expected_result)
    assert (
        difloc.sum() == 1
    ), "expected only one spot to differ (i.e. where new number added to grid)"
    assert (
        difloc[0] in olocs
    ), "the difference between the expected result is on an already occupied spot"
