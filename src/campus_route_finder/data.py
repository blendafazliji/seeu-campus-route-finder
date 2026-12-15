"""Loading and checking the campus data (data/nodes.csv + data/edges.csv)."""
import math
import os
from dataclasses import dataclass, field

import pandas as pd

WALK_SPEED_M_PER_MIN = 80
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(ROOT_DIR, "data")
ORIGIN_ID = "J01"   # Main entrance: (0, 0) for the x/y coordinates in metres


@dataclass
class CampusGraph:
    """The campus as an undirected weighted graph.

    adj      {id: [(neighbour id, metres), ...]} in the order of edges.csv
    names    {id: name}            types  {id: building / junction / parking}
    xy       {id: (metres east, metres north) of the Main entrance}
    latlon   {id: (latitude, longitude)} from Google Maps
    skipped  [(from, to, reason)]  walkways rejected by the data checks
    raised   [(from, to, measured, used)]  walkways raised to the straight line (consistent=True only)
    """
    adj: dict
    names: dict
    types: dict
    xy: dict
    skipped: list = field(default_factory=list)
    raised: list = field(default_factory=list)
    latlon: dict = field(default_factory=dict)

    # ----- basic facts -----
    def __contains__(self, node):
        return node in self.adj

    @property
    def nodes(self):
        return list(self.adj)

    def edges(self):
        """Every walkway once: (a, b, metres)."""
        seen = set()
        for a, nbs in self.adj.items():
            for b, w in nbs:
                if (b, a) not in seen:
                    seen.add((a, b))
                    yield a, b, w

    def weight(self, a, b):
        for nb, w in self.adj[a]:
            if nb == b:
                return w
        raise KeyError(f"no walkway {a} - {b}")

    def path_length(self, path):
        return sum(self.weight(a, b) for a, b in zip(path, path[1:]))

    # ----- geometry -----
    def straight_line(self, a, b):
        """Straight-line distance in metres between two locations (A* estimate)."""
        return math.dist(self.xy[a], self.xy[b])

    def heuristic(self, goal):
        """h(n) for A*: straight-line metres from n to the goal."""
        return lambda n: self.straight_line(n, goal)

    # ----- connectivity -----
    def reachable(self, start):
        seen, stack = {start}, [start]
        while stack:
            for nb, _ in self.adj[stack.pop()]:
                if nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        return seen

    def has_path(self, a, b):
        return b in self.reachable(a)

    def connected_groups(self):
        left, groups = set(self.adj), 0
        while left:
            left -= self.reachable(next(iter(left)))
            groups += 1
        return groups

    def restricted(self, closed=(), avoid=()):
        """Copy of the graph without the closed walkways and without walkways that touch
        the avoided places (the places stay, so they can still be start or destination)."""
        closed = {frozenset(e) for e in closed}
        avoid = set(avoid)
        adj = {n: [(nb, w) for nb, w in nbs
                   if frozenset((n, nb)) not in closed and n not in avoid and nb not in avoid]
               for n, nbs in self.adj.items()}
        return CampusGraph(adj=adj, names=self.names, types=self.types, xy=self.xy,
                           skipped=self.skipped, raised=self.raised, latlon=self.latlon)

    def to_networkx(self):
        """NetworkX copy of the graph – only used for drawing."""
        import networkx as nx
        G = nx.Graph()
        for n in self.adj:
            G.add_node(n, name=self.names[n], type=self.types[n])
        for a, b, w in self.edges():
            G.add_edge(a, b, weight=w)
        return G


def _resolve(path_or_name, default):
    """Accept a full path or a plain file name inside data/."""
    p = path_or_name or default
    return p if os.path.exists(p) else os.path.join(DATA_DIR, p)


def to_xy(nodes):
    lat0, lon0 = nodes.loc[nodes["id"] == ORIGIN_ID, ["lat", "lon"]].iloc[0]
    return {r.id: ((r.lon - lon0) * math.cos(math.radians(lat0)) * 111320,
                   (r.lat - lat0) * 110540) for r in nodes.itertuples()}


def build_graph(nodes, edges, consistent=False):
    """Build the graph and apply the data checks.

    A walkway is skipped if a location ID is unknown, the distance is missing, zero or
    negative, the walkway is blocked, or it is a duplicate (the first one is kept, in
    either direction). With consistent=True, a walkway shorter than the straight line
    between its two points is raised to that distance (rounded up).
    """
    ids = list(nodes["id"])
    adj = {n: [] for n in ids}
    xy = to_xy(nodes)
    skipped, raised = [], []
    for r in edges.itertuples(index=False):
        a, b, d, blocked = r[0], r[1], r[2], r[3]
        if a not in adj or b not in adj:
            skipped.append((a, b, "unknown location ID"))
            continue
        if pd.isna(d):
            skipped.append((a, b, "missing distance"))
            continue
        d = float(d)
        if d <= 0:
            skipped.append((a, b, "zero or negative distance"))
            continue
        if str(blocked).strip().lower() == "true":
            skipped.append((a, b, "blocked"))
            continue
        if a == b:
            skipped.append((a, b, "walkway from a location to itself"))
            continue
        if any(nb == b for nb, _ in adj[a]):
            skipped.append((a, b, "duplicate walkway"))
            continue
        if consistent:
            s = math.dist(xy[a], xy[b])
            if d < s:
                raised.append((a, b, d, math.ceil(s)))
                d = float(math.ceil(s))
        adj[a].append((b, d))
        adj[b].append((a, d))
    return CampusGraph(adj=adj, names=dict(zip(nodes["id"], nodes["name"])),
                       types=dict(zip(nodes["id"], nodes["type"])), xy=xy,
                       skipped=skipped, raised=raised,
                       latlon={r.id: (r.lat, r.lon) for r in nodes.itertuples()})


def load_tables(nodes_file=None, edges_file=None):
    nodes = pd.read_csv(_resolve(nodes_file, "nodes.csv"))
    edges = pd.read_csv(_resolve(edges_file, "edges.csv"))
    return nodes, edges


def load_campus(edges_file=None, nodes_file=None, consistent=False):
    """Load data/nodes.csv + data/edges.csv (or another edges file) as a CampusGraph."""
    nodes, edges = load_tables(nodes_file, edges_file)
    return build_graph(nodes, edges, consistent=consistent)
