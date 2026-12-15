# SEEU Campus Route Finder

Finds the shortest walking route between two places on the SEEU Tetovo campus and shows the
distance and walking time (distance ÷ 80 m per minute). Users can close walkways, avoid places,
change the walking speed, see how each search method explores the campus, and find the nearest
parking, lecture hall, faculty or restaurant.
**A\*** search (informed search with a straight-line estimate) is the **AI component**;
**BFS** is the non-AI baseline; DFS and Dijkstra are extra comparisons.

ECS-609 Introduction to Artificial Intelligence · individual project · Blenda Fazliji

## Repository structure
```
src/campus_route_finder/   shared core: data loading + checks, BFS/DFS/Dijkstra/A*, input checks
frontend/app.py            Streamlit interface (uses the shared core)
experiments/               controlled experiment (741 routes) + dataset statistics and benchmark
tests/                     pytest suite; every run writes tests/results/final_test_log.csv/.md
visualization/             draws the campus graph at real positions
data/                      demonstration dataset: nodes.csv, edges.csv, edges_test.csv
docs/                      data dictionary, provenance, architecture, weekly progress
week1/ … week5/            weekly reports and test logs as submitted (history, not used by the code)
.streamlit/config.toml     app colour theme
requirements.txt           all dependencies (one install for everything)
```
The app, the experiments and the tests all import `src/campus_route_finder`, so they always
run exactly the same code. The code as it was at the end of Weeks 4 and 5 is kept with the Git
tags `week4` and `week5`. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Installation
Python 3.9 or newer. From the main project folder:
```
pip install -r requirements.txt
```
(On Windows use `py -m pip install -r requirements.txt` if `pip` is not found.)

## Running
| What | Command (from the main folder) |
|---|---|
| Web app | `streamlit run frontend/app.py` → opens http://localhost:8501 |
| Web app with the test data | `streamlit run frontend/app.py -- edges_test.csv` |
| Command line | `python -m campus_route_finder J01 N05` |
| All automated tests | `pytest -v` |
| Controlled experiment (741 routes) | `python experiments/run_experiment.py` |
| Dataset statistics + benchmark | `python experiments/dataset_and_benchmark.py` |
| Campus graph picture | `python visualization/draw_graph.py` |

Windows: put `py -m` in front (`py -m streamlit run frontend/app.py`, `py -m pytest -v`).
Google Colab: `!git clone <repo url>`, `%cd seeu-campus-route-finder`,
`!pip install -r requirements.txt`, then the commands above with `!` or `%run`.

## Demonstration dataset
`data/nodes.csv` (39 locations: 34 buildings, 2 junctions, 3 parking areas) and
`data/edges.csv` (55 walkways, 14–250 m) – data v1.2. `data/edges_test.csv` contains deliberate
problems (blocked, zero, missing and duplicate walkways) to demonstrate the data checks.
Details: [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md), [docs/PROVENANCE.md](docs/PROVENANCE.md).

Demo routes:
| From → To | IDs | Expected |
|---|---|---|
| Main entrance → 305 FCST | `J01 N05` | A* = Dijkstra = BFS 245 m (3.1 min); DFS 999 m |
| 305 FCST → LH4 | `N05 N15` | A* = Dijkstra 339 m; BFS 543 m; DFS 534 m |
| 801 → 302 | `N02 N12` | A* = Dijkstra = BFS 60 m; DFS 901 m |
| Main entrance → Main entrance | `J01 J01` | "You are already there (0 m)." |

## Final testing
`pytest -v` runs **51 automated tests** in six areas and writes the final test log to
`tests/results/final_test_log.csv` and `final_test_log.md`:

| Area | File | What is checked |
|---|---|---|
| Data integrity | `test_data_integrity.py` | unique IDs, every edge ID exists in nodes.csv, distances numeric and > 0, no duplicates, graph connected, no walkway shorter than the straight line |
| Data checks | `test_loader.py` | blocked, zero, negative, missing, duplicate, unknown-ID and self-loop walkways are skipped |
| Path-finding | `test_search.py` | named tests T01–T05; on all 741 pairs: valid routes, A* = Dijkstra, A* never expands more, BFS fewest walkways |
| Edge cases | `test_edge_cases.py` | same start/destination, unknown or empty ID, disconnected location, blocked walkway |
| User features | `test_features.py` | closed walkways (both directions, dead ends), avoided places, walking speed, search order, nearest place |
| Interface | `test_app.py` | the app shows the A* route; same start/destination warns; closing a walkway changes the route; "Go" sets the destination |

The tests also run automatically on GitHub (Actions → *tests*) after every push.

## Final KPI results (data v1.2, 741 routes)
| KPI | BFS (baseline) | DFS | Dijkstra | A* (AI) | Evidence |
|---|---|---|---|---|---|
| Shortest route found | 60.2% | 13.0% | 100% | **100%** | experiment + `test_astar_equals_dijkstra_on_all_routes` |
| Average extra distance | 34.2 m | 381.6 m | 0 m | **0 m** | experiment |
| Average locations expanded | 21.25 | 20.64 | 21.32 | **10.26** | experiment + `test_astar_never_explores_more_than_dijkstra` |
| Search time | < 0.1 ms for every method on the campus | | | | experiment (machine-dependent) |
| Invalid input handled | 4 of 4 cases | | | | `test_edge_cases.py` |
| Data checks | 6 of 6 rules | | | | `test_loader.py` |
| Route options (closed walkway, avoided place, speed, nearest) | 4 of 4 work | | | | `test_features.py`, `test_app.py` |

A* explores fewer locations than Dijkstra on 96.2% of routes (51.9% fewer in total) and never
more. Benchmark on grid maps with 4,900 locations: A* 939 vs Dijkstra 2,367 locations expanded,
both 100% correct; BFS 5%. Run the scripts in `experiments/` to reproduce all numbers.

## Defects and corrections
| # | Defect | Found by | Correction | Retest |
|---|---|---|---|---|
| D1 | Blocked, zero, missing and duplicate walkways were loaded into the graph | Week 2 manual tests | data checks in the loader | `test_loader.py` – pass |
| D2 | A* used a zero estimate, so it behaved exactly like Dijkstra | Week 4 review | straight-line estimate from lat/lon | `test_astar_never_explores_more_than_dijkstra` – pass |
| D3 | 9 walkways shorter than the straight line → A* missed the shortest route on 9 of 741 routes (+5 m) | Week 4 distance check / Week 5 experiment | data v1.1 (see PROVENANCE.md) | A* 100%; `test_no_walkway_shorter_than_straight_line` – pass |
| D4 | Copies of the code went out of sync: the app crashed with *no attribute 'straight_line'*; experiment scripts broke when moved between week folders | Week 5 manual run | one shared package `src/campus_route_finder` | `test_app.py` – pass |
| D5 | App and experiment used different BFS code (NetworkX vs own), giving different routes on ties (T02: 488 m vs 543 m) | Week 6 refactor | one BFS implementation for both | `test_bfs_uses_fewest_walkways` – pass |
| D6 | The app read any command-line argument as an edges file (crashed under pytest: `data/-q`) | Week 6 automated test | only a `.csv` argument is used | `test_app.py` – pass |
| D7 | App map needed SciPy for its layout (ModuleNotFoundError) | Week 4 manual run | real lat/lon positions, no SciPy | `test_app.py` – pass |
| D8 | New walkway Main entrance – LH3 entered as 210 m, shorter than the straight line (229.2 m); A* missed shortest routes again | Week 6 automated tests (`test_no_walkway_shorter_than_straight_line`, `test_astar_equals_dijkstra_on_all_routes`) | set to 250 m (data v1.2) | all 51 tests – pass |

## System limitations
- Small graph (39 locations): speed differences are only measurable on the synthetic benchmark grids.
- Outdoor walkways only – no stairs, slopes, indoor routes, opening hours or live closures.
- Distances measured by one person in Google Maps; 9 values were corrected to the straight-line
  distance and the Main entrance – LH3 walkway was set to 250 m – these are **not remeasured on site**.
- Walking time assumes 80 m/min for everyone.

## Incomplete or unverified
| Item | Status |
|---|---|
| Predicted walking times against real walks on campus | **Unverified** – no field measurements |
| The 9 corrected walkway lengths and Main entrance – LH3 (250 m) | **Unverified** on site (estimates) |
| User testing with students | **Not done** |
| Accessibility (avoid stairs/slopes) | **Not implemented** – stairs and slopes are not in the data; users can only avoid places by hand |
| Online deployment of the app | **Not done** – runs locally |

## Ethics and privacy
- No personal data is collected or stored: only campus locations and walkways.
- The app shows the whole route and the alternatives; the user always decides.
- Results can be wrong if the data is outdated (e.g. a closed path); the data checks and the
  `blocked` flag reduce this, but the data must be kept up to date by a person.
- Routes do not consider accessibility yet, so they may not suit wheelchair users.

## AI-use disclosure
Claude (Anthropic) was used as an AI assistant for parts of the code (shared package, search
implementations, experiment, benchmark, Streamlit app, pytest suite), for proposing the
corrected values of the 9 walkways, and for drafting documentation. I collected the coordinates
and distances, decided on the data correction, ran all experiments and tests, and checked the
results. The system itself does not use generative AI.
