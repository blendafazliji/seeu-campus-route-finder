"""Week 5 controlled experiment: A* (AI component) vs BFS (non-AI baseline), DFS and Dijkstra.

Every algorithm gets the same graph, the same 741 test routes (every pair of locations)
and the same metrics. (The as_measured results were also used for the Week 4 evaluation.)
The experiment runs on two versions of the data:
  as_measured  - data/edges.csv exactly as measured in Google Maps
  consistent   - the same, but every walkway shorter than the straight line between its
                 two coordinate points is raised to that straight-line distance

Run from the main project folder:   python week5/experiment/run_experiment.py
(in Colab:  %run week5/experiment/run_experiment.py)
Results are written to the results/ folder next to this script.
"""
import heapq
import itertools
import json
import math
import os
import time
from collections import deque
from datetime import date

import pandas as pd


def find_project_root():
    """Go up from this file until the folder that contains data/nodes.csv is found,
    so the script works wherever it is placed (experiment/ or week4/experiment/)."""
    folder = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.exists(os.path.join(folder, "data", "nodes.csv")):
            return folder
        parent = os.path.dirname(folder)
        if parent == folder:
            raise FileNotFoundError("data/nodes.csv not found above " + __file__)
        folder = parent


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = find_project_root()
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(HERE, "results")
WALK_SPEED_M_PER_MIN = 80
REPEATS = 5   # each search is timed 5 times; the median is kept

NAMED_TESTS = {("J01", "N05"): "T01", ("N05", "N15"): "T02", ("J02", "N13"): "T03",
               ("J01", "N10"): "T04", ("N02", "N12"): "T05"}


# ---------- data ----------
def load():
    nodes = pd.read_csv(os.path.join(DATA, "nodes.csv"))
    edges = pd.read_csv(os.path.join(DATA, "edges.csv"))
    lat0, lon0 = nodes.loc[nodes["id"] == "J01", ["lat", "lon"]].iloc[0]
    xy = {r.id: ((r.lon - lon0) * math.cos(math.radians(lat0)) * 111320,
                 (r.lat - lat0) * 110540) for r in nodes.itertuples()}
    names = dict(zip(nodes["id"], nodes["name"]))
    return nodes, edges, xy, names


def straight(xy, a, b):
    return math.dist(xy[a], xy[b])


def build_graph(edges, xy, variant):
    """Adjacency list {node: [(neighbour, metres), ...]} in file order."""
    graph = {}
    changed = []
    for r in edges.itertuples():
        a, b, d = r._1, r.to, float(r.distance_m) if pd.notna(r.distance_m) else 0.0
        # same data checks as route_finder1.py: skip blocked, missing, zero or duplicate walkways
        if str(r.blocked).strip().lower() == "true" or pd.isna(r.distance_m) or d <= 0:
            continue
        if any(nb == b for nb, _ in graph.get(a, [])):
            continue
        s = straight(xy, a, b)
        if variant == "consistent" and d < s:
            changed.append((a, b, d, math.ceil(s)))
            d = float(math.ceil(s))
        graph.setdefault(a, []).append((b, d))
        graph.setdefault(b, []).append((a, d))
    return graph, changed


# ---------- the four algorithms (each counts how many places it expands) ----------
def bfs(graph, start, goal, h=None):
    queue, parent, expanded = deque([start]), {start: None}, 0
    while queue:
        node = queue.popleft()
        expanded += 1
        if node == goal:
            break
        for nb, _ in graph[node]:
            if nb not in parent:
                parent[nb] = node
                queue.append(nb)
    return _path(parent, goal), expanded


def dfs(graph, start, goal, h=None):
    stack, visited, expanded = [(start, [start])], set(), 0
    while stack:
        node, path = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        if node == goal:
            return path, expanded
        for nb, _ in graph[node]:
            if nb not in visited:
                stack.append((nb, path + [nb]))
    return None, expanded


def dijkstra(graph, start, goal, h=None):
    return _best_first(graph, start, goal, lambda n: 0.0)


def astar(graph, start, goal, h):
    return _best_first(graph, start, goal, h)


def _best_first(graph, start, goal, h):
    tie = itertools.count()
    heap = [(h(start), next(tie), 0.0, start)]
    g, parent, closed, expanded = {start: 0.0}, {start: None}, set(), 0
    while heap:
        _, _, cost, node = heapq.heappop(heap)
        if node in closed:
            continue
        closed.add(node)
        expanded += 1
        if node == goal:
            break
        for nb, w in graph[node]:
            new = cost + w
            if nb not in closed and new < g.get(nb, math.inf):
                g[nb], parent[nb] = new, node
                heapq.heappush(heap, (new + h(nb), next(tie), new, nb))
    return _path(parent, goal), expanded


def _path(parent, goal):
    if goal not in parent:
        return None
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


ALGORITHMS = {"BFS": bfs, "DFS": dfs, "Dijkstra": dijkstra, "A*": astar}
ROLE = {"BFS": "non-AI baseline", "DFS": "uninformed comparison",
        "Dijkstra": "informed comparison", "A*": "AI component"}


def length(graph, path):
    return sum(dict(graph[a])[b] for a, b in zip(path, path[1:]))


# ---------- experiment ----------
def main():
    os.makedirs(OUT, exist_ok=True)
    nodes, edges, xy, names = load()
    ids = list(nodes["id"])
    # every unordered pair once; the five named tests keep their Week 3 direction
    pairs = [(b, a) if (b, a) in NAMED_TESTS else (a, b)
             for a, b in itertools.combinations(ids, 2)]

    pd.DataFrame([{"route_id": f"R{i + 1:03d}", "start": a, "goal": b,
                   "start_name": names[a], "goal_name": names[b],
                   "named_test": NAMED_TESTS.get((a, b), ""),
                   "straight_line_m": round(straight(xy, a, b))}
                  for i, (a, b) in enumerate(pairs)]).to_csv(
        os.path.join(OUT, "test_routes.csv"), index=False)

    raw, changed_log = [], {}
    for variant in ("as_measured", "consistent"):
        graph, changed = build_graph(edges, xy, variant)
        changed_log[variant] = changed
        for i, (s, t) in enumerate(pairs):
            h = lambda n, t=t: straight(xy, n, t)
            results = {}
            for name, algo in ALGORITHMS.items():
                times = []
                for _ in range(REPEATS):
                    t0 = time.perf_counter()
                    path, expanded = algo(graph, s, t, h)
                    times.append(time.perf_counter() - t0)
                times.sort()
                results[name] = (path, expanded, times[REPEATS // 2] * 1e6)
            optimal = length(graph, results["Dijkstra"][0])
            for name, (path, expanded, micro) in results.items():
                dist = length(graph, path)
                raw.append({
                    "variant": variant, "route_id": f"R{i + 1:03d}", "start": s, "goal": t,
                    "named_test": NAMED_TESTS.get((s, t), ""),
                    "algorithm": name, "role": ROLE[name],
                    "distance_m": round(dist, 1), "optimal_m": round(optimal, 1),
                    "extra_m": round(dist - optimal, 1),
                    "extra_pct": round(100 * (dist - optimal) / optimal, 1) if optimal else 0.0,
                    "is_shortest": abs(dist - optimal) < 1e-6,
                    "walkways": len(path) - 1, "nodes_expanded": expanded,
                    "walking_min": round(dist / WALK_SPEED_M_PER_MIN, 1),
                    "time_us": round(micro, 1),
                    "route": " -> ".join(path)})
    raw = pd.DataFrame(raw)
    raw.to_csv(os.path.join(OUT, "raw_results.csv"), index=False)

    # comparison table: one row per data variant and algorithm
    comp = (raw.groupby(["variant", "algorithm"], sort=False)
               .agg(routes=("route_id", "count"),
                    shortest_found_pct=("is_shortest", lambda x: round(100 * x.mean(), 1)),
                    mean_extra_m=("extra_m", lambda x: round(x.mean(), 1)),
                    max_extra_m=("extra_m", "max"),
                    mean_extra_pct=("extra_pct", lambda x: round(x.mean(), 1)),
                    mean_walkways=("walkways", lambda x: round(x.mean(), 2)),
                    mean_nodes_expanded=("nodes_expanded", lambda x: round(x.mean(), 2)),
                    median_time_us=("time_us", "median"))
               .reset_index())
    comp.insert(2, "role", comp["algorithm"].map(ROLE))
    comp.to_csv(os.path.join(OUT, "comparison.csv"), index=False)

    # A* against Dijkstra: search effort on the same route
    pivot = raw.pivot_table(index=["variant", "route_id"], columns="algorithm",
                            values="nodes_expanded").reset_index()
    effort = (pivot.groupby("variant")
                   .apply(lambda d: pd.Series({
                       "astar_fewer_pct": round(100 * (d["A*"] < d["Dijkstra"]).mean(), 1),
                       "astar_equal_pct": round(100 * (d["A*"] == d["Dijkstra"]).mean(), 1),
                       "astar_more_pct": round(100 * (d["A*"] > d["Dijkstra"]).mean(), 1),
                       "saving_pct": round(100 * (1 - d["A*"].sum() / d["Dijkstra"].sum()), 1)}),
                          include_groups=False)
                   .reset_index())
    effort.to_csv(os.path.join(OUT, "astar_vs_dijkstra_effort.csv"), index=False)

    # failure cases: every route where an algorithm did not return the shortest route
    fails = raw[~raw["is_shortest"]].sort_values(["variant", "algorithm", "extra_m"],
                                                  ascending=[True, True, False])
    fails.to_csv(os.path.join(OUT, "failure_cases.csv"), index=False)

    named = raw[raw["named_test"] != ""].sort_values(["variant", "named_test", "algorithm"])
    named.to_csv(os.path.join(OUT, "named_tests.csv"), index=False)

    config = {
        "date": date.today().isoformat(),
        "dataset": {"nodes": len(nodes), "walkways": len(edges), "files": ["data/nodes.csv", "data/edges.csv"]},
        "test_set": {"routes": len(pairs), "definition": "every unordered pair of different locations",
                     "named_tests": {v: f"{k[0]} -> {k[1]}" for k, v in NAMED_TESTS.items()}},
        "variants": {"as_measured": "data/edges.csv unchanged",
                     "consistent": "walkways shorter than the straight line raised to it",
                     "walkways_changed_in_consistent": [
                         {"from": a, "to": b, "measured_m": d, "used_m": s}
                         for a, b, d, s in changed_log["consistent"]]},
        "algorithms": {
            "BFS": "breadth-first search, fewest walkways, ignores distance (non-AI baseline)",
            "DFS": "depth-first search with a stack, neighbours in file order, ignores distance",
            "Dijkstra": "uniform-cost search on distance_m, no estimate",
            "A*": "f = g + h, g = metres walked, h = straight-line metres from lat/lon to the goal; "
                  "graph search with a closed set (no re-opening)"},
        "metric_definitions": {
            "optimal_m": "distance of the Dijkstra route on the same data variant",
            "is_shortest": "distance_m equals optimal_m",
            "nodes_expanded": "locations taken from the queue/stack/heap and expanded",
            "time_us": f"median of {REPEATS} runs, microseconds"},
        "coordinates": "lat/lon -> metres east/north of J01 (Main entrance)",
        "walking_speed_m_per_min": WALK_SPEED_M_PER_MIN,
        "generative_ai": "none; no prompts are used by the system",
    }
    with open(os.path.join(OUT, "config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    summary = comp[comp["variant"] == "as_measured"][
        ["algorithm", "role", "routes", "shortest_found_pct", "mean_extra_m", "mean_nodes_expanded"]]
    summary.to_csv(os.path.join(OUT, "summary_as_measured.csv"), index=False)
    save_chart(summary)

    pd.set_option("display.width", 200)
    print("Test routes:", len(pairs), "| data variants: 2 | algorithms: 4")
    print("\nSUMMARY (as-measured data)")
    print(summary.to_string(index=False))
    print("\nCOMPARISON TABLE")
    print(comp.to_string(index=False))
    print("\nA* vs DIJKSTRA (nodes expanded)")
    print(effort.to_string(index=False))
    print("\nWalkways raised in the consistent variant:", len(changed_log["consistent"]))
    print("Failure cases saved:", len(fails), "rows")
    print("All results saved in", os.path.relpath(OUT, ROOT))


def save_chart(summary):
    """Chart: shortest route found, extra metres and places explored."""
    import matplotlib.pyplot as plt
    d = summary.set_index("algorithm")
    colors = ["#9aa9ad", "#9aa9ad", "#5f8f99", "#1f4e5c"]
    charts = [("shortest_found_pct", f"Shortest route found (% of {d['routes'].iloc[0]} routes)", "{:.1f}%"),
              ("mean_extra_m", "Average extra distance vs shortest (m)", "{:.1f} m"),
              ("mean_nodes_expanded", "Average places explored (nodes expanded)", "{:.1f}")]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    for ax, (col, title, fmt) in zip(axes, charts):
        bars = ax.bar(d.index, d[col], color=colors, width=0.6)
        for bar, v in zip(bars, d[col]):
            ax.text(bar.get_x() + bar.get_width() / 2, v, fmt.format(v), ha="center", va="bottom")
        ax.set_title(title, loc="left")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_yticks([])
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "results_chart.png"), dpi=150)
    plt.show()


if __name__ == "__main__":
    main()
