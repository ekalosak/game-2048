import matplotlib as mpl
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import typer
from loguru import logger


def plot_graph(g):
    pos = {p: p for p in g.nodes}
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
        edge_color=["r" if g.edges[ed]["kind"] == "up" else "b" for ed in g.edges],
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
    g = nx.MultiDiGraph()
    for v in range(sz[0]):
        for h in range(sz[1]):
            g.add_node((v, h), val=0)
    for nd in g.nodes:
        if nd[0] < sz[0] - 1:
            nd_ = (nd[0] + 1, nd[1])
            g.add_edge(nd, nd_, kind="up")
        if nd[1] < sz[1] - 1:
            nd_ = (nd[0], nd[1] + 1)
            g.add_edge(nd, nd_, kind="right")
    g.size = sz
    return g


def game_over(g) -> bool:
    """if no 0s left and no neighbors share values"""
    if any(g.nodes[p]["val"] == 0 for p in g.nodes):
        return False
    for ed in g.edges:
        logger.debug(ed)
        raise NotImplementedError


def get_move() -> tuple[int, int]:
    y = int(input("move y: "))
    x = int(input("move x: "))
    return (y, x)


def apply_move(g, mv):
    if mv not in g.nodes:
        raise ValueError(f"invalid move {mv}, board size {g.size}")


def main(plot: bool = False):
    g = init((3, 3))
    if plot:
        plot_graph(g)
        plt.show()
    logger.debug("\n" + str(to_numpy(g)))
    while not game_over(g):
        mv = get_move()
        apply_move(g, mv)


if __name__ == "__main__":
    typer.run(main)
