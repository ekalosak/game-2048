import networkx as nx
import numpy as np
import pytest

from game2048.graph import (
    Board,
    add_random,
    apply_move,
    game_over,
    get_path_ends,
    has_incoming,
    has_outgoing,
    init,
    to_numpy,
    update_path,
)


def test_init_and_to_numpy():
    """tests index ordering and initialization properties"""

    def init_f(y, x):
        return x + 2 * y

    g = init((2, 2), init_f)
    bd = to_numpy(g)
    for x in range(bd.shape[0]):
        for y in range(bd.shape[1]):
            assert g.nodes[(y, x)]["val"] == init_f(
                y, x
            ), "init failed to apply init_f over positions"
            assert bd[(y, x)] == init_f(y, x), "to_numpy didn't reproduce node mapping"


def test_update_path():
    def init_f(y, x):
        return 1 if x == 1 else 0

    g = init((3, 3), init_f)
    bd = to_numpy(g)
    for i in range(3):
        assert bd[(i, 1)] == 1

    print("before update")
    print(bd)
    update_path(g, (2, 1), "down")
    print("after update")
    print(bd)
    assert g.nodes[(1, 1)]["val"] == 1, "topmost not moved down"
    assert g.nodes[(2, 1)]["val"] == 2, "value not accumulated down"


def test_has_incoming():
    g = init((3, 3))
    for mv in "up,right,down,left".split(","):
        assert has_incoming(
            g, (1, 1), mv
        ), "center of the board should be connected in all directions"
    for mv in "up,left".split(","):
        assert has_incoming(
            g, (0, 0), mv
        ), "bottom left of board should have incoming labeled down left"


def test_has_outgoing():
    g = init((3, 3))
    for mv in "up,right,down,left".split(","):
        assert has_outgoing(
            g, (1, 1), mv
        ), "center of the board should be connected in all directions"
    for mv in "down,right".split(","):
        assert has_outgoing(
            g, (0, 0), mv
        ), "bottom left of board should have outgoing labeled up right"


def test_get_path_ends():
    g = init((3, 3))
    ends = get_path_ends(g, "down")
    expd = [(2, 0), (2, 1), (2, 2)]
    assert set(ends) == set(expd)
    assert len(ends) == len(ends)


def test_game_over():
    g = init((3, 3))
    assert not game_over(g)
    g = init((3, 3), lambda y, x: x + y + 1)
    assert game_over(g)


def test_apply_move_horiz_down():
    """check that a horiz row of 1s is moved down to the bottom row"""
    g = init((3, 3), lambda y, x: 1 if y == 0 else 0)
    for pos in [(0, 0), (0, 1), (0, 2)]:
        assert g.nodes[pos]["val"] == 1, "test error in intialization"
    for pos in [(2, 0), (2, 1), (2, 2)]:
        assert g.nodes[pos]["val"] == 0, "test error in intialization"
    apply_move(g, "down")
    for pos in [(0, 0), (0, 1), (0, 2)]:
        assert g.nodes[pos]["val"] == 0, "center row of 1s wasn't replaced with 0s"
    for pos in [(2, 0), (2, 1), (2, 2)]:
        assert g.nodes[pos]["val"] == 1, "bottom row of 0s wasn't replaced with 1s"


def test_apply_move_vert_down():
    """check that a vert column of 1s is aggregated down"""
    g = init((3, 3), lambda y, x: 1 if x == 0 else 0)
    for pos in [(0, 0), (1, 0), (2, 0)]:
        assert g.nodes[pos]["val"] == 1, "test error in intialization"
    apply_move(g, "down")
    assert g.nodes[(0, 0)]["val"] == 0, "top spot not vacated"
    assert g.nodes[(1, 0)]["val"] == 1, "top element not moved to center spot"
    assert (
        g.nodes[(2, 0)]["val"] == 2
    ), "middle and bottom elements not merged in bottom spot"


def test_add_random():
    g = init((3, 3))
    bd = to_numpy(g)
    assert (bd == 0).all(), "test error in initialization"
    add_random(g)
    bd = to_numpy(g)
    assert 2 in bd or 4 in bd, "didn't add expected element"
    assert (bd != 0).sum() == 1, "added more than one piece to board"


@pytest.mark.slow
def test_board():
    bd = Board()
    # test properties
    assert isinstance(bd.g, nx.DiGraph)
    assert isinstance(bd.arr, np.ndarray)
    # TODO test state update
