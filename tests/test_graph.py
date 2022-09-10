import networkx as nx
import numpy as np
import pytest
from loguru import logger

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
    g = init((3, 3), lambda y, x: 1 if x == 1 else 0)
    bd = to_numpy(g)
    assert (bd[:, 1] == 1).all(), "test configuration error"
    update_path(g, (2, 1), "down")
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


def test_add_random():
    g = init((3, 3))
    bd = to_numpy(g)
    assert (bd == 0).all(), "test error in initialization"
    add_random(g)
    bd = to_numpy(g)
    assert 2 in bd or 4 in bd, "didn't add expected element"
    assert (bd != 0).sum() == 1, "added more than one piece to board"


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


def shorthand(sh: str) -> np.ndarray:
    rows = [a.strip() for a in sh.split("\n") if a.strip().isnumeric()]
    assert all([len(row) == len(rows[0]) for row in rows]), "rows have different sizes"
    shape = (len(rows), len(rows[0]))
    x = np.empty(shape)
    for i, row in enumerate(rows):
        assert isinstance(row, str)
        x[i, :] = [int(c) for c in row]
    return x


# fmt: off
@pytest.mark.parametrize('str0,str1,mv', [
    (
        """
        012
        000
        111
        """,
        """
        000
        002
        121
        """,
        'down'
    ), (
        """
        1101
        1010
        1011
        0100
        """,
        """
        2100
        2000
        2100
        1000
        """,
        'left'
    ), (
        """
        0000
        0004
        0004
        0122
        """,
        """
        0000
        0000
        0008
        0122
        """,
        'down'
    ), (
        """
        0000
        0004
        0004
        0122
        """,
        """
        0018
        0004
        0000
        0000
        """,
        'down,right,up'
    )
])
# fmt: on
def test_apply_move_complex_board(str0, str1, mv):
    bd0i = shorthand(str0)
    bd1i = shorthand(str1)
    assert bd0i.shape == bd1i.shape, "test misconfiguration"

    g = init(bd0i.shape, lambda y, x: bd0i[(y, x)])
    bd0o = to_numpy(g)
    assert (bd0i == bd0o).all(), "bug in init or to_numpy"
    for i, m in enumerate(mv.split(",")):
        logger.debug(f"applying {i}:{m} from {mv}")
        apply_move(g, m)
        bd1o = to_numpy(g)
        logger.debug(f"\n{bd1o}")
    assert bd0o.shape == bd1o.shape
    assert (bd1i == bd1o).all(), "board after move does not match expected result"
    logger.info(
        "\n".join(
            [
                f"\ninput before:\n{bd0i}",
                f"input after:\n{bd1i}",
                f"output before:\n{bd0i}",
                f"input after:\n{bd1i}",
            ]
        )
    )


def test_board():
    bd = Board()
    # test properties
    assert isinstance(bd.g, nx.DiGraph)
    assert isinstance(bd.arr, np.ndarray)
    # TODO test state update
