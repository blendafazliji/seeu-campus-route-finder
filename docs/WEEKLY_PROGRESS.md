# Weekly progress (Weeks 1–5)

Short Markdown summary of each checkpoint. The full weekly reports, test logs and slides of
each week are kept unchanged in the folders `week1/` – `week5/` (they describe the project at
that time). The code as it was at the end of Weeks 4 and 5 is preserved with the Git tags
`week4` and `week5`; the current code and results are in `src/`, `experiments/` and `tests/`.

## Week 1 – Project definition
Problem: new students and visitors do not know the shortest walking route between campus
buildings. Plan: model the campus as a graph; BFS as the non-AI baseline, A* as the AI
component (informed search); walking time = distance ÷ 80 m/min.

## Week 2 – Data and data checks
Data v0: 20 locations, 23 walkways (distances estimated from a map photo), data dictionary.
Loader checks for unknown ID, missing, zero/negative, blocked and duplicate walkways, tested
with `data/edges_test.csv`. Result: all four problem rows were skipped with a message.

## Week 3 – Working prototype
BFS, Dijkstra and A* (NetworkX), named tests T01–T05, invalid-input tests (unknown ID, same
start and destination, unreachable location), first Streamlit interface, architecture diagram.

## Week 4 – Data v1 and evaluation
39 locations with Google Maps coordinates, 54 measured walkways, DFS added, A* with the
straight-line estimate, graph drawn at real positions. Distance check: 45 of 54 walkways
consistent. Evaluation on all 741 pairs (as measured): A* 98.8% shortest, BFS 61.4%.

## Week 5 – Controlled experiment
Same graph, routes and metrics for every method; two data versions. Fixing the 9 inconsistent
walkways (data v1.1, see PROVENANCE.md) raised A* from 98.8% to 100%. A* explores 51.8% fewer
locations than Dijkstra. Dataset statistics and a benchmark on grid maps up to 4,900
locations (A* 939 vs Dijkstra 2,367 expanded). Streamlit app redesigned.

## Week 6 – Final version (this repository)
Professor feedback implemented: one shared package `src/campus_route_finder`, automated
pytest suite (51 tests) replacing the manual CSV test logs, data v1.2 (new walkway Main
entrance – LH3, 250 m), root `requirements.txt`, obsolete
files removed, documentation in Markdown. New app design (map-first with algorithm tiles) and
user features: close walkways, avoid places, walking speed, show the search of each method,
nearest place. See the README for final results, defects and limitations.
