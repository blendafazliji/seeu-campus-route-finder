"""Campus Route Finder - Streamlit interface.

Uses the graph, data checks, A* estimate, DFS and input check from route_finder1.py
(which reads data/nodes.csv and data/edges.csv).
"""
import contextlib
import io
import os
import sys

# app.py lives in frontend/, route_finder1.py in the main folder, the CSV files in data/.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)   # so "import route_finder1" finds the main folder
os.chdir(ROOT)

import matplotlib.pyplot as plt
import networkx as nx
import streamlit as st

# Import the route finder quietly (it prints a demo route when loaded).
with contextlib.redirect_stdout(io.StringIO()) as load_log:
    import route_finder1 as rf

G = rf.G
SPEED = rf.WALK_SPEED_M_PER_MIN

st.set_page_config(page_title="Campus Route Finder", page_icon="🧭", layout="wide")
st.title("🧭 SEEU Campus Route Finder")
st.caption("Find a walking route between two places on the SEEU Tetovo campus. "
           f"Walking time = distance ÷ {SPEED} m per minute.")

# ---------- Input ----------
names = {n: G.nodes[n]["name"] for n in G.nodes}
options = sorted(G.nodes, key=lambda n: names[n].lower())
label = lambda n: f"{names[n]}  ({n})"

col1, col2 = st.columns(2)
start = col1.selectbox("Start", options, index=options.index("J01"), format_func=label)
goal = col2.selectbox("Destination", options, index=options.index("N05"), format_func=label)
ALL = ["BFS", "DFS", "Dijkstra", "A*"]
algos = st.multiselect("Algorithms", ALL, default=ALL)
st.caption("BFS = fewest walkways · DFS = goes deep first (any route) · "
           "Dijkstra = shortest distance · A* = shortest distance, guided by the straight-line distance")

def short(n):
    """Short label for the map: building number, or the full short name."""
    first = names[n].split(" ")[0]
    return first if first[0].isdigit() else names[n]

# ---------- Search ----------
def find(name):
    if name == "BFS":
        return nx.shortest_path(G, start, goal)
    if name == "DFS":
        return rf.dfs_path(G, start, goal)
    if name == "Dijkstra":
        return nx.dijkstra_path(G, start, goal, weight="weight")
    return nx.astar_path(G, start, goal, heuristic=rf.straight_line, weight="weight")

if st.button("Find route", type="primary"):
    message = rf.check_input(start, goal)
    if message:
        st.warning(message)
    elif not algos:
        st.warning("Choose at least one algorithm.")
    else:
        results = []
        for name in algos:
            path = find(name)
            dist = nx.path_weight(G, path, weight="weight")
            results.append((name, path, dist))
        best = min(r[2] for r in results)

        cols = st.columns(len(results))
        for col, (name, path, dist) in zip(cols, results):
            with col:
                st.subheader(name)
                st.metric("Distance", f"{dist:.0f} m",
                          delta=None if dist == best else f"+{dist - best:.0f} m",
                          delta_color="inverse")
                st.metric("Walking time", f"{round(dist / SPEED, 1)} min")
                st.write(f"**{len(path) - 1} walkways**")
                st.markdown("\n".join(f"{i + 1}. {names[n]}" for i, n in enumerate(path)))

        # ---------- Map of the graph ----------
        st.subheader("Route on the campus graph")
        st.caption("Positions come from the real latitude/longitude of each location "
                   "(a few circles are moved slightly so they do not overlap).")
        NUDGE = {"N17": (-7.0, -4.1), "N18": (7.0, 4.1), "N09": (-12, 0), "N15": (8, -4)}
        pos = {n: (rf.XY[n][0] + NUDGE.get(n, (0, 0))[0],
                   rf.XY[n][1] + NUDGE.get(n, (0, 0))[1]) for n in G}
        fig, ax = plt.subplots(figsize=(11, 8))
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#c8d3d6", width=1.5)
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color="#e6f0ef", edgecolors="#1e4e5c", node_size=300)
        colors = {"BFS": "#e07b39", "DFS": "#9b59b6", "Dijkstra": "#1e4e5c", "A*": "#5aa469"}
        widths = [8, 6, 4, 2]
        for k, (name, path, _) in enumerate(results):
            edges = list(zip(path, path[1:]))
            nx.draw_networkx_edges(G, pos, edgelist=edges, ax=ax, edge_color=colors[name],
                                   width=widths[k], label=name)
        nx.draw_networkx_nodes(G, pos, nodelist=[start, goal], ax=ax, node_color="#f4c542",
                               edgecolors="#1e4e5c", node_size=500)
        nx.draw_networkx_labels(G, pos, labels={n: short(n) for n in G}, ax=ax, font_size=8)
        ax.legend(loc="lower left")
        ax.set_aspect("equal")
        ax.axis("off")
        st.pyplot(fig)

with st.expander("Data loading log"):
    st.code(load_log.getvalue() or "No messages.")
