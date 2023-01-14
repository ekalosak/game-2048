import pytest

from game2048.board import Board
from game2048.logic import init


@pytest.fixture
def g():
    return init((3, 5))


@pytest.fixture
def bd(g):
    return Board(g)
