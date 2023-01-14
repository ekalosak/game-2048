""" Wrap game logic, agent interface, and human interface. """
import pprint
import random
import time

import gymnasium as gym
import numpy as np
from gymnasium import spaces
from loguru import logger

from . import logic
from .board import Board


class G2048Env(gym.Env):
    metadata = {"render_modes": ["ansi"], "render_fps": 4}

    def __init__(self, g, render_mode=None):
        self.score = 0.0
        self.board = Board(g)
        self.observation_space = spaces.Graph(
            node_space=spaces.Discrete(len(self.nodes)),
            edge_space=spaces.Discrete(len(self.edges)),
        )
        self.moves = self.board.valid_moves
        self.action_space = spaces.Discrete(len(self.moves))
        self._action_to_move = {i: mv for i, mv in enumerate(self.moves)}
        self._move_to_action = {mv: i for i, mv in enumerate(self.moves)}
        self.render_mode = render_mode

    def step(self, action) -> tuple[spaces.GraphInstance, float, bool, dict]:
        move = self._action_to_move[action]
        self.board.apply_move(move)
        self.board.add_random()
        if self.board.game_over:
            reward = self.score
        else:
            reward = self.board.score - self.score
            self.score = self.board.score
        if self.render_mode == "ansii":
            print("\nmove {i}:")
            print(str(self.board.arr))
        return self._get_obs(), reward, self.board.game_over, False, self._get_info()

    def reset(self, seed=None):
        super().reset(seed=seed)
        self.score = 0.0
        self.board.reset()
        observation = self._get_obs()
        info = self._get_info()
        return observation, info

    @property
    def g(self):
        return self.board.g

    @property
    def nodes(self):
        return self.g.nodes

    @property
    def edges(self):
        return self.g.edges

    def _get_info(self) -> dict:
        return {"score": self.board.score, "game_over": self.board.game_over}

    def _get_obs(self) -> spaces.GraphInstance:
        nodes = np.array([self.nodes[n]["val"] for n in self.nodes])
        edges = np.array(
            [self._move_to_action[self.edges[e]["kind"]] for e in self.edges]
        )
        edge_links = np.array([(n0, n1) for n0, n1, _ in self.edges])
        return spaces.GraphInstance(nodes, edges, edge_links)


def main(max_moves=100):
    """Play the game in human mode. Eyeball test it."""
    logger.info("START")
    done = False
    sum_reward = 0.0
    g = logic.init((4, 4))
    game = G2048Env(g, render_mode="human")
    try:
        for i in range(max_moves):
            # action = input(f'0, 1, 2, 3')
            action = random.sample(range(4), 1).pop()
            logger.debug(f"action={action}")
            obsv, reward, done, truncated, info = game.step(action)
            sum_reward += reward
            if action is not None:
                logger.info(
                    f"reward={reward}\tsum={sum_reward}\n{pprint.pformat(info)}"
                )
            time.sleep(1.0 / game.metadata["render_fps"])
            if done:
                logger.info(f"Done!\nfinal sum reward: {sum_reward}")
                sum_reward = 0
                obsv, info = game.reset()
                logger.debug(f"initial observation:\n{pprint.pformat(obsv)}")
    finally:
        game.close()
    logger.success("END")


if __name__ == "__main__":
    main()
