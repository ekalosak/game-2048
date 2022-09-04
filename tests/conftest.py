import pytest

from game2048.app import init


@pytest.fixture
def bd():
    return init()
