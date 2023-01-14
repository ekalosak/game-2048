import networkx as nx
import numpy as np
import pytest
from loguru import logger

from game2048.board import Board


def test_board():
    """small test because most logic is in logic.py"""
    bd = Board()
    # test properties
    assert isinstance(bd.g, nx.DiGraph)
    assert isinstance(bd.arr, np.ndarray)
    assert isinstance(bd.score, float)
    # test state update
    assert not bd.game_over, "game started in end state"
    bd.apply_move("down")
    bd.apply_move("down")
    bd.add_random()
    logger.debug(f"\n{bd.arr}")
