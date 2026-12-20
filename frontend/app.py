"""Campus Route Finder - Streamlit interface (map-first).

Run from the main project folder:   streamlit run frontend/app.py
Test data:                           streamlit run frontend/app.py -- edges_test.csv
All route finding comes from the shared package src/campus_route_finder – the same code
that the experiments and the tests use.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))   # works with or without "pip install -e ."

import plotly.graph_objects as go
import streamlit as st

from campus_route_finder import CATEGORIES, ROLE, WALK_SPEED_M_PER_MIN, compare_all, load_campus, nearest

# Optional other edges file in data/, e.g.  streamlit run frontend/app.py -- edges_test.csv
# (only a .csv argument is used, so other command-line arguments are ignored)
EDGES_FILE = next((a for a in sys.argv[1:] if a.lower().endswith(".csv")), None)
REPO_URL = "https://github.com/blendafazliji/seeu-campus-route-finder"


@st.cache_resource
def get_campus(edges_file):
    return load_campus(edges_file)


CG = get_campus(EDGES_FILE)
names, types = CG.names, CG.types
SPEED = WALK_SPEED_M_PER_MIN

TEAL, DARK, ORANGE = "#1e4e5c", "#143642", "#f2a541"
ALGO = {  # colour and short description for each method
    "A*":       {"hex": "#2e8b57", "light": "#7fe0a8", "desc": "AI search – adds the straight-line distance to the goal, so it heads towards it and still finds the shortest route."},
    "Dijkstra": {"hex": "#3d8fa6", "light": "#8fd0e3", "desc": "Always finds the shortest route, but searches in every direction."},
    "BFS":      {"hex": "#e07b39", "light": "#ffb27f", "desc": "Non-AI baseline – fewest walkways, ignores the metres."},
    "DFS":      {"hex": "#8e5bb5", "light": "#cfb3ee", "desc": "Goes deep along one path first – finds a route, often a long one."},
}
ICON = {"building": "🏛️", "junction": "🔀", "parking": "🅿️"}

st.set_page_config(page_title="SEEU Campus Route Finder", page_icon="🧭", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown(f"""
<style>
#MainMenu, footer {{visibility: hidden;}}
.block-container {{padding-top: 3.2rem; padding-bottom: 1.5rem; max-width: 1400px;}}
.brand {{display:flex; align-items:center; gap:12px; margin-bottom: 8px;}}
.brand .logo {{background:{TEAL}; color:white; border-radius:12px; width:44px; height:44px; flex:none;
               display:flex; align-items:center; justify-content:center; font-size:22px;}}
.brand h1 {{font-size:1.55rem; margin:0; padding:0; color:{DARK};}}
.brand p {{margin:0; color:#5b6b72; font-size:.9rem;}}
.card {{background:white; border:1px solid #e3eaeb; border-radius:16px; padding:18px 20px;
        box-shadow:0 2px 10px rgba(20,54,66,.06);}}
.eyebrow {{font-size:.72rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:#2e8b57;}}
.big {{font-size:2.3rem; font-weight:800; color:{DARK}; line-height:1.1; margin-top:4px;}}
.big span {{font-size:1.1rem; font-weight:600; color:#5b6b72; margin-left:6px;}}
.route {{color:#5b6b72; font-size:.92rem; margin-top:2px;}}
.steps {{margin-top:14px;}}
.step {{display:flex; align-items:center; gap:10px; padding:6px 0 6px 18px; position:relative;
        border-left:3px solid #d6e3e5; margin-left:8px; font-size:.93rem;}}
.step::before {{content:""; position:absolute; left:-8px; width:13px; height:13px; border-radius:50%;
        background:white; border:3px solid {TEAL};}}
.step.a::before {{background:{TEAL};}}
.step.b::before {{background:{ORANGE}; border-color:{ORANGE};}}
.step .m {{margin-left:auto; color:#8a989d; font-size:.8rem; white-space:nowrap; padding-left:8px;}}
.tiles {{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin:8px 0 14px;}}
.tile {{background:#15202b; border-radius:14px; padding:14px 16px; color:#c9d6dc; position:relative; overflow:hidden;}}
.tile .bar {{position:absolute; left:0; top:0; bottom:0; width:5px;}}
.tile .name {{font-weight:700; font-size:.95rem;}}
.tile .ai {{background:#2e8b57; color:white; border-radius:6px; padding:0 6px; font-size:.65rem;
            margin-left:6px; vertical-align:middle;}}
.tile .role {{font-size:.7rem; text-transform:uppercase; letter-spacing:.06em; color:#8fa3ad;}}
.tile .km {{font-size:1.9rem; font-weight:800; color:white; line-height:1.15; margin-top:6px;}}
.tile .km span {{font-size:.85rem; font-weight:600; color:#8fa3ad; margin-left:4px;}}
.tile .foot {{font-size:.78rem; margin-top:6px; color:#a9b8bf;}}
.tile .pill {{display:inline-block; border-radius:999px; padding:1px 8px; font-size:.72rem; font-weight:700; margin-right:6px;}}
.pill.ok {{background:#1d4d36; color:#7fe0a8;}}
.pill.bad {{background:#4d2a22; color:#ffb39e;}}
.tile.off {{opacity:.35;}}
.method {{display:flex; gap:10px; padding:6px 0; font-size:.88rem; color:#3e4c52;}}
.method .dot {{width:11px; height:11px; border-radius:50%; flex:none; margin-top:5px;}}
.appfoot {{color:#8a989d; font-size:.78rem; text-align:center; margin-top:18px;}}
.appfoot a {{color:{TEAL};}}
@media (max-width: 700px) {{
  .block-container {{padding-top: 2.6rem; padding-left: .8rem; padding-right: .8rem;}}
  .brand h1 {{font-size:1.25rem;}}
  .brand p {{font-size:.78rem;}}
  .tiles {{grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px;}}
  .tile {{padding:12px 12px;}}
  .tile .km {{font-size:1.4rem;}}
  .big {{font-size:1.8rem;}}
}}
</style>""", unsafe_allow_html=True)

# ---------- header + search bar ----------
st.markdown(f"""<div class="brand"><div class="logo">🧭</div><div>
<h1>SEEU Campus Route Finder</h1>
<p>Shortest walking route between {len(CG.nodes)} campus places · A* (AI) compared with BFS, DFS and Dijkstra</p>
</div></div>""", unsafe_allow_html=True)

options = sorted(CG.nodes, key=lambda n: names[n].lower())
label = lambda n: f"{ICON.get(types.get(n), '📍')}  {names[n]}"
st.session_state.setdefault("start", "J01" if "J01" in options else options[0])
st.session_state.setdefault("goal", "N05" if "N05" in options else options[1])


def swap():
    st.session_state["start"], st.session_state["goal"] = st.session_state["goal"], st.session_state["start"]


c1, cs, c2, c3 = st.columns([5, 0.7, 5, 2], vertical_alignment="bottom")
start = c1.selectbox("From", options, key="start", format_func=label)
cs.button("⇄", on_click=swap, help="Swap start and destination", width="stretch")
goal = c2.selectbox("To", options, key="goal", format_func=label)
with c3.popover("⚙️ Methods", width="stretch"):
    chosen = [a for a in ALGO if st.checkbox(f"{a} – {ROLE[a]}", value=True)]
    if CG.skipped:
        st.caption(f"{len(CG.skipped)} walkways skipped by the data checks:")
        for a, b, reason in CG.skipped:
            st.caption(f"{a} – {b}: {reason}")

# ---------- route options ----------
o1, o2, o3, o4 = st.columns([4, 4, 3, 3])
EDGE_LABEL = {}
for a, b, _ in CG.edges():
    EDGE_LABEL[f"{names[a].split(' (')[0][:28]} – {names[b].split(' (')[0][:28]}"] = (a, b)
closed_labels = o1.multiselect("🚧 Close walkways", sorted(EDGE_LABEL), placeholder="e.g. construction",
                               help="Closed walkways are not used; the route changes immediately.")
closed = [EDGE_LABEL[l] for l in closed_labels]
avoid = o2.multiselect("⛔ Avoid places", [n for n in options if n not in (start, goal)],
                       format_func=lambda n: names[n], placeholder="e.g. a crowded building",
                       help="The route will not pass through these places.")
speed_name = o3.select_slider("🚶 Walking speed", ["Slow", "Normal", "Fast"], value="Normal",
                              help="Slow 60, normal 80, fast 100 metres per minute.")
speed = {"Slow": 60, "Normal": WALK_SPEED_M_PER_MIN, "Fast": 100}[speed_name]
show_search = o4.selectbox("🔍 Show search of", ["Off"] + list(ALGO), index=0,
                           help="Highlights every place the method explored, numbered in order.")

message, results = (compare_all(CG, start, goal, chosen, closed=closed, avoid=avoid, speed=speed)
                    if chosen else ("Choose at least one method.", []))


# ---------- map ----------
NUDGE = {"N17": (-7.0, -4.1), "N18": (7.0, 4.1), "N09": (-12, 0), "N15": (8, -4)}   # drawing only
XY = {n: (CG.xy[n][0] + NUDGE.get(n, (0, 0))[0], CG.xy[n][1] + NUDGE.get(n, (0, 0))[1]) for n in CG.nodes}


def short(n):
    first = names[n].split(" ")[0]
    return first if first[0].isdigit() else names[n]


def line_xy(pairs):
    xs, ys = [], []
    for a, b in pairs:
        xs += [XY[a][0], XY[b][0], None]
        ys += [XY[a][1], XY[b][1], None]
    return xs, ys


def campus_map(results):
    fig = go.Figure()
    xs, ys = line_xy((a, b) for a, b, _ in CG.edges())
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#c9d7da", width=3),
                             hoverinfo="skip", showlegend=False))
    widths = {"DFS": 4, "BFS": 6, "Dijkstra": 11, "A*": 5}
    for r in sorted(results, key=lambda r: r["algorithm"] == "A*"):          # A* on top
        if r["path"]:
            xs, ys = line_xy(zip(r["path"], r["path"][1:]))
            fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=f"{r['algorithm']} · {r['distance_m']:.0f} m",
                                     line=dict(color=ALGO[r["algorithm"]]["hex"], width=widths[r["algorithm"]]),
                                     hoverinfo="name", legendrank={"A*": 1, "Dijkstra": 2, "BFS": 3, "DFS": 4}[r["algorithm"]]))
    others = [n for n in CG.nodes if n not in (start, goal)]
    fig.add_trace(go.Scatter(x=[XY[n][0] for n in others], y=[XY[n][1] for n in others], mode="markers+text",
                             text=[short(n) for n in others], textposition="top center",
                             textfont=dict(size=10, color=DARK),
                             marker=dict(size=10, color="white", line=dict(color=TEAL, width=2)),
                             customdata=[names[n] for n in others], hovertemplate="%{customdata}<extra></extra>",
                             showlegend=False))
    if closed:
        xs, ys = line_xy(closed)
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name="🚧 closed",
                                 line=dict(color="#d64545", width=7, dash="dot"), hoverinfo="name"))
    shown = next((r for r in results if r["algorithm"] == show_search), None)
    if shown:
        ex = [n for n in shown["explored"] if n not in (start, goal)]
        fig.add_trace(go.Scatter(x=[XY[n][0] for n in ex], y=[XY[n][1] for n in ex], mode="markers+text",
                                 text=[str(shown["explored"].index(n) + 1) for n in ex],
                                 textfont=dict(color="white", size=10),
                                 marker=dict(size=20, color=ALGO[show_search]["hex"], opacity=.9,
                                             line=dict(color="white", width=2)),
                                 name=f"🔍 {show_search} explored {shown['expanded']}",
                                 customdata=[names[n] for n in ex],
                                 hovertemplate="%{customdata} · explored as no. %{text}<extra></extra>"))
    if avoid:
        fig.add_trace(go.Scatter(x=[XY[n][0] for n in avoid], y=[XY[n][1] for n in avoid], mode="markers",
                                 marker=dict(size=22, color="rgba(214,69,69,.15)", symbol="x",
                                             line=dict(color="#d64545", width=2)),
                                 name="⛔ avoided", customdata=[names[n] for n in avoid],
                                 hovertemplate="%{customdata} (avoided)<extra></extra>"))
    for n, colour, letter in ((start, TEAL, "A"), (goal, ORANGE, "B")):
        fig.add_trace(go.Scatter(x=[XY[n][0]], y=[XY[n][1]], mode="markers+text", text=[letter],
                                 textfont=dict(color="white", size=13, family="Arial Black"),
                                 marker=dict(size=26, color=colour, line=dict(color="white", width=3)),
                                 hovertemplate=f"{names[n]}<extra></extra>", showlegend=False))
    fig.update_layout(height=580, margin=dict(l=0, r=0, t=0, b=0), plot_bgcolor="#f3f7f7",
                      paper_bgcolor="#f3f7f7", dragmode=False, hoverlabel=dict(bgcolor="white"),
                      legend=dict(orientation="h", x=0.01, y=0.01, bgcolor="rgba(255,255,255,.85)",
                                  font=dict(size=12)))
    # Fixed map of the whole campus: no zoom and no dragging
    xs_all = [x for x, _ in XY.values()]
    ys_all = [y for _, y in XY.values()]
    pad = 30
    fig.update_xaxes(visible=False, fixedrange=True,
                     range=[min(xs_all) - pad, max(xs_all) + pad])
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1,
                     range=[min(ys_all) - pad, max(ys_all) + pad])
    return fig


# ---------- result tiles ----------
if not message:
    best = min(r["distance_m"] for r in results)
    by_name = {r["algorithm"]: r for r in results}
    html = ""
    for a in ALGO:
        r = by_name.get(a)
        badge = '<span class="ai">AI</span>' if a == "A*" else ""
        if r is None:
            html += (f'<div class="tile off"><div class="bar" style="background:{ALGO[a]["hex"]}"></div>'
                     f'<div class="name">{a}{badge}</div><div class="role">{ROLE[a]}</div>'
                     f'<div class="km">–</div><div class="foot">not selected</div></div>')
            continue
        extra = r["distance_m"] - best
        pill = ('<span class="pill ok">shortest</span>' if abs(extra) < 1e-6
                else f'<span class="pill bad">+{extra:.0f} m</span>')
        html += (f'<div class="tile"><div class="bar" style="background:{ALGO[a]["hex"]}"></div>'
                 f'<div class="name" style="color:{ALGO[a]["light"]}">{a}{badge}</div><div class="role">{ROLE[a]}</div>'
                 f'<div class="km">{r["distance_m"]:.0f} m<span>{r["minutes"]} min</span></div>'
                 f'<div class="foot">{pill}{r["expanded"]} places explored</div></div>')
    st.markdown(f'<div class="tiles">{html}</div>', unsafe_allow_html=True)

left, right = st.columns([3, 2], gap="large")
with left:
    st.plotly_chart(campus_map(results), width="stretch",
                    config={"scrollZoom": False, "displayModeBar": False})
    st.caption("Places at their real Google Maps positions · tap a place for its name, "
               "tap a route in the legend to hide it")

with right:
    if message:
        st.warning(message)
    else:
        rec = next((r for r in results if r["algorithm"] == "A*"), min(results, key=lambda r: r["distance_m"]))
        steps, walked = "", 0.0
        for i, n in enumerate(rec["path"]):
            if i:
                walked += CG.weight(rec["path"][i - 1], n)
            cls = "a" if i == 0 else "b" if i == len(rec["path"]) - 1 else ""
            steps += (f'<div class="step {cls}">{ICON.get(types.get(n), "📍")} {names[n]}'
                      f'<span class="m">{walked:.0f} m</span></div>')
        st.markdown(f"""<div class="card">
          <div class="eyebrow">✅ Recommended route · {rec['algorithm']}</div>
          <div class="big">{rec['minutes']} min<span>{rec['distance_m']:.0f} m · {rec['walkways']} walkways</span></div>
          <div class="route">{names[start]} → {names[goal]}</div>
          <div class="steps">{steps}</div></div>""", unsafe_allow_html=True)

        notes = []
        if closed:
            notes.append(f"🚧 {len(closed)} walkway(s) closed")
        if avoid:
            notes.append("⛔ avoiding " + ", ".join(names[n] for n in avoid))
        if speed != WALK_SPEED_M_PER_MIN:
            notes.append(f"🚶 {speed_name.lower()} walking ({speed} m/min)")
        if notes:
            st.info(" · ".join(notes))

    # ---------- nearest ... ----------
    st.markdown(f'<div class="eyebrow" style="color:{TEAL};margin-top:18px">📍 Nearest from {names[start]}</div>',
                unsafe_allow_html=True)
    category = st.selectbox("Find the nearest", list(CATEGORIES), label_visibility="collapsed")
    near = nearest(CG, start, category, closed=closed, speed=speed)
    if not near:
        st.caption("Nothing of this kind can be reached.")
    for hit in near:
        n1, n2 = st.columns([4, 1.4], vertical_alignment="center")
        n1.markdown(f"**{hit['name']}** · {hit['distance_m']:.0f} m · {hit['minutes']} min")
        n2.button("Go", key=f"go_{hit['id']}", width="stretch",
                  on_click=lambda n=hit["id"]: st.session_state.update(goal=n))

    # ---------- how it works ----------
    with st.expander("ℹ️ How do the four methods differ?"):
        st.markdown("".join(f'<div class="method"><span class="dot" style="background:{v["hex"]}"></span>'
                            f'<div><b>{a}</b> – {v["desc"]}</div></div>' for a, v in ALGO.items()),
                    unsafe_allow_html=True)
        st.caption(f"Walking time = distance ÷ {SPEED} m/min. Outdoor walkways only – routes may include "
                   "stairs or slopes.")

st.markdown(f'<div class="appfoot">ECS-609 Introduction to AI · Blenda Fazliji · '
            f'<a href="{REPO_URL}" target="_blank">source code on GitHub</a></div>', unsafe_allow_html=True)