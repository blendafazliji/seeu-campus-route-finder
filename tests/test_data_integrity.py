"""Graph integrity of the real dataset (data/nodes.csv + data/edges.csv)."""
import pandas as pd


def test_nodes_have_required_columns_and_unique_ids(tables):
    """nodes.csv has id, name, type, lat, lon and every ID is unique."""
    nodes, _ = tables
    assert {"id", "name", "type", "lat", "lon"} <= set(nodes.columns)
    assert nodes["id"].is_unique


def test_node_types_and_coordinates_are_valid(tables):
    """Every location has a known type and coordinates on the SEEU campus."""
    nodes, _ = tables
    assert set(nodes["type"]) <= {"building", "junction", "parking"}
    assert nodes["lat"].between(41.98, 41.995).all() and nodes["lon"].between(20.95, 20.97).all()


def test_edge_ids_exist_in_nodes(tables):
    """Every from/to ID in edges.csv exists in nodes.csv."""
    nodes, edges = tables
    unknown = (set(edges["from"]) | set(edges["to"])) - set(nodes["id"])
    assert not unknown, f"unknown IDs in edges.csv: {unknown}"


def test_edge_weights_are_valid(tables):
    """Every walkway has a numeric distance greater than 0."""
    _, edges = tables
    d = pd.to_numeric(edges["distance_m"], errors="coerce")
    assert d.notna().all(), "missing or non-numeric distance"
    assert (d > 0).all(), "zero or negative distance"


def test_blocked_values_are_true_or_false(tables):
    """The blocked column only contains TRUE or FALSE."""
    _, edges = tables
    assert set(edges["blocked"].astype(str).str.upper()) <= {"TRUE", "FALSE"}


def test_no_duplicate_or_self_walkways(tables):
    """No walkway appears twice (in either direction) and none connects a place to itself."""
    _, edges = tables
    pairs = edges.apply(lambda r: tuple(sorted((r["from"], r["to"]))), axis=1)
    assert not pairs.duplicated().any()
    assert (edges["from"] != edges["to"]).all()


def test_no_walkway_skipped_when_loading(campus):
    """Loading the real data skips no walkway (all data checks pass)."""
    assert campus.skipped == []


def test_graph_is_connected(campus):
    """Every location can be reached from every other location (1 connected group)."""
    assert campus.connected_groups() == 1


def test_no_walkway_shorter_than_straight_line(campus):
    """No walkway is shorter than the straight line between its points (regression test for the Week 5 fix)."""
    bad = [(a, b, w, round(campus.straight_line(a, b), 1))
           for a, b, w in campus.edges() if w < campus.straight_line(a, b)]
    assert not bad, f"inconsistent walkways: {bad}"


def test_dataset_size(campus):
    """The demonstration dataset has 39 locations and 55 walkways."""
    assert len(campus.nodes) == 39
    assert sum(1 for _ in campus.edges()) == 55
