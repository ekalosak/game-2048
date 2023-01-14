import networkx as nx
import numpy as np
import pytest
from loguru import logger

from game2048.board import Board


def test_board(g):
    """small test because most logic is in logic.py"""
    bd = Board(g)
    # test properties
    assert isinstance(bd.g, nx.DiGraph)
    assert isinstance(bd.score, float)
    # test state update
    assert not bd.game_over, "game started in end state"
    bd.apply_move("down")
    bd.apply_move("down")
    bd.add_random()
    logger.debug(repr(bd))
    logger.debug(str(bd))
