import pytest

from game2048.array import init


@pytest.fixture
def bd():
    return init()
