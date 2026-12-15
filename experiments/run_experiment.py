"""Controlled experiment: A* (AI component) vs BFS (non-AI baseline), DFS and Dijkstra.

Every method gets the same graph, the same 741 test routes (every pair of locations) and the
same metrics. All search code comes from the shared package src/campus_route_finder, so the
experiment runs exactly the same algorithms as the app.

Two data variants:
  as_measured  - data/edges.csv as it is
  consistent   - walkways shorter than the straight line between their points raised to it
                 (after the Week 5 data fix both variants are identical: 0 walkways raised)

Run from the main project folder:   python experiments/run_experiment.py
Results are written to experiments/results/.
"""
import itertools
import json
import os
import sys
import time
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import pandas as pd

from campus_route_finder import ALGORITHMS, ROLE, WALK_SPEED_M_PER_MIN, load_campus

OUT = os.path.join(ROOT, "experiments", "results")
REPEATS = 5   # each search is timed 5 times; the median is kept
NAMED_TESTS = {("J01", "N05"): "T01", ("N05", "N15"): "T02", ("J02", "N13"): "T03",
               ("J01", "N10"): "T04", ("N02", "N12"): "T05"}


def test_routes(graph):
    """Every unordered pair once; the five named tests keep their original direction."""
    return [(b, a) if (b, a) in NAMED_TESTS else (a, b)
            for a, b in itertools.combinations(graph.nodes, 2)]


def run_variant(graph, pairs, variant):
    rows = []
    for i, (s, t) in enumerate(pairs):
        h = graph.heuristic(t)
        results = {}
        for name, algo in ALGORITHMS.items():
            times = []
            for _ in range(REPEATS):
                t0 = time.perf_counter()
                res = algo(graph, s, t, h)
                times.append(time.perf_counter() - t0)
            times.sort()
            results[name] = (res, times[REPEATS // 2] * 1e6)
        optimal = graph.path_length(results["Dijkstra"][0].path)
        for name, (res, micro) in results.items():
            dist = graph.path_length(res.path)
            rows.append({
                "variant": variant, "route_id": f"R{i + 1:03d}", "start": s, "goal": t,
                "named_test": NAMED_TESTS.get((s, t), ""), "algorithm": name, "role": ROLE[name],
                "distance_m": round(dist, 1), "optimal_m": round(optimal, 1),
                "extra_m": round(dist - optimal, 1),
                "extra_pct": round(100 * (dist - optimal) / optimal, 1) if optimal else 0.0,
                "is_shortest": abs(dist - optimal) < 1e-6,
                "walkways": len(res.path) - 1, "nodes_expanded": res.expanded,
                "walking_min": round(dist / WALK_SPEED_M_PER_MIN, 1),
                "time_us": round(micro, 1), "route": " -> ".join(res.path)})
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    graphs = {"as_measured": load_campus(), "consistent": load_campus(consistent=True)}
    g = graphs["as_measured"]
    pairs = test_routes(g)

    pd.DataFrame([{"route_id": f"R{i + 1:03d}", "start": a, "goal": b,
                   "start_name": g.names[a], "goal_name": g.names[b],
                   "named_test": NAMED_TESTS.get((a, b), ""),
                   "straight_line_m": round(g.straight_line(a, b))}
                  for i, (a, b) in enumerate(pairs)]).to_csv(os.path.join(OUT, "test_routes.csv"), index=False)

    raw = pd.DataFrame([row for v, gr in graphs.items() for row in run_variant(gr, pairs, v)])
    raw.to_csv(os.path.join(OUT, "raw_results.csv"), index=False)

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

    pivot = raw.pivot_table(index=["variant", "route_id"], columns="algorithm",
                            values="nodes_expanded").reset_index()
    effort = pd.DataFrame([{
        "variant": v,
        "astar_fewer_pct": round(100 * (d["A*"] < d["Dijkstra"]).mean(), 1),
        "astar_equal_pct": round(100 * (d["A*"] == d["Dijkstra"]).mean(), 1),
        "astar_more_pct": round(100 * (d["A*"] > d["Dijkstra"]).mean(), 1),
        "saving_pct": round(100 * (1 - d["A*"].sum() / d["Dijkstra"].sum()), 1)}
        for v, d in pivot.groupby("variant", sort=False)])
    effort.to_csv(os.path.join(OUT, "astar_vs_dijkstra_effort.csv"), index=False)

    fails = raw[~raw["is_shortest"]].sort_values(["variant", "algorithm", "extra_m"],
                                                  ascending=[True, True, False])
    fails.to_csv(os.path.join(OUT, "failure_cases.csv"), index=False)
    raw[raw["named_test"] != ""].sort_values(["variant", "named_test", "algorithm"]).to_csv(
        os.path.join(OUT, "named_tests.csv"), index=False)

    config = {
        "date": date.today().isoformat(),
        "code": "src/campus_route_finder (same package as the app and the tests)",
        "dataset": {"nodes": len(g.nodes), "walkways": sum(1 for _ in g.edges()),
                    "files": ["data/nodes.csv", "data/edges.csv"]},
        "test_set": {"routes": len(pairs), "definition": "every unordered pair of different locations",
                     "named_tests": {v: f"{k[0]} -> {k[1]}" for k, v in NAMED_TESTS.items()}},
        "variants": {"as_measured": "data/edges.csv unchanged",
                     "consistent": "walkways shorter than the straight line raised to it",
                     "walkways_changed_in_consistent": [
                         {"from": a, "to": b, "measured_m": d, "used_m": s}
                         for a, b, d, s in graphs["consistent"].raised]},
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
    print("\nWalkways raised in the consistent variant:", len(graphs["consistent"].raised))
    print("Failure cases saved:", len(fails), "rows")
    print("All results saved in", os.path.relpath(OUT, ROOT))


def save_chart(summary):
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
