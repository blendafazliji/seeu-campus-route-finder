"""The data checks in the loader, using data/edges_test.csv (Week 2 test data with problems)
and small temporary files."""
import pandas as pd

from campus_route_finder import build_graph


def reasons(graph):
    return {(a, b): r for a, b, r in graph.skipped}


def test_blocked_walkway_is_skipped(test_campus):
    """A walkway with blocked = TRUE is not used (N03-N04)."""
    assert reasons(test_campus)[("N03", "N04")] == "blocked"
    assert all(nb != "N04" for nb, _ in test_campus.adj["N03"])


def test_zero_distance_is_skipped(test_campus):
    """A walkway with distance 0 is not used (N07-N08)."""
    assert reasons(test_campus)[("N07", "N08")] == "zero or negative distance"


def test_missing_distance_is_skipped(test_campus):
    """A walkway without a distance is not used (N09-N10)."""
    assert reasons(test_campus)[("N09", "N10")] == "missing distance"


def test_duplicate_keeps_first_walkway(test_campus):
    """A duplicate walkway is skipped and the first one is kept (J01-N03: 100 m, not 50 m)."""
    assert reasons(test_campus)[("J01", "N03")] == "duplicate walkway"
    assert test_campus.weight("J01", "N03") == 100


def test_unknown_location_id_is_skipped(tables):
    """A walkway to an ID that is not in nodes.csv is not used."""
    nodes, _ = tables
    edges = pd.DataFrame([["J01", "X99", 50, False], ["J01", "N03", 130, False]],
                         columns=["from", "to", "distance_m", "blocked"])
    g = build_graph(nodes, edges)
    assert ("J01", "X99", "unknown location ID") in g.skipped
    assert "X99" not in g


def test_negative_distance_and_self_loop_are_skipped(tables):
    """A negative distance and a walkway from a place to itself are not used."""
    nodes, _ = tables
    edges = pd.DataFrame([["J01", "N03", -5, False], ["N03", "N03", 10, False]],
                         columns=["from", "to", "distance_m", "blocked"])
    g = build_graph(nodes, edges)
    assert len(g.skipped) == 2 and not list(g.edges())


def test_consistent_variant_raises_short_walkways(tables):
    """In the consistent variant a walkway shorter than the straight line is raised to it."""
    nodes, _ = tables
    edges = pd.DataFrame([["N13", "N14", 30, False]], columns=["from", "to", "distance_m", "blocked"])
    g = build_graph(nodes, edges, consistent=True)
    assert g.raised and g.raised[0][3] == 63 and g.weight("N13", "N14") == 63
