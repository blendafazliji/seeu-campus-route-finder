# Frontend – Streamlit interface

Web interface of the Campus Route Finder. All route finding comes from the shared package
`src/campus_route_finder` (the same code as the experiments and the tests).

## Run (from the main project folder)
```
pip install -r requirements.txt
streamlit run frontend/app.py
```
Windows: `py -m streamlit run frontend/app.py`. Opens http://localhost:8501; stop with Ctrl + C.
With the test data: `streamlit run frontend/app.py -- edges_test.csv` (skipped walkways are
listed in the sidebar).

## Features
- **Search bar**: From / To by name (🏛️ buildings, 🔀 junctions, 🅿️ parking); the route updates
  immediately. **⚙️ Methods** chooses which algorithms to compare (and lists walkways skipped by
  the data checks when test data is loaded).
- **Map** (main area): the campus at its real Google Maps positions with start **A**, destination
  **B** and each method's route in its own colour. Scroll to zoom, drag to move, hover a place
  for its name, click a route in the legend to hide it.
- **Recommended route** card: the A* route with walking time, distance, walkways and
  step-by-step directions with the distance walked so far.
- **Route options** under the search bar:
  - 🚧 **Close walkways** (e.g. construction) – the route changes immediately; closed walkways are red on the map.
  - ⛔ **Avoid places** – the route does not pass through them (marked ✕ on the map).
  - 🚶 **Walking speed** – slow 60, normal 80, fast 100 m/min; all walking times update.
  - 🔍 **Show search of** A*, Dijkstra, BFS or DFS – numbers every place the method explored, in order,
    so you can see that A* heads for the goal while Dijkstra spreads in every direction.
- **⇄** swaps start and destination.
- **📍 Nearest from …**: the closest parking, lecture hall, faculty, restaurant or student service by
  walking distance; **Go** makes it the destination.
- **4 algorithm tiles** (A*, Dijkstra, BFS, DFS): distance, walking time, "shortest" or "+… m",
  and how many places each method explored.
- Input checks: same start and destination, unknown location or no route show a message.

Tested automatically by `tests/test_app.py`.
