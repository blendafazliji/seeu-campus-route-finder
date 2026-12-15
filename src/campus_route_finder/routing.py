"""What the app and the command line use: input checks and route results."""
from .data import WALK_SPEED_M_PER_MIN
from .search import ALGORITHMS, distances_from, _path

# "Nearest ..." categories: name -> test on (id, name, type)
CATEGORIES = {
    "Parking": lambda i, name, t: t == "parking",
    "Lecture hall": lambda i, name, t: name.startswith("LH"),
    "Faculty": lambda i, name, t: "Faculty" in name,
    "Restaurant": lambda i, name, t: "Restaurant" in name,
    "Student services": lambda i, name, t: "Student" in name,
}


def walking_minutes(metres, speed=WALK_SPEED_M_PER_MIN):
    return round(metres / speed, 1)


def check_input(graph, start, goal):
    """Return a message for invalid input, or None if a route can be searched."""
    if start not in graph or goal not in graph:
        return "Error: location not found."
    if start == goal:
        return "You are already there (0 m)."
    if not graph.has_path(start, goal):
        return "No route found."
    return None


def find_route(graph, algorithm, start, goal, speed=WALK_SPEED_M_PER_MIN):
    """Run one method. Returns a dict with path, distance_m, minutes, walkways, expanded and
    explored (the places the method expanded, in order)."""
    res = ALGORITHMS[algorithm](graph, start, goal)
    if not res.found:
        return {"algorithm": algorithm, "path": None, "distance_m": None, "minutes": None,
                "walkways": None, "expanded": res.expanded, "explored": res.order}
    d = graph.path_length(res.path)
    return {"algorithm": algorithm, "path": res.path, "distance_m": d,
            "minutes": walking_minutes(d, speed), "walkways": len(res.path) - 1,
            "expanded": res.expanded, "explored": res.order}


def compare_all(graph, start, goal, algorithms=tuple(ALGORITHMS), closed=(), avoid=(),
                speed=WALK_SPEED_M_PER_MIN):
    """Run several methods on the same route. Returns (message, [results]).

    closed  walkways to treat as blocked, e.g. [("N04", "J02")]
    avoid   places the route must not pass through (start and destination are allowed)
    speed   walking speed in metres per minute
    """
    avoid = set(avoid) - {start, goal}
    g = graph.restricted(closed, avoid) if (closed or avoid) else graph
    message = check_input(g, start, goal)
    if message:
        return message, []
    return None, [find_route(g, a, start, goal, speed) for a in algorithms]


def nearest(graph, start, category, limit=3, closed=(), speed=WALK_SPEED_M_PER_MIN):
    """The closest places of a category (see CATEGORIES) by walking distance.
    Returns [{"id", "name", "distance_m", "minutes", "path"}], closest first."""
    test = CATEGORIES[category]
    g = graph.restricted(closed) if closed else graph
    dist, parent = distances_from(g, start)
    hits = [n for n in dist if n != start and test(n, g.names[n], g.types[n])]
    hits.sort(key=lambda n: (dist[n], g.names[n]))
    return [{"id": n, "name": g.names[n], "distance_m": dist[n],
             "minutes": walking_minutes(dist[n], speed), "path": _path(parent, n)}
            for n in hits[:limit]]
