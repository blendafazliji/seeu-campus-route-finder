"""Campus Route Finder - Streamlit interface.

Run from the main project folder:   py -m streamlit run frontend/app.py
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
import pandas as pd
import streamlit as st

# Import the route finder quietly (it prints a demo route when loaded).
with contextlib.redirect_stdout(io.StringIO()) as load_log:
    import route_finder1 as rf

G = rf.G
SPEED = rf.WALK_SPEED_M_PER_MIN
names = {n: G.nodes[n]["name"] for n in G.nodes}
types = dict(zip(rf.nodes["id"], rf.nodes["type"]))

# ---------- colours (SEEU-style teal + warm accent) ----------
TEAL, DARK, ACCENT, LIGHT = "#1e4e5c", "#143642", "#f2a541", "#eef4f4"
ALGO = {
    "A*":       {"color": "#2e8b57", "role": "AI search",        "desc": "Shortest distance, guided by the straight-line distance to the goal"},
    "Dijkstra": {"color": "#1e4e5c", "role": "Shortest distance", "desc": "Shortest distance, explores in every direction"},
    "BFS":      {"color": "#e07b39", "role": "Non-AI baseline",   "desc": "Fewest walkways, ignores metres"},
    "DFS":      {"color": "#8e5bb5", "role": "Uninformed",        "desc": "Goes deep along one path first"},
}
TYPE_ICON = {"building": "🏛️", "junction": "🔀", "parking": "🅿️"}

st.set_page_config(page_title="SEEU Campus Route Finder", page_icon="🧭", layout="wide")

st.markdown(f"""
<style>
.block-container {{padding-top: 3.2rem; padding-bottom: 2rem;}}
.hero {{background: linear-gradient(120deg, {DARK} 0%, {TEAL} 60%, #2f6f7f 100%);
        border-radius: 18px; padding: 26px 32px; color: white; margin-bottom: 18px;}}
.hero h1 {{color: white; font-size: 2.1rem; margin: 0 0 4px 0; padding: 0;}}
.hero p {{color: #d6e7ec; margin: 0; font-size: 1.02rem;}}
.chips {{margin-top: 14px;}}
.chip {{display: inline-block; background: rgba(255,255,255,.13); border: 1px solid rgba(255,255,255,.25);
        border-radius: 999px; padding: 4px 12px; margin: 0 6px 6px 0; font-size: .85rem; color: white;}}
.chip b {{color: {ACCENT};}}
.card {{background: white; border: 1px solid #dfe7e8; border-radius: 14px; padding: 16px 18px;
        border-top: 5px solid var(--c); height: 100%; box-shadow: 0 1px 3px rgba(20,54,66,.06);}}
.card .name {{font-weight: 700; font-size: 1.05rem; color: {DARK};}}
.card .role {{font-size: .78rem; color: #6b7a80; text-transform: uppercase; letter-spacing: .04em;}}
.card .big {{font-size: 1.6rem; font-weight: 700; color: {DARK}; margin-top: 6px;}}
.card .sub {{color: #52606d; font-size: .92rem;}}
.badge {{display: inline-block; border-radius: 999px; padding: 2px 10px; font-size: .78rem; font-weight: 600; margin-top: 8px;}}
.ok {{background: #e3f4ea; color: #1f7a45;}}
.bad {{background: #fbe9e2; color: #b5523b;}}
.best {{background: linear-gradient(120deg, #e8f5ee, #f3faf6); border: 1px solid #bfe3cd; border-radius: 16px;
        padding: 18px 22px; margin: 6px 0 16px 0;}}
.best .t {{font-size: .8rem; color: #1f7a45; font-weight: 700; text-transform: uppercase; letter-spacing: .05em;}}
.best .h {{font-size: 1.45rem; font-weight: 700; color: {DARK}; margin: 2px 0;}}
.step {{display: flex; align-items: center; gap: 12px; padding: 7px 0; border-left: 3px solid {TEAL};
        margin-left: 12px; padding-left: 16px; position: relative;}}
.step::before {{content: ""; position: absolute; left: -8px; width: 13px; height: 13px; border-radius: 50%;
        background: white; border: 3px solid {TEAL};}}
.step.end::before {{background: {ACCENT}; border-color: {ACCENT};}}
.step .m {{color: #6b7a80; font-size: .85rem; margin-left: auto;}}
section[data-testid="stSidebar"] {{background: {LIGHT};}}
div.stButton > button[kind="primary"] {{background: {TEAL}; border-color: {TEAL}; font-weight: 600;}}
div.stButton > button[kind="primary"]:hover {{background: {DARK}; border-color: {DARK};}}
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="hero">
  <h1>🧭 SEEU Campus Route Finder</h1>
  <p>Find the shortest walking route between two places on the SEEU Tetovo campus.</p>
  <div class="chips">
    <span class="chip"><b>{G.number_of_nodes()}</b> locations</span>
    <span class="chip"><b>{G.number_of_edges()}</b> walkways</span>
    <span class="chip"><b>{SPEED}</b> m per minute walking speed</span>
    <span class="chip"><b>A*</b> AI search vs <b>BFS</b> baseline</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------- Input (sidebar) ----------
options = sorted(G.nodes, key=lambda n: names[n].lower())
label = lambda n: f"{TYPE_ICON.get(types.get(n), '📍')}  {names[n]}"

with st.sidebar:
    st.markdown("### 📍 Plan your walk")
    start = st.selectbox("From", options, index=options.index("J01"), format_func=label)
    goal = st.selectbox("To", options, index=options.index("N05"), format_func=label)
    st.markdown("### ⚙️ Algorithms")
    algos = [a for a in ALGO if st.checkbox(f"{a} · {ALGO[a]['role']}", value=True)]
    go = st.button("Find route", type="primary", width="stretch")
    st.caption("A* is the AI component: it uses the straight-line distance to the goal "
               "to search in the right direction.")

if go:
    st.session_state["query"] = (start, goal, tuple(algos))

def short(n):
    first = names[n].split(" ")[0]
    return first if first[0].isdigit() else names[n]

def find(name, s, t):
    if name == "BFS":
        return nx.shortest_path(G, s, t)
    if name == "DFS":
        return rf.dfs_path(G, s, t)
    if name == "Dijkstra":
        return nx.dijkstra_path(G, s, t, weight="weight")
    return nx.astar_path(G, s, t, heuristic=rf.straight_line, weight="weight")

def draw_map(results, s, t):
    NUDGE = {"N17": (-7.0, -4.1), "N18": (7.0, 4.1), "N09": (-12, 0), "N15": (8, -4)}
    pos = {n: (rf.XY[n][0] + NUDGE.get(n, (0, 0))[0], rf.XY[n][1] + NUDGE.get(n, (0, 0))[1]) for n in G}
    fig, ax = plt.subplots(figsize=(8, 9))
    fig.patch.set_facecolor("white"); ax.set_facecolor("#f7faf9")
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#cfdcdd", width=2.5)
    widths = {1: [5], 2: [9, 4], 3: [11, 7, 3.5], 4: [13, 9, 5.5, 2.5]}[len(results)]
    for k, (name, path, _) in enumerate(results):
        nx.draw_networkx_edges(G, pos, edgelist=list(zip(path, path[1:])), ax=ax,
                               edge_color=ALGO[name]["color"], width=widths[k], alpha=.9, label=name)
    fill = {"building": "#ffffff", "junction": "#fde7c2", "parking": "#dfe7ea"}
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=260, edgecolors=TEAL, linewidths=1.2,
                           node_color=[fill.get(types.get(n), "white") for n in G])
    nx.draw_networkx_nodes(G, pos, nodelist=[s], ax=ax, node_color=TEAL, edgecolors="white", node_size=650, linewidths=2)
    nx.draw_networkx_nodes(G, pos, nodelist=[t], ax=ax, node_color=ACCENT, edgecolors="white", node_size=650, linewidths=2)
    nx.draw_networkx_labels(G, pos, labels={n: short(n) for n in G if n not in (s, t)}, ax=ax, font_size=7, font_color=DARK)
    nx.draw_networkx_labels(G, pos, labels={s: "A", t: "B"}, ax=ax, font_size=10, font_color="white", font_weight="bold")
    ax.legend(loc="lower left", frameon=False, fontsize=9)
    ax.set_aspect("equal"); ax.axis("off")
    plt.tight_layout()
    return fig

query = st.session_state.get("query")
if not query:
    st.info("👈 Choose where you start and where you want to go, then press **Find route**.")
else:
    s, t, chosen = query
    message = rf.check_input(s, t)
    if message:
        st.warning(message)
    elif not chosen:
        st.warning("Choose at least one algorithm.")
    else:
        results = [(a, find(a, s, t), None) for a in chosen]
        results = [(a, p, nx.path_weight(G, p, weight="weight")) for a, p, _ in results]
        best_d = min(d for _, _, d in results)
        rec = next((r for r in results if r[0] == "A*"), min(results, key=lambda r: r[2]))
        name, path, dist = rec

        st.markdown(f"""
        <div class="best">
          <div class="t">✅ Recommended route · {name}</div>
          <div class="h">{names[s]} → {names[t]}</div>
          <div class="sub">🚶 <b>{dist:.0f} m</b> &nbsp;·&nbsp; ⏱️ <b>{dist / SPEED:.1f} min</b> &nbsp;·&nbsp; 🛤️ <b>{len(path) - 1}</b> walkways</div>
        </div>""", unsafe_allow_html=True)

        tab_map, tab_dir, tab_cmp = st.tabs(["🗺️ Map", "🧾 Directions", "📊 Compare algorithms"])

        with tab_map:
            left, right = st.columns([3, 2])
            with left:
                st.pyplot(draw_map(results, s, t))
            with right:
                grid = st.columns(2)
                for i, (a, p, d) in enumerate(results):
                    ok = abs(d - best_d) < 1e-6
                    badge = '<span class="badge ok">shortest route</span>' if ok else f'<span class="badge bad">+{d - best_d:.0f} m longer</span>'
                    grid[i % 2].markdown(f"""
                    <div class="card" style="--c:{ALGO[a]['color']}; margin-bottom:12px">
                      <div class="role">{ALGO[a]['role']}</div>
                      <div class="name">{a}</div>
                      <div class="big">{d:.0f} m</div>
                      <div class="sub">⏱️ {d / SPEED:.1f} min · {len(p) - 1} walkways</div>
                      {badge}
                    </div>""", unsafe_allow_html=True)
                st.caption("🟢 A = start · 🟠 B = destination · positions from real latitude/longitude")

        with tab_dir:
            st.markdown(f"#### Step by step ({name})")
            html, walked = "", 0.0
            for i, n in enumerate(path):
                if i:
                    walked += G[path[i - 1]][n]["weight"]
                cls = "step end" if i in (0, len(path) - 1) else "step"
                html += f'<div class="{cls}">{TYPE_ICON.get(types.get(n), "📍")} <b>{names[n]}</b><span class="m">{walked:.0f} m</span></div>'
            st.markdown(html, unsafe_allow_html=True)

        with tab_cmp:
            table = pd.DataFrame([{"Algorithm": a, "Role": ALGO[a]["role"], "Distance (m)": round(d),
                                   "Walking time (min)": round(d / SPEED, 1), "Walkways": len(p) - 1,
                                   "Extra vs shortest (m)": round(d - best_d)} for a, p, d in results])
            st.dataframe(table, hide_index=True, width="stretch")
            st.bar_chart(table.set_index("Algorithm")["Distance (m)"], color=TEAL, height=260)
            st.caption(" · ".join(f"**{a}**: {ALGO[a]['desc']}" for a in chosen))

