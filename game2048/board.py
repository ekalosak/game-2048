"""
This file implements the game logic and wraps it in a Board class to keep track of state.
"""

import itertools as itt
import sys
from typing import Optional

import networkx as nx
import numpy as np
from loguru import logger


def get_opposite_move(mv):
    opposites = dict(
        up="down",
        down="up",
        right="left",
        left="right",
    )
    return opposites[mv]


class Board:
    def __init__(self, g: nx.Graph):
        self.score = 0.0
        self.prs = {2: 0.5, 4: 0.5}
        for _, _, k in g.edges(data=True):
            assert "kind" in k, "You need to initialize kind attr on graph"
        for _, k in g.nodes(data=True):
            assert "val" in k, "You need to initialize val attr on graph"
            assert "pos" in k, "You need to initialize pos attr on graph"
        g = nx.convert_node_labels_to_integers(g)
        self.g = nx.MultiDiGraph(g)

    def _update_path(self, n, mv: str):
        """look up the <mv> path from <n> and update according to game logic; update <g> inplace"""
        path = self._path_from(n, mv)
        logger.debug(f"path={path}")
        if len(path) == 0:
            raise ValueError(f"no path of kind={mv} at n={n}")
        elif len(path) == 1:  # current node is end of path
            return
        n1 = None
        for n in path[1:]:
            if self.g.nodes[n]["val"] != 0:
                n1 = n
                break
        if n1 is None:
            return
        v = self.g.nodes[n]["val"]  # node at base of path
        v1 = self.g.nodes[n1]["val"]  # next nonempty node
        if v == 0:  # pathbase node is empty
            self.g.nodes[n]["val"] = v1
            self.g.nodes[n1]["val"] = 0
            self._update_path(n, mv)
        elif v == v1:  # pathbase node and next nonempty match
            self.g.nodes[n]["val"] = 2 * v
            self.g.nodes[n1]["val"] = 0
            self.score += 2 * v
            self._update_path(path[1], mv)
        else:  # nodes dont match
            self._update_path(path[1], mv)

    def apply_move(self, mv):
        ends = self._path_ends(mv)
        for n in ends:
            self._update_path(n, mv)
        self._update_labels()

    def add_random(self):
        g = self.g
        prs = self.prs
        val = np.random.choice(list(prs.keys()), p=list(prs.values()))
        n = np.random.choice(list(filter(lambda x: g.nodes[x]["val"] == 0, g.nodes)))
        logger.trace(f"prs={prs}\tval={val}\tn={n}")
        g.nodes[n]["val"] = val
        self._update_labels()

    def has_incoming(self, n, mv: str):
        """true when node <n> has an incoming edge of kind <mv>"""
        for _, _, ed in self.g.in_edges(n, data=True):
            if ed["kind"] == mv:
                return True
        return False

    def has_outgoing(self, n, mv):
        for _, _, ed in self.g.out_edges(n, data=True):
            if ed["kind"] == mv:
                return True
        return False

    def _path_ends(self, mv):
        """get those nodes that are at the end of a path of edges of kind <mv>"""
        ends = []
        for n in self.g:
            if self.has_incoming(n, mv) and not self.has_outgoing(n, mv):
                ends.append(n)
        return ends

    def _path_from(self, n, mv: str):
        """get the <mv> path ending at node <n>"""
        g = self.g
        path = [n]
        logger.trace(f"node={n}\tnodedata={g.nodes[n]}")
        for n0, n1, ek, ed in g.in_edges(n, keys=True, data=True):
            e = n0, n1, ek
            logger.trace(f"\tedge={e}\tedgedata={ed}")
            if ed["kind"] == mv:
                n2 = n0 if n == n1 else n1
                path.extend(self._path_from(n2, mv))
        return path

    def _update_labels(self):
        for _, nd in self.g.nodes(data=True):
            nd["label"] = str(nd["val"])

    @property
    def valid_moves(self) -> list:
        moves = set()
        for ed in self.g.edges:
            moves.add(self.g.edges[ed]["kind"])
        return list(moves)

    @property
    def game_over(self):
        """if no 0s left and no neighbors share values"""
        g = self.g
        for n, nd in g.nodes(data=True):
            if nd["val"] == 0:
                logger.trace(f"game not over\tn={n}\tnd={nd}")
        if any(nd["val"] == 0 for _, nd in g.nodes(data=True)):
            return False
        for n0, nbrsdict in g.adjacency():
            logger.trace(f"n0={n0}\tnbrsdict={nbrsdict}")
            for n1 in nbrsdict:
                logger.trace(f"\tn1={n1}")
                if g.nodes[n0]["val"] == g.nodes[n1]["val"]:
                    logger.trace("not game over, some nodes still have val == 0")
                    return False
        return True
