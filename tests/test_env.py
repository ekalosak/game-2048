import numpy as np
import pytest

from game2048.env import G2048Env, main, to_numpy


@pytest.fixture
def env(g):
    return G2048Env(g)


def test_env(env):
    assert env


@pytest.mark.slow
def test_main(env):
    env.metadata["render_fps"] = 256
    main()


def test_to_numpy(bd):
    x = to_numpy(bd)
    assert isinstance(x, np.ndarray)
