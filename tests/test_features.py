"""User features: closed walkways, avoided places, walking speed, search order, nearest place."""
import pytest

from campus_route_finder import CATEGORIES, compare_all, dijkstra, find_route, nearest


def test_closed_walkway_gives_new_route(campus):
    """Closing 814 – Roundabout changes Main entrance → 305 from 245 m to a 367 m detour."""
    _, results = compare_all(campus, "J01", "N05", ("Dijkstra", "A*"), closed=[("N04", "J02")])
    for r in results:
        assert r["distance_m"] == 367
        assert {"N04", "J02"} not in [set(p) for p in zip(r["path"], r["path"][1:])]


def test_closed_walkway_direction_does_not_matter(campus):
    """A closed walkway is closed in both directions (814 – Roundabout = Roundabout – 814)."""
    a = compare_all(campus, "J01", "N05", ("A*",), closed=[("N04", "J02")])[1][0]
    b = compare_all(campus, "J01", "N05", ("A*",), closed=[("J02", "N04")])[1][0]
    assert a["path"] == b["path"]


def test_closing_the_only_walkway_gives_no_route(campus):
    """Closing the only walkway to a dead end (Roundabout – 813) gives "No route found."."""
    message, results = compare_all(campus, "J01", "N20", closed=[("J02", "N20")])
    assert message == "No route found." and results == []


def test_avoided_place_is_not_on_the_route(campus):
    """An avoided place (814) never appears on the route, and A* still equals Dijkstra."""
    _, results = compare_all(campus, "J01", "N05", ("Dijkstra", "A*"), avoid=["N04"])
    assert all("N04" not in r["path"] for r in results)
    assert results[0]["distance_m"] == results[1]["distance_m"]


def test_start_and_destination_cannot_be_avoided(campus):
    """Avoiding the start or destination is ignored, so a route is still found."""
    message, results = compare_all(campus, "J01", "N05", ("A*",), avoid=["J01", "N05"])
    assert message is None and results[0]["distance_m"] == 245


@pytest.mark.parametrize("speed,minutes", [(60, 4.1), (80, 3.1), (100, 2.5)])
def test_walking_speed_changes_time(campus, speed, minutes):
    """Walking time follows the chosen speed (245 m: slow 4.1, normal 3.1, fast 2.5 min)."""
    assert find_route(campus, "A*", "J01", "N05", speed=speed)["minutes"] == minutes


def test_search_order_is_recorded(campus):
    """Each result lists the places the method explored, starting at the start and ending at the goal."""
    for algo in ("BFS", "DFS", "Dijkstra", "A*"):
        r = find_route(campus, algo, "J01", "N05")
        assert r["explored"][0] == "J01" and r["explored"][-1] == "N05"
        assert len(r["explored"]) == r["expanded"] == len(set(r["explored"]))


def test_nearest_parking_from_main_entrance(campus):
    """The nearest parking from the Main entrance is Parking 1 (40 m), then Parking 2 and 3."""
    hits = nearest(campus, "J01", "Parking")
    assert [h["name"] for h in hits] == ["Parking 1", "Parking 2", "Parking 3"]
    assert hits[0]["distance_m"] == 40


def test_nearest_matches_shortest_route(campus):
    """Every "nearest" distance equals the shortest route found by Dijkstra."""
    for category in CATEGORIES:
        for hit in nearest(campus, "N05", category):
            assert hit["distance_m"] == campus.path_length(dijkstra(campus, "N05", hit["id"]).path)


def test_nearest_respects_closed_walkways(campus):
    """With Main entrance – Parking 1 closed, no nearest distance gets shorter."""
    open_ = {h["id"]: h["distance_m"] for h in nearest(campus, "J01", "Parking")}
    closed = {h["id"]: h["distance_m"] for h in nearest(campus, "J01", "Parking", closed=[("J01", "P01")])}
    assert all(closed[n] >= open_[n] for n in closed)
