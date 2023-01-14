import pytest

from game2048.logic import init


@pytest.fixture
def g():
    return init((3, 5))
