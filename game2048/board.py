"""
This file implements the game logic and wraps it in a Board class to keep track of state.
"""

import itertools as itt
import sys
from typing import Optional

import networkx as nx
import numpy as np
import nx3d
from loguru import logger

EPS_DEGREES = 5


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
        self.prs = {2: 0.5, 4: 0.5}
        nx3d.utils.init_pos(g)
        g = nx.convert_node_labels_to_integers(g)
        self.g = nx.MultiDiGraph(g)

        # TODO induce path kinds via inner product competition along 6dir
        reverse_edges = []
        for u, v, k in self.edges:
            # which kind of path is u->v?
            if x0 > x1:
                kind = "left"
            elif x0 < x1:
                kind = "right"
            elif y0 > y1:
                kind = "up"
            elif y0 < y1:
                kind = "down"
            else:
                assert 0, "unexpected case"
            n0, n1 = (x0, y0), (x1, y1)
            logger.trace(f"n0={n0}\tn1={n1}\tkind={kind}")
            g.edges[(n0, n1, nk)]["kind"] = kind
            reverse_edges.append((n1, n0, nk + 1, {"kind": get_opposite_move(kind)}))
        g.add_edges_from(reverse_edges)

        for _ in range(n_init):
            add_random(g)
        update_labels(g)
        return g

    def _update_path(self, n, mv: str):
        """look up the <mv> path from <n> and update according to game logic; update <g> inplace"""
        g = self.g
        logger.trace(f"pos={pos}\ttype(pos)={type(pos)}")
        path = self._path_from(n, mv)
        pos = g.nodes[n]["pos"]
        if len(path) == 0:
            raise ValueError(f"no path of kind={mv} at pos={pos}")
        elif len(path) == 1:  # current node is end of path
            return
        n1 = None
        for n in path[1:]:
            if g.nodes[n]["val"] != 0:
                n1 = n
                break
        if n1 is None:
            return
        v = g.nodes[n]["val"]
        n1 = remainder[0]
        v1 = g.nodes[n1]["val"]
        if v == 0:  # current node is empty
            g.nodes[n]["val"] = v1
            g.nodes[n1]["val"] = 0
            self._update_path(n, mv)
        elif v == v1:  # current node and next nonempty match
            g.nodes[n]["val"] = 2 * v
            g.nodes[n1]["val"] = 0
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
        """get the <mv> path ending at <pos>"""
        g = self.g
        path = [n]
        pos = g.nodes[n]["pos"]
        logger.trace(f"pos={pos}\tnode={n}\tnodedata={g.nodes[n]}")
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

    @property
    def score(self):
        return self._score
