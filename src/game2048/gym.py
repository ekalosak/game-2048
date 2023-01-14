import gym
import numpy as np
from gym import spaces

from .board import Board


class E2DGraphEnv(gym.Env):
    """Euclidean 2D environment
    TODO
    - spring layout
    """

    metadata = {"render_modes": ["ansi"], "render_fps": 4}

    def render(self) -> str:
        return str(self.board.arr)

    def step(self) -> str:
        ...

    def reset(self) -> str:
        ...
