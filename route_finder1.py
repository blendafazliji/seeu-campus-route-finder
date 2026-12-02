import os
import sys
import pandas as pd
import networkx as nx

WALK_SPEED_M_PER_MIN = 80

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

EDGES_FILE = sys.argv[1] if len(sys.argv) > 1 else "edges.csv"
if not os.path.exists(EDGES_FILE):          # a plain name like "edges_test.csv"
    EDGES_FILE = os.path.join(DATA_DIR, EDGES_FILE)
print("Loading", os.path.relpath(EDGES_FILE))

nodes = pd.read_csv(os.path.join(DATA_DIR, "nodes.csv"))
edges = pd.read_csv(EDGES_FILE)
ids = set(nodes["id"])

G = nx.Graph()
for _, row in nodes.iterrows():
    G.add_node(row["id"], name=row["name"])

for _, row in edges.iterrows():
    a, b = row["from"], row["to"]
    if a not in ids or b not in ids:
        print("Skipped edge with unknown ID:", a, b)
        continue
    if pd.isna(row["distance_m"]):
        print("Skipped edge without distance:", a, b)
        continue
    if float(row["distance_m"]) <= 0:
        print("Skipped edge with zero or negative distance:", a, b)
        continue
    if str(row["blocked"]).strip().lower() == "true":
        print("Skipped blocked edge:", a, b)
        continue
    if G.has_edge(a, b):
        print("Skipped duplicate edge:", a, b, "(kept", G[a][b]["weight"], "m)")
        continue
    G.add_edge(a, b, weight=float(row["distance_m"]))


def check_input(start, goal):
    """Return an error message, or None if the input is valid."""
    if start not in G or goal not in G:
        return "Error: location not found."
    if start == goal:
        return "You are already there (0 m)."
    if not nx.has_path(G, start, goal):
        return "No route found."
    return None


def dfs_path(G, start, goal):
    """Depth-first search: go as deep as possible along one path first."""
    stack = [(start, [start])]          # (current place, route so far)
    visited = set()
    while stack:
        node, path = stack.pop()        # take the LAST added = go deep first
        if node == goal:
            return path
        if node in visited:
            continue
        visited.add(node)
        for nb in G.neighbors(node):
            if nb not in visited:
                stack.append((nb, path + [nb]))
    return None


def run_all(start, goal):
    message = check_input(start, goal)
    if message:
        print(start, "->", goal, ":", message, "\n")
        return
    paths = [
        ("BFS", nx.shortest_path(G, start, goal)),
        ("DFS", dfs_path(G, start, goal)),
        ("Dijkstra", nx.dijkstra_path(G, start, goal, weight="weight")),
        ("A*", nx.astar_path(G, start, goal, heuristic=lambda a, b: 0, weight="weight")),
    ]
    for name, path in paths:
        distance = nx.path_weight(G, path, weight="weight")
        print(name)
        print("Route:", " -> ".join(G.nodes[n]["name"] for n in path))
        print("Distance:", distance, "m")
        print("Walking:", round(distance / WALK_SPEED_M_PER_MIN, 1), "min")
        print()


run_all("J01", "N05")
