"""Campus Route Finder – shared core used by the app, the experiments and the tests.

    from campus_route_finder import load_campus, find_route, compare_all
"""
from .data import CampusGraph, WALK_SPEED_M_PER_MIN, DATA_DIR, load_campus, build_graph
from .search import ALGORITHMS, ROLE, SearchResult, bfs, dfs, dijkstra, astar, distances_from
from .routing import CATEGORIES, check_input, find_route, compare_all, nearest, walking_minutes

__all__ = ["CampusGraph", "WALK_SPEED_M_PER_MIN", "DATA_DIR", "load_campus", "build_graph",
           "ALGORITHMS", "ROLE", "SearchResult", "bfs", "dfs", "dijkstra", "astar",
           "check_input", "find_route", "compare_all", "walking_minutes",
           "distances_from", "nearest", "CATEGORIES"]
