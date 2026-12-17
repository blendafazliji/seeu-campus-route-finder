"""Dataset statistics and algorithm benchmark.

Part 1 - Dataset statistics for data/nodes.csv + data/edges.csv: size, location types,
         walkway lengths, connections per location, route lengths and data-quality checks.
Part 2 - Benchmark: the campus has only 39 locations, so every search takes < 0.1 ms. To see
         how the methods scale, the same four algorithms (src/campus_route_finder) run on
         square grid maps of growing size with random walkway lengths (fixed seed).

Run from the main project folder:   python experiments/dataset_and_benchmark.py
Results are written to experiments/results/.
"""
import math
import os
import random
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import pandas as pd

from campus_route_finder import ALGORITHMS, dijkstra, load_campus
from campus_route_finder.data import load_tables

OUT = os.path.join(ROOT, "experiments", "results")
SEED = 42                       # fixed, so the benchmark builds the same grids every time
GRID_SIZES = [10, 20, 40, 70]   # 100, 400, 1600, 4900 locations
ROUTES_PER_SIZE = 100
CELL_M = 50                     # distance between neighbouring grid points (metres)


# ---------------- Part 1: dataset statistics ----------------
def dataset_statistics():
    nodes, edges = load_tables()
    g = load_campus()
    d = edges["distance_m"]
    walk = list(g.edges())
    shorter = sum(w < g.straight_line(a, b) for a, b, w in walk)
    degrees = [len(g.adj[n]) for n in g.nodes]
    pair_dist = [g.path_length(dijkstra(g, a, b).path)
                 for i, a in enumerate(g.nodes) for b in g.nodes[i + 1:]]
    pairs = edges.apply(lambda r: tuple(sorted((r["from"], r["to"]))), axis=1)

    rows = [
        ("Locations", len(nodes)),
        ("  buildings", int((nodes["type"] == "building").sum())),
        ("  junctions", int((nodes["type"] == "junction").sum())),
        ("  parking areas", int((nodes["type"] == "parking").sum())),
        ("Walkways", len(edges)),
        ("Blocked walkways", int(edges["blocked"].astype(str).str.lower().eq("true").sum())),
        ("Missing distances", int(d.isna().sum())),
        ("Duplicate walkways", int(pairs.duplicated().sum())),
        ("Walkways skipped by the data checks", len(g.skipped)),
        ("Connected groups", g.connected_groups()),
        ("Walkway length – min (m)", d.min()),
        ("Walkway length – mean (m)", round(d.mean(), 1)),
        ("Walkway length – median (m)", d.median()),
        ("Walkway length – max (m)", d.max()),
        ("Walkway length – std (m)", round(d.std(), 1)),
        ("Total walkway length (m)", d.sum()),
        ("Connections per location – mean", round(statistics.mean(degrees), 2)),
        ("Connections per location – min / max", f"{min(degrees)} / {max(degrees)}"),
        ("Dead ends (1 connection)", sum(x == 1 for x in degrees)),
        ("Shortest route between two locations – mean (m)", round(statistics.mean(pair_dist), 1)),
        ("Longest shortest route (diameter, m)", round(max(pair_dist), 1)),
        ("Walkways shorter than the straight line", f"{shorter} of {len(walk)}"),
        ("Test routes (every pair of locations)", len(pair_dist)),
    ]
    stats = pd.DataFrame(rows, columns=["Statistic", "Value"])
    stats.to_csv(os.path.join(OUT, "dataset_statistics.csv"), index=False)
    print("DATASET STATISTICS")
    print(stats.to_string(index=False))

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.8))
    axes[0].hist(d, bins=range(0, int(max(d)) + 20, 10), color="#1f4e5c", edgecolor="white")
    axes[0].set_title("Walkway lengths (m)", loc="left")
    axes[0].set_ylabel("walkways")
    counts = pd.Series(degrees).value_counts().sort_index()
    axes[1].bar(counts.index, counts.values, color="#5f8f99")
    axes[1].set_title("Connections per location", loc="left")
    axes[1].set_ylabel("locations")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "dataset_statistics.png"), dpi=150)
    plt.show()


# ---------------- Part 2: benchmark on larger grids ----------------
def grid_graph(n, rng):
    """n x n grid; each walkway = 50 m x a random factor 1.0-1.5, so it is never shorter
    than the straight line and the A* estimate stays valid."""
    xy = {(i, j): (i * CELL_M, j * CELL_M) for i in range(n) for j in range(n)}
    adj = {p: [] for p in xy}
    for (i, j) in xy:
        for nb in ((i + 1, j), (i, j + 1)):
            if nb in xy:
                w = round(CELL_M * rng.uniform(1.0, 1.5), 1)
                adj[(i, j)].append((nb, w))
                adj[nb].append(((i, j), w))
    return adj, xy


def length(adj, path):
    return sum(dict(adj[a])[b] for a, b in zip(path, path[1:]))


def benchmark():
    rng = random.Random(SEED)
    rows = []
    for n in GRID_SIZES:
        adj, xy = grid_graph(n, rng)
        nodes = list(adj)
        pairs = [tuple(rng.sample(nodes, 2)) for _ in range(ROUTES_PER_SIZE)]
        for s, t in pairs:
            h = lambda v, t=t: math.dist(xy[v], xy[t])
            res = {}
            for name, algo in ALGORITHMS.items():
                t0 = time.perf_counter()
                r = algo(adj, s, t, h)
                ms = (time.perf_counter() - t0) * 1000
                res[name] = (length(adj, r.path), r.expanded, ms)
            best = res["Dijkstra"][0]
            for name, (dist, expanded, ms) in res.items():
                rows.append({"locations": n * n, "algorithm": name,
                             "is_shortest": abs(dist - best) < 1e-6, "extra_m": dist - best,
                             "nodes_expanded": expanded, "time_ms": ms})
    raw = pd.DataFrame(rows)
    bench = (raw.groupby(["locations", "algorithm"], sort=False)
                .agg(routes=("is_shortest", "size"),
                     shortest_found_pct=("is_shortest", lambda x: round(100 * x.mean(), 1)),
                     mean_extra_m=("extra_m", lambda x: round(x.mean(), 1)),
                     mean_nodes_expanded=("nodes_expanded", lambda x: round(x.mean(), 1)),
                     median_time_ms=("time_ms", lambda x: round(x.median(), 3)))
                .reset_index())
    bench.to_csv(os.path.join(OUT, "benchmark.csv"), index=False)
    print(f"\nBENCHMARK (grid maps, {ROUTES_PER_SIZE} random routes per size, seed {SEED})")
    print(bench.to_string(index=False))

    import matplotlib.pyplot as plt
    colors = {"BFS": "#9aa9ad", "DFS": "#c9a227", "Dijkstra": "#5f8f99", "A*": "#1f4e5c"}
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.8))
    for name, c in colors.items():
        d = bench[bench["algorithm"] == name]
        axes[0].plot(d["locations"], d["mean_nodes_expanded"], "o-", color=c, label=name)
        axes[1].plot(d["locations"], d["median_time_ms"], "o-", color=c, label=name)
    axes[0].set_title("Places explored per search", loc="left")
    axes[1].set_title("Median time per search (ms)", loc="left")
    for ax in axes:
        ax.set_xlabel("locations in the graph")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "benchmark.png"), dpi=150)
    plt.show()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    dataset_statistics()
    benchmark()
