"""Draw the campus graph at real positions (lat/lon -> metres east/north of the Main entrance).

Run from the main project folder:   python visualization/draw_graph.py
Uses the shared package src/campus_route_finder for the data and the coordinates.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import matplotlib.pyplot as plt
import networkx as nx

from campus_route_finder import load_campus

CG = load_campus()
G = CG.to_networkx()
pos = dict(CG.xy)
colors = {"building": "#9cc5c0", "junction": "#f4c542", "parking": "#c8d3d6"}

# Walkways that are not straight on campus: (from, to): how much they bend
CURVED = {("N12", "N02"): 0.35, ("N02", "P01"): -0.25,
          ("N04", "N19"): 0.35, ("N17", "N03"): 0.4,
          ("J02", "N20"): -0.3, ("N14", "N02"): 0.25, ("N28", "N08"): -0.3, ("N27", "N08"): 0.3}

# Move some circles a little in the DRAWING only (metres east, metres north),
# so close buildings do not overlap. The data in nodes.csv stays unchanged.
NUDGE = {"N17": (-7.0, -4.1), "N18": (7.0, 4.1),   # 805 and 806 side by side
         "N09": (-12, 0),                         # 817 left of 812
         "N15": (8, -4)}                          # LH4 right of LH3

for n_id, (dx, dy) in NUDGE.items():
    x, y = pos[n_id]
    pos[n_id] = (x + dx, y + dy)

def short(name):
    first = name.split(" ")[0]
    return first if first[0].isdigit() else name

def is_curved(a, b):
    return (a, b) in CURVED or (b, a) in CURVED

fig, ax = plt.subplots(figsize=(10, 13))
straight = [(a, b) for a, b in G.edges() if not is_curved(a, b)]
nx.draw_networkx_edges(G, pos, edgelist=straight, ax=ax, edge_color="#7a9aa6", width=2)
for (a, b), bend in CURVED.items():
    nx.draw_networkx_edges(G, pos, edgelist=[(a, b)], ax=ax, edge_color="#7a9aa6", width=2,
                           arrows=True, arrowstyle="-", connectionstyle=f"arc3,rad={bend}",
                           node_size=750)
lab = {(a, b): f"{d['weight']:.0f} m" for a, b, d in G.edges(data=True) if not is_curved(a, b)}
nx.draw_networkx_edge_labels(G, pos, ax=ax, edge_labels=lab, font_size=6,
                             bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.8))
nx.draw_networkx_nodes(G, pos, ax=ax, node_size=750, edgecolors="#1e4e5c",
                       node_color=[colors[G.nodes[n]["type"]] for n in G])
nx.draw_networkx_labels(G, pos, ax=ax, font_size=7,
                        labels={n: short(G.nodes[n]["name"]) for n in G})
for t, c in colors.items():
    ax.scatter([], [], s=120, c=c, edgecolors="#1e4e5c", label=t)
ax.legend(loc="lower left", title="Location type")
ax.set_aspect("equal")
ax.tick_params(left=True, bottom=True, labelleft=True, labelbottom=True)
ax.set_xlabel("metres east of Main entrance")
ax.set_ylabel("metres north of Main entrance")
ax.set_title(f"SEEU campus graph at real positions "
             f"({G.number_of_nodes()} locations, {G.number_of_edges()} walkways)")
plt.tight_layout()
os.makedirs(os.path.join(ROOT, "docs", "images"), exist_ok=True)
plt.savefig(os.path.join(ROOT, "docs", "images", "campus_graph_map.png"), dpi=200)
plt.show()
print("Connected groups:", CG.connected_groups())
