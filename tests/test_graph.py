import numpy as np
import pytest

from game2048.graph import *


def test_init_and_to_numpy():
    """tests index ordering and initialization properties"""
    init_f = lambda y, x: x + 2 * y
    g = init((2, 2), init_f)
    bd = to_numpy(g)
    for x in range(g.size[0]):
        for y in range(g.size[1]):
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
    update_path(g, (1, 2), "down")
    print("after update")
    print(bd)
    assert g.nodes[(1, 1)]["val"] == 1, "topmost not moved down"
    assert g.nodes[(1, 2)]["val"] == 2, "value not accumulated down"


def test_has_incoming():
    g = init((3, 3))
    print(to_numpy(g))
    for mv in "up,right,down,left".split(","):
        assert has_incoming(
            g, (1, 1), mv
        ), "center of the board should be connected in all directions"
    for mv in "down,left".split(","):
        assert has_incoming(
            g, (0, 0), mv
        ), "bottom left of board should have incoming labeled down left"


def test_has_outgoing():
    g = init((3, 3))
    print(to_numpy(g))
    for mv in "up,right,down,left".split(","):
        assert has_outgoing(
            g, (1, 1), mv
        ), "center of the board should be connected in all directions"
    for mv in "up,right".split(","):
        assert has_outgoing(
            g, (0, 0), mv
        ), "bottom left of board should have outgoing labeled up right"


def test_get_path_ends():
    g = init((3, 3))
    ends = get_path_ends(g, "down")
    expd = [(0, i) for i in range(3)]
    assert set(ends) == set(expd)
    assert len(ends) == len(ends)


@pytest.mark.slow
def test_board():
    bd = Board()
    # test properties
    assert isinstance(bd.g, nx.DiGraph)
    assert isinstance(bd.arr, np.ndarray)
    # TODO test state update
