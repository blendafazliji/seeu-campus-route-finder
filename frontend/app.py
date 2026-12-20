"""Campus Route Finder - Streamlit interface (Google-Maps-style layout).

Run from the main project folder:   streamlit run frontend/app.py
Test data:                           streamlit run frontend/app.py -- edges_test.csv
All route finding comes from the shared package src/campus_route_finder – the same code
that the experiments and the tests use.

Layout: on a laptop the panel (search, routes, directions) is on the left and a large map on
the right; on a phone the order is search → map → routes, like a maps app.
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

TEAL, DARK, ORANGE, BLUE = "#1e4e5c", "#143642", "#f2a541", "#1a73e8"
ALGO = {  # colour and short description for each method
    "A*":       {"hex": "#1a73e8", "desc": "AI search – adds the straight-line distance to the goal, so it heads towards it and still finds the shortest route."},
    "Dijkstra": {"hex": "#0f9d58", "desc": "Always finds the shortest route, but searches in every direction."},
    "BFS":      {"hex": "#f29900", "desc": "Non-AI baseline – fewest walkways, ignores the metres."},
    "DFS":      {"hex": "#9334e6", "desc": "Goes deep along one path first – finds a route, often a long one."},
}
ICON = {"building": "🏛️", "junction": "🔀", "parking": "🅿️"}

st.set_page_config(page_title="SEEU Campus Route Finder", page_icon="🧭", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown(f"""
<style>
#MainMenu, footer {{visibility: hidden;}}
.block-container {{padding-top: 2.8rem; padding-bottom: 1.2rem; max-width: 1500px;}}
.brand {{display:flex; align-items:center; gap:10px; margin-bottom: 10px;}}
.brand .logo {{background:{BLUE}; color:white; border-radius:50%; width:38px; height:38px; flex:none;
               display:flex; align-items:center; justify-content:center; font-size:19px;}}
.brand h1 {{font-size:1.3rem; margin:0; padding:0; color:#202124; font-weight:700;}}
.brand p {{margin:0; color:#5f6368; font-size:.82rem;}}
/* search card */
.st-key-search {{background:white; border-radius:16px; padding:12px 14px 4px;
                 box-shadow:0 1px 3px rgba(60,64,67,.3), 0 4px 8px rgba(60,64,67,.12);}}
.st-key-search label p {{font-size:.78rem; color:#5f6368;}}
/* route list (like the route alternatives in a maps app) */
.routes {{margin:14px 0 6px;}}
.rt {{display:flex; align-items:center; gap:12px; padding:11px 12px; border-radius:12px; margin-bottom:6px;
      background:white; border:1px solid #e8eaed;}}
.rt.best {{border:2px solid {BLUE}; background:#f4f8fe;}}
.rt .bar {{width:5px; align-self:stretch; border-radius:3px; flex:none;}}
.rt .who {{flex:1; min-width:0;}}
.rt .n {{font-weight:700; color:#202124; font-size:.95rem;}}
.rt .r {{color:#5f6368; font-size:.74rem;}}
.rt .t {{text-align:right; white-space:nowrap;}}
.rt .min {{font-weight:700; font-size:1.05rem; color:#202124;}}
.rt .min.green {{color:#188038;}}
.rt .m {{color:#5f6368; font-size:.78rem;}}
.ai {{background:{BLUE}; color:white; border-radius:5px; padding:0 5px; font-size:.62rem; margin-left:5px;
       vertical-align:middle; font-weight:700;}}
.pill {{display:inline-block; border-radius:999px; padding:0 7px; font-size:.7rem; font-weight:700; margin-top:2px;}}
.pill.ok {{background:#e6f4ea; color:#188038;}}
.pill.bad {{background:#fce8e6; color:#c5221f;}}
/* directions card */
.card {{background:white; border:1px solid #e8eaed; border-radius:16px; padding:16px 18px; margin-top:6px;}}
.head {{font-size:1.6rem; font-weight:700; color:#188038; line-height:1.15;}}
.head span {{font-size:1rem; color:#5f6368; font-weight:500; margin-left:6px;}}
.sub {{color:#5f6368; font-size:.85rem; margin:2px 0 10px;}}
.step {{display:flex; align-items:center; gap:10px; padding:6px 0 6px 18px; position:relative;
        border-left:3px dotted {BLUE}; margin-left:8px; font-size:.92rem; color:#202124;}}
.step::before {{content:""; position:absolute; left:-8px; width:13px; height:13px; border-radius:50%;
        background:white; border:3px solid #5f6368;}}
.step.a::before {{background:white; border-color:{TEAL};}}
.step.b::before {{background:#d93025; border-color:#d93025;}}
.step .d {{margin-left:auto; color:#80868b; font-size:.78rem; white-space:nowrap; padding-left:8px;}}
.method {{display:flex; gap:10px; padding:5px 0; font-size:.86rem; color:#3c4043;}}
.method .dot {{width:11px; height:11px; border-radius:50%; flex:none; margin-top:5px;}}
.sect {{font-size:.72rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:#5f6368;
        margin-top:16px;}}
.appfoot {{color:#9aa0a6; font-size:.75rem; text-align:center; margin-top:16px;}}
.appfoot a {{color:{BLUE};}}
.st-key-map_mobile {{display:none;}}
@media (max-width: 640px) {{
  .block-container {{padding-top: 2.2rem; padding-left: .6rem; padding-right: .6rem;}}
  .brand h1 {{font-size:1.1rem;}}
  .brand p {{display:none;}}
  .st-key-map_desktop {{display:none;}}
  .st-key-map_mobile {{display:block; margin:10px -0.6rem 0;}}
  /* keep the Swap / Methods / Options buttons in one row on a phone */
  .st-key-chips [data-testid="stHorizontalBlock"] {{flex-direction:row !important; flex-wrap:nowrap !important; gap:6px;}}
  .st-key-chips [data-testid="stColumn"] {{width:auto !important; flex:1 1 0 !important; min-width:0 !important;}}
  .st-key-chips button {{padding-left:4px; padding-right:4px;}}
  .rt {{padding:10px;}}
  [class*="st-key-near_"] [data-testid="stHorizontalBlock"] {{flex-direction:row !important; flex-wrap:nowrap !important;}}
  [class*="st-key-near_"] [data-testid="stColumn"] {{width:auto !important; min-width:0 !important;}}
}}
</style>""", unsafe_allow_html=True)

st.markdown("""<div class="brand"><div class="logo">🧭</div><div>
<h1>SEEU Campus Route Finder</h1>
<p>Shortest walking route on campus · A* (AI) compared with BFS, DFS and Dijkstra</p>
</div></div>""", unsafe_allow_html=True)

options = sorted(CG.nodes, key=lambda n: names[n].lower())
label = lambda n: f"{ICON.get(types.get(n), '📍')}  {names[n]}"
st.session_state.setdefault("start", "J01" if "J01" in options else options[0])
st.session_state.setdefault("goal", "N05" if "N05" in options else options[1])


def swap():
    st.session_state["start"], st.session_state["goal"] = st.session_state["goal"], st.session_state["start"]


EDGE_LABEL = {}
for a, b, _ in CG.edges():
    EDGE_LABEL[f"{names[a].split(' (')[0][:28]} – {names[b].split(' (')[0][:28]}"] = (a, b)

panel, mapcol = st.columns([2, 3], gap="large")

# ---------- search card ----------
with panel:
    with st.container(key="search"):
        start = st.selectbox("From", options, key="start", format_func=label)
        goal = st.selectbox("To", options, key="goal", format_func=label)
        with st.container(key="chips"):
            b1, b2, b3 = st.columns(3)
            b1.button("⇅ Swap", on_click=swap, help="Swap start and destination", width="stretch")
            with b2.popover("⚙️ Methods", width="stretch"):
                chosen = [a for a in ALGO if st.checkbox(f"{a} – {ROLE[a]}", value=True)]
                if CG.skipped:
                    st.caption(f"{len(CG.skipped)} walkways skipped by the data checks:")
                    for a, b, reason in CG.skipped:
                        st.caption(f"{a} – {b}: {reason}")
            with b3.popover("🛠️ Options", width="stretch"):
                closed_labels = st.multiselect("🚧 Close walkways", sorted(EDGE_LABEL), placeholder="e.g. construction",
                                               help="Closed walkways are not used; the route changes immediately.")
                avoid = st.multiselect("⛔ Avoid places", [n for n in options if n not in (start, goal)],
                                       format_func=lambda n: names[n], placeholder="e.g. a crowded building",
                                       help="The route will not pass through these places.")
                speed_name = st.select_slider("🚶 Walking speed", ["Slow", "Normal", "Fast"], value="Normal",
                                              help="Slow 60, normal 80, fast 100 metres per minute.")
                show_search = st.selectbox("🔍 Show search of", ["Off"] + list(ALGO), index=0,
                                           help="Highlights every place the method explored, numbered in order.")

closed = [EDGE_LABEL[l] for l in closed_labels]
speed = {"Slow": 60, "Normal": WALK_SPEED_M_PER_MIN, "Fast": 100}[speed_name]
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


def campus_map(results, height):
    fig = go.Figure()
    xs, ys = line_xy((a, b) for a, b, _ in CG.edges())
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="white", width=7),
                             hoverinfo="skip", showlegend=False))                  # road look
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#dadce0", width=1),
                             hoverinfo="skip", showlegend=False))
    widths = {"DFS": 4, "BFS": 5, "Dijkstra": 9, "A*": 5}
    for r in sorted(results, key=lambda r: r["algorithm"] == "A*"):          # A* on top
        if r["path"]:
            xs, ys = line_xy(zip(r["path"], r["path"][1:]))
            fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=f"{r['algorithm']} · {r['distance_m']:.0f} m",
                                     line=dict(color=ALGO[r["algorithm"]]["hex"], width=widths[r["algorithm"]]),
                                     opacity=1 if r["algorithm"] == "A*" else .75,
                                     hoverinfo="name", legendrank={"A*": 1, "Dijkstra": 2, "BFS": 3, "DFS": 4}[r["algorithm"]]))
    others = [n for n in CG.nodes if n not in (start, goal)]
    fig.add_trace(go.Scatter(x=[XY[n][0] for n in others], y=[XY[n][1] for n in others], mode="markers+text",
                             text=[short(n) for n in others], textposition="top center",
                             textfont=dict(size=10, color="#3c4043"),
                             marker=dict(size=9, color=[("#5f6368" if types[n] == "parking" else "#9aa0a6")
                                                        for n in others], line=dict(color="white", width=1.5)),
                             customdata=[names[n] for n in others], hovertemplate="%{customdata}<extra></extra>",
                             showlegend=False))
    if closed:
        xs, ys = line_xy(closed)
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name="🚧 closed",
                                 line=dict(color="#d93025", width=6, dash="dot"), hoverinfo="name"))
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
                                 marker=dict(size=22, color="rgba(217,48,37,.15)", symbol="x",
                                             line=dict(color="#d93025", width=2)),
                                 name="⛔ avoided", customdata=[names[n] for n in avoid],
                                 hovertemplate="%{customdata} (avoided)<extra></extra>"))
    # start = white circle with dark ring, destination = red pin (like a maps app)
    fig.add_trace(go.Scatter(x=[XY[start][0]], y=[XY[start][1]], mode="markers",
                             marker=dict(size=18, color="white", line=dict(color=TEAL, width=5)),
                             hovertemplate=f"Start: {names[start]}<extra></extra>", showlegend=False))
    fig.add_trace(go.Scatter(x=[XY[goal][0]], y=[XY[goal][1]], mode="markers+text", text=["📍"],
                             textposition="top center", textfont=dict(size=26),
                             marker=dict(size=10, color="#d93025", line=dict(color="white", width=2)),
                             hovertemplate=f"Destination: {names[goal]}<extra></extra>", showlegend=False))
    xs_all = [x for x, _ in XY.values()]
    ys_all = [y for _, y in XY.values()]
    pad = 30
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=0, b=0), plot_bgcolor="#e8f0e8",
                      paper_bgcolor="#e8f0e8", dragmode=False, hoverlabel=dict(bgcolor="white"),
                      legend=dict(orientation="h", x=0.01, y=0.01, bgcolor="rgba(255,255,255,.9)",
                                  font=dict(size=11)))
    fig.update_xaxes(visible=False, fixedrange=True, range=[min(xs_all) - pad, max(xs_all) + pad])
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1,
                     range=[min(ys_all) - pad, max(ys_all) + pad])
    return fig


MAP_CONFIG = {"scrollZoom": False, "displayModeBar": False}
with mapcol:      # laptop: large map on the right (hidden on a phone)
    with st.container(key="map_desktop"):
        st.plotly_chart(campus_map(results, 760), width="stretch", config=MAP_CONFIG, key="chart_desktop")

with panel:
    with st.container(key="map_mobile"):   # phone: map right under the search card
        st.plotly_chart(campus_map(results, 470), width="stretch", config=MAP_CONFIG, key="chart_mobile")

    # ---------- routes of the four methods ----------
    if message:
        st.warning(message)
    else:
        best = min(r["distance_m"] for r in results)
        by_name = {r["algorithm"]: r for r in results}
        html = ""
        for a in ALGO:
            r = by_name.get(a)
            if r is None:
                continue
            badge = '<span class="ai">AI</span>' if a == "A*" else ""
            extra = r["distance_m"] - best
            pill = ('<span class="pill ok">shortest</span>' if abs(extra) < 1e-6
                    else f'<span class="pill bad">+{extra:.0f} m</span>')
            html += (f'<div class="rt{" best" if a == "A*" else ""}"><div class="bar" style="background:{ALGO[a]["hex"]}"></div>'
                     f'<div class="who"><div class="n">{a}{badge}</div><div class="r">{ROLE[a]} · {r["expanded"]} places explored</div></div>'
                     f'<div class="t"><div class="min{" green" if abs(extra) < 1e-6 else ""}">{r["minutes"]} min</div>'
                     f'<div class="m">{r["distance_m"]:.0f} m</div>{pill}</div></div>')
        st.markdown(f'<div class="routes">{html}</div>', unsafe_allow_html=True)

        # ---------- directions of the recommended route ----------
        rec = next((r for r in results if r["algorithm"] == "A*"), min(results, key=lambda r: r["distance_m"]))
        steps, walked = "", 0.0
        for i, n in enumerate(rec["path"]):
            if i:
                walked += CG.weight(rec["path"][i - 1], n)
            cls = "a" if i == 0 else "b" if i == len(rec["path"]) - 1 else ""
            steps += (f'<div class="step {cls}">{ICON.get(types.get(n), "📍")} {names[n]}'
                      f'<span class="d">{walked:.0f} m</span></div>')
        st.markdown(f"""<div class="card">
          <div class="sect" style="margin-top:0">✅ Recommended route · {rec['algorithm']}</div>
          <div class="head">{rec['minutes']} min<span>({rec['distance_m']:.0f} m · {rec['walkways']} walkways)</span></div>
          <div class="sub">{names[start]} → {names[goal]}</div>
          {steps}</div>""", unsafe_allow_html=True)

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
    st.markdown(f'<div class="sect">📍 Nearest from {names[start]}</div>', unsafe_allow_html=True)
    category = st.selectbox("Find the nearest", list(CATEGORIES), label_visibility="collapsed")
    near = nearest(CG, start, category, closed=closed, speed=speed)
    if not near:
        st.caption("Nothing of this kind can be reached.")
    for hit in near:
        with st.container(key=f"near_{hit['id']}"):
            n1, n2 = st.columns([4, 1.3], vertical_alignment="center")
            n1.markdown(f"**{hit['name']}** · {hit['distance_m']:.0f} m · {hit['minutes']} min")
            n2.button("Go", key=f"go_{hit['id']}", width="stretch",
                      on_click=lambda n=hit["id"]: st.session_state.update(goal=n))

    # ---------- how it works ----------
    with st.expander("ℹ️ How do the four methods differ?"):
        st.markdown("".join(f'<div class="method"><span class="dot" style="background:{v["hex"]}"></span>'
                            f'<div><b>{a}</b> – {v["desc"]}</div></div>' for a, v in ALGO.items()),
                    unsafe_allow_html=True)
        st.caption(f"Walking time = distance ÷ {SPEED} m/min. Places at their real Google Maps positions. "
                   "Outdoor walkways only – routes may include stairs or slopes.")

st.markdown(f'<div class="appfoot">ECS-609 Introduction to AI · Blenda Fazliji · '
            f'<a href="{REPO_URL}" target="_blank">source code on GitHub</a></div>', unsafe_allow_html=True)