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
    pos = {p: (p[1], p[0]) for p in g.nodes}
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
        labels={p: f'{p}: {g.nodes[p]["val"]}' for p in g.nodes},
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


def default_initializer(x: int, y: int) -> float:
    return 0


def init(shape=(4, 4), init_f=default_initializer) -> nx.DiGraph:
    """initialize a grid graph with directional arrows.
    nodes are tuples of indices, indexed row-first for 2D Euclidean Boards
    (0, 0) is upper left corner
    """
    g = nx.DiGraph()
    for y in range(shape[0]):
        for x in range(shape[1]):
            v = init_f(y, x)
            g.add_node((y, x), val=v)
    for nd in g.nodes:
        if nd[0] < shape[0] - 1:
            nd_ = (nd[0] + 1, nd[1])
            g.add_edge(nd, nd_, kind="down")
            g.add_edge(nd_, nd, kind="up")
        if nd[1] < shape[1] - 1:
            nd_ = (nd[0], nd[1] + 1)
            g.add_edge(nd, nd_, kind="right")
            g.add_edge(nd_, nd, kind="left")
    return g


def out(g, nd):
    breakpoint()
    a = 1


def game_over(g) -> bool:
    """if no 0s left and no neighbors share values"""
    if any(g.nodes[p]["val"] == 0 for p in g.nodes):
        return False
    for nd in g.nodes:
        for nd_ in out(g, nd):
            if g.nodes[nd]["val"] == g.nodes[nd_]["val"]:
                return True
    return False


def get_move() -> str:
    mvmap = {
        "u": "up",
        "d": "down",
        "l": "left",
        "r": "right",
        "p": "plot",
        "q": "quit",
    }
    istr = ", ".join(f"{v}={k}" for k, v in mvmap.items())
    mv = input(f"{istr}: ")
    if mv not in mvmap.keys():
        logger.info(f"invalid move {mv}")
        mv = get_move()
    return mvmap[mv]


def has_incoming(g, nd, mv):
    """true when <nd> has an incoming edge of kind <mv>"""
    for ed in g.in_edges(nd):
        if g.edges[ed]["kind"] == mv:
            return True
    return False


def has_outgoing(g, nd, mv):
    for ed in g.out_edges(nd):
        if g.edges[ed]["kind"] == mv:
            return True
    return False


def get_path_ends(g, mv):
    """get those nodes that are at the end of a path of edges of kind <mv>"""
    ends = []
    for nd in g.nodes:
        if has_incoming(g, nd, mv) and not has_outgoing(g, nd, mv):
            ends.append(nd)
    return ends


def get_path_from(g, nd, mv):
    """get the <mv> path ending at <nd>"""
    path = [nd]
    for ed in g.in_edges(nd):
        if g.edges[ed]["kind"] == mv:
            path.extend(get_path_from(g, ed[0], mv))
    return path


def update_path(g, nd, mv):
    """look up the <mv> path from <nd> and update according to game logic; update <g> inplace"""
    path = get_path_from(g, nd, mv)
    logger.debug(f"nd={nd}, mv={mv}, path={path}")
    if len(path) == 1:
        return
    if g.nodes[nd]["val"] == 0:
        logger.debug("updating path from empty node")
        for nd_ in path[1:]:
            if g.nodes[nd_]["val"] != 0:
                logger.debug(f"pulling {nd_} {mv} to {nd}")
                g.nodes[nd]["val"] = g.nodes[nd_]["val"]
                g.nodes[nd_]["val"] = 0
                update_path(g, nd_, mv)
    else:
        logger.debug("updating path from occupied node")
        for nd_ in path[1:]:
            if g.nodes[nd_]["val"] != 0:
                logger.debug(f"first nonempty node: {nd_}")
                if g.nodes[nd_]["val"] == g.nodes[nd]["val"]:
                    logger.debug(f"merging {nd_} {mv} to {nd}")
                    print(to_numpy(g))
                    g.nodes[nd_]["val"] = 0
                    g.nodes[nd]["val"] = 2 * g.nodes[nd]["val"]
                    print(to_numpy(g))
                else:
                    logger.debug(f"pulling {nd_} {mv} to {nd}")
                    # TODO modify nd_
                    breakpoint()
                    g.nodes[nd]["val"] = g.nodes[nd_]["val"]
                    g.nodes[nd_]["val"] = 0
                update_path(g, nd_, mv)


def apply_move(g, mv):
    ends = get_path_ends(g, mv)
    for end in ends:
        update_path(g, end, mv)


def get_random_index(bd):
    ix = []
    for sh in bd.shape:
        i = np.random.choice(list(range(sh)))
        ix.append(i)
    return tuple(ix)


def add_random(g):
    bd = to_numpy(g)
    prs = {2: 0.5, 4: 0.5}
    val = np.random.choice(list(prs.keys()))
    ix = get_random_index(bd)


def main(height: int = 4, width: int = 4):
    g = init((height, width))
    while not game_over(g):
        logger.debug("\n" + str(to_numpy(g)))
        mv = get_move()
        logger.debug(f"mv={mv}")
        if mv == "quit":
            raise typer.Exit()
        if mv == "plot":
            logger.debug("opening plot")
            plot_graph(g)
            plt.show()
            plt.close()
            logger.debug("plot closed")
            continue
        apply_move(g, mv)
        add_random(g)


class Board:
    """2d Euclidean grid board"""

    def __init__(self, size=(4, 4)):
        self.size = size
        self.g = init(size)
        add_random(self.g)
        add_random(self.g)

    def __str__(self):
        return f"Board:\n{self.arr}"

    def apply_move(self, mv):
        apply_move(self.g, mv)

    @property
    def arr(self):
        return to_numpy(self.g)


if __name__ == "__main__":
    typer.run(main)
