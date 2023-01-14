import pytest

from game2048.env import G2048Env, main


@pytest.fixture
def env(g):
    return G2048Env(g)


def test_env(env):
    assert env


@pytest.mark.slow
def test_main(env):
    env.metadata["render_fps"] = 128
    main()
