# Architecture

All route finding lives in one shared package, so the app, the experiments and the tests always
run exactly the same code.

```mermaid
flowchart LR
    D[(data/nodes.csv<br>data/edges.csv)] --> L[data.py<br>load + data checks<br>lat/lon → metres]
    subgraph src/campus_route_finder
      L --> S[search.py<br>BFS · DFS · Dijkstra · A*]
      L --> R[routing.py<br>check_input · find_route · compare_all]
      S --> R
    end
    R --> A[frontend/app.py<br>Streamlit interface]
    R --> C[python -m campus_route_finder<br>command line]
    S --> E[experiments/<br>run_experiment.py<br>dataset_and_benchmark.py]
    L --> V[visualization/draw_graph.py]
    R --> T[tests/ – pytest]
    S --> T
    T --> TL[tests/results/<br>final_test_log.csv/.md]
    E --> ER[experiments/results/]
```

| Module | Responsibility |
|---|---|
| `data.py` | `load_campus()`, `build_graph()`: read the CSV files, apply the data checks, convert coordinates, straight-line distance (A* estimate) |
| `search.py` | `bfs`, `dfs`, `dijkstra`, `astar`: each returns the route, the number of expanded locations and their order; Dijkstra and A* share one engine (`_best_first`); `distances_from()` for "nearest" |
| `routing.py` | `check_input()` (unknown ID, same start/destination, no route), `find_route()`, `compare_all()` (with closed walkways, avoided places and walking speed), `nearest()` |
| `__main__.py` | command line: `python -m campus_route_finder J01 N05` |
