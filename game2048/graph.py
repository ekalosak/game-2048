from dataclasses import dataclass

import matplotlib as mpl
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import typer
from loguru import logger


def get_edge_color(g, ed):
    kind = g.edges[ed]["kind"]
    colors = {"up": "r", "down": "b", "left": "g", "right": "orange"}
    return colors[kind]


def plot_graph(g):
    pos = {p: (p[1], g.size[0] - p[0]) for p in g.nodes}
    cmap = mpl.cm.get_cmap("terrain_r")
    norm = plt.Normalize(0, 4096)
    fig, ax = plt.subplots(1)
    nx.draw_networkx_nodes(
        g,
        pos=pos,
        ax=ax,
        cmap=cmap,
        node_color=[g.nodes[nd]["val"] for nd in g.nodes],
        vmax=4096,
        vmin=0,
    )
    nx.draw_networkx_labels(
        g,
        pos=pos,
        labels={p: g.nodes[p]["val"] for p in g.nodes},
    )
    nx.draw_networkx_edges(
        g,
        pos=pos,
        edge_color=[get_edge_color(g, ed) for ed in g.edges],
        connectionstyle="arc3,rad=0.2",
    )
    # nx.draw_networkx_edge_labels for MultiDiGraph not supported; colors are enough for now
    fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap))


def to_numpy(g):
    """only works for 2d grid"""
    h, w = [max(map(lambda x: x[i] + 1, g.nodes)) for i in [0, 1]]
    bd = np.zeros((h, w))
    for p in g.nodes:
        bd[p] = g.nodes[p]["val"]
    return bd


def init(sz=(4, 4)) -> nx.MultiDiGraph:
    """initialize a grid graph with directional arrows"""
    logger.debug(f"sz={sz}")
    w, h = sz
    g = nx.MultiDiGraph()
    for x in range(w):
        for y in range(h):
            g.add_node((x, y), val=x + y * 2)
            # g.add_node((v, h), val=0)
    for nd in g.nodes:
        x, y = nd
        if x < w - 1:
            nd_ = (x + 1, y)
            g.add_edge(nd, nd_, kind="up")
            g.add_edge(nd_, nd, kind="down")
        if y < h - 1:
            nd_ = (x, y + 1)
            g.add_edge(nd, nd_, kind="right")
            g.add_edge(nd_, nd, kind="left")
    g.size = sz
    return g


def game_over(g) -> bool:
    """if no 0s left and no neighbors share values"""
    if any(g.nodes[p]["val"] == 0 for p in g.nodes):
        return False
    for ed in g.edges:
        logger.debug(ed)
        raise NotImplementedError


def get_move() -> str:
    mv = input("up=u, down=d, left=l, right=r, plot=p, quit=q: ")
    if mv == "q":
        raise typer.Exit()
    if mv not in ["u", "d", "l", "r", "p"]:
        logger.info(f"invalid move {mv}")
        mv = get_move()
    return mv


def get_ends(g, mv):
    breakpoint()
    a = 1


def apply_move(g, mv):
    """
    ends <- get ends of paths
    look back up path from end
    pull down next nonzero node
    if mergable merge and note that with update
    """
    ends = get_ends(paths, mv)
    for end in ends:
        und = get_next_upstream(g, end)
        if und is None:
            logger.debug(f"no upstream from {end}")
            continue
        if g.nodes[end]["val"] == 0:
            g.update([()])


def add_random(g):
    raise NotImplementedError


def main(height: int = 4, width: int = 4):
    g = init((height, width))
    while not game_over(g):
        logger.debug("\n" + str(to_numpy(g)))
        mv = get_move()
        if mv == "p":
            logger.debug("opening plot")
            plot_graph(g)
            plt.show()
            plt.close()
            logger.debug("plot closed")
            continue
        apply_move(g, mv)
        add_random(g)


if __name__ == "__main__":
    typer.run(main)
