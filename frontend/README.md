# Frontend – Streamlit interface

A web interface for the **SEEU Campus Route Finder**. The user chooses where they start and where they want to go, and the app shows the recommended walking route, the distance and the walking time, and compares the four search algorithms on the real campus map.

The app uses the same graph, data checks, input validation and A* estimate as `route_finder1.py` in the main folder, so the search logic is not duplicated.

## Features
- **Plan your walk** (sidebar): choose *From* and *To* by name (🏛️ buildings, 🔀 junctions, 🅿️ parking) and which algorithms to compare.
- **Recommended route**: the A* route with distance, walking time (distance ÷ 80 m/min) and number of walkways.
- **Map**: the campus graph drawn at real positions (latitude/longitude), with start **A**, destination **B** and each algorithm's route in its own colour. A card per algorithm shows its distance and whether it is the shortest route or how many metres longer.
- **Directions**: step-by-step list of places on the route with the distance walked so far.
- **Compare algorithms**: table and bar chart of distance, walking time, walkways and extra metres for each algorithm.
- **Input checks**: same start and destination, unknown location or no route give a clear message instead of an error.

| Algorithm | Role |
|---|---|
| A* | AI component – shortest distance, guided by the straight-line distance to the goal |
| Dijkstra | Shortest distance, no estimate |
| BFS | Non-AI baseline – fewest walkways, ignores metres |
| DFS | Uninformed – goes deep along one path first |

## Files
- `app.py` – the Streamlit app
- `requirements.txt` – Python packages needed
- `../.streamlit/config.toml` – colour theme (SEEU teal); optional, the app also works without it

## Run
From the **main project folder** (not from inside `frontend/`):

```
pip install -r frontend/requirements.txt
streamlit run frontend/app.py
```

On Windows, if `streamlit` is not recognised:

```
py -m pip install -r frontend/requirements.txt
py -m streamlit run frontend/app.py
```

The app opens in the browser at `http://localhost:8501`. Stop it with `Ctrl + C` in the terminal.

To load the Week 2 test data (blocked, zero, missing and duplicate walkways) instead of the real data:

```
py -m streamlit run frontend/app.py -- edges_test.csv
```

## What to try
| From → To | Result |
|---|---|
| Main entrance → 305 FCST | A*, Dijkstra and BFS 225 m; DFS 999 m (+774 m) |
| 305 FCST → LH4 | A* and Dijkstra 333 m; BFS 488 m; DFS 473 m |
| 801 Student Services → 302 | A*, Dijkstra and BFS 60 m; DFS 848 m |
| Main entrance → Main entrance | Warning: "You are already there (0 m)." |
