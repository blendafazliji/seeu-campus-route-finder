"""Path-finding on the real campus: named tests and checks over all 741 routes."""
import itertools

import pytest

from campus_route_finder import ALGORITHMS, astar, bfs, dfs, dijkstra, find_route

# (start, goal): shortest distance in metres (data v1.1), confirmed by the Week 5 experiment
NAMED = {"T01": ("J01", "N05", 245), "T02": ("N05", "N15", 339), "T03": ("J02", "N13", 361),
         "T04": ("J01", "N10", 574), "T05": ("N02", "N12", 60)}


@pytest.fixture(scope="module")
def pairs(campus):
    return list(itertools.combinations(campus.nodes, 2))


@pytest.mark.parametrize("test_id", NAMED)
def test_named_route_is_shortest(campus, test_id):
    """Named tests T01–T05: Dijkstra and A* return the expected shortest distance."""
    s, t, expected = NAMED[test_id]
    for algo in ("Dijkstra", "A*"):
        assert find_route(campus, algo, s, t)["distance_m"] == expected


def test_every_method_returns_a_valid_route(campus, pairs):
    """All 4 methods return a route on all 741 pairs that starts, ends and moves only along walkways."""
    for s, t in pairs:
        for name, algo in ALGORITHMS.items():
            p = algo(campus, s, t).path
            assert p[0] == s and p[-1] == t, (name, s, t)
            campus.path_length(p)          # raises if two steps are not connected


def test_astar_equals_dijkstra_on_all_routes(campus, pairs):
    """A* finds the same shortest distance as Dijkstra on all 741 routes (KPI: 100%)."""
    for s, t in pairs:
        assert campus.path_length(astar(campus, s, t).path) == campus.path_length(dijkstra(campus, s, t).path)


def test_astar_never_explores_more_than_dijkstra(campus, pairs):
    """A* expands at most as many locations as Dijkstra on every route."""
    for s, t in pairs:
        assert astar(campus, s, t).expanded <= dijkstra(campus, s, t).expanded


def test_bfs_uses_fewest_walkways(campus, pairs):
    """BFS never uses more walkways than the shortest-distance route (it minimises steps)."""
    for s, t in pairs:
        assert len(bfs(campus, s, t).path) <= len(dijkstra(campus, s, t).path)


def test_no_method_is_shorter_than_dijkstra(campus, pairs):
    """No method returns a route shorter than Dijkstra's (Dijkstra is the reference)."""
    for s, t in pairs:
        best = campus.path_length(dijkstra(campus, s, t).path)
        for algo in (bfs, dfs, astar):
            assert campus.path_length(algo(campus, s, t).path) >= best - 1e-9


def test_walking_time_uses_80_m_per_min(campus):
    """Walking time = distance ÷ 80 m per minute (T01: 245 m = 3.1 min)."""
    assert find_route(campus, "A*", "J01", "N05")["minutes"] == 3.1
