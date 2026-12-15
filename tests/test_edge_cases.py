"""Path-finding edge cases: same start and destination, unknown IDs, disconnected locations."""
import pandas as pd
import pytest

from campus_route_finder import ALGORITHMS, build_graph, check_input, compare_all


@pytest.fixture(scope="module")
def split_campus(tables):
    """Campus with one extra location (X99) that has no walkways."""
    nodes, edges = tables
    extra = pd.DataFrame([{"id": "X99", "name": "Test node", "type": "building",
                           "notes": "", "lat": 41.9890, "lon": 20.9600}])
    return build_graph(pd.concat([nodes, extra], ignore_index=True), edges)


def test_same_start_and_destination(campus):
    """Same start and destination gives "You are already there (0 m)." and no search."""
    message, results = compare_all(campus, "J01", "J01")
    assert message == "You are already there (0 m)." and results == []


@pytest.mark.parametrize("start,goal", [("N99", "J01"), ("J01", "N99"), ("", "J01")])
def test_unknown_location(campus, start, goal):
    """An unknown or empty location ID gives "Error: location not found."."""
    assert check_input(campus, start, goal) == "Error: location not found."


def test_disconnected_location_has_no_route(split_campus):
    """A location without walkways gives "No route found." and every method returns no path."""
    assert split_campus.connected_groups() == 2
    assert check_input(split_campus, "J01", "X99") == "No route found."
    for name, algo in ALGORITHMS.items():
        assert algo(split_campus, "J01", "X99").path is None, name


def test_route_ignores_blocked_walkway(tables):
    """When a walkway is blocked, routes avoid it and A* still matches Dijkstra."""
    nodes, edges = tables
    e = edges.copy()
    e.loc[(e["from"] == "N04") & (e["to"] == "J02"), "blocked"] = True   # close 814 - Roundabout
    g = build_graph(nodes, e)
    _, results = compare_all(g, "J01", "N05", ("Dijkstra", "A*"))
    for r in results:
        assert ("N04", "J02") not in zip(r["path"], r["path"][1:])
    assert results[0]["distance_m"] == results[1]["distance_m"] > 245


def test_valid_input_returns_all_four_methods(campus):
    """A valid request returns a result for BFS, DFS, Dijkstra and A*."""
    message, results = compare_all(campus, "J01", "N05")
    assert message is None and [r["algorithm"] for r in results] == ["BFS", "DFS", "Dijkstra", "A*"]
