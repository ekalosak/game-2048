import pytest

from game2048.graph import init


@pytest.fixture
def g():
    return init((3, 5))
