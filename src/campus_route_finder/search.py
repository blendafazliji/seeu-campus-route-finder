"""The four search methods. Each returns a SearchResult with the route and how many
locations it expanded (taken from its queue / stack / priority queue), so the methods
can be compared fairly. Dijkstra and A* share the same code; only the estimate h differs.

All functions work on an adjacency dict {node: [(neighbour, metres), ...]}, so the same
code runs on the campus and on the benchmark grids.
"""
import heapq
import itertools
import math
from collections import deque
from dataclasses import dataclass, field


@dataclass
class SearchResult:
    path: list          # [start, ..., goal] or None if there is no route
    expanded: int       # locations expanded during the search
    order: list = field(default_factory=list)   # the expanded locations, in order

    @property
    def found(self):
        return self.path is not None


def _adj(graph):
    return graph.adj if hasattr(graph, "adj") else graph


def _path(parent, goal):
    if goal not in parent:
        return None
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


def bfs(graph, start, goal, h=None):
    """Breadth-first search: fewest walkways, ignores metres (non-AI baseline)."""
    adj = _adj(graph)
    queue, parent, order = deque([start]), {start: None}, []
    while queue:
        node = queue.popleft()
        order.append(node)
        if node == goal:
            break
        for nb, _ in adj[node]:
            if nb not in parent:
                parent[nb] = node
                queue.append(nb)
    return SearchResult(_path(parent, goal), len(order), order)


def dfs(graph, start, goal, h=None):
    """Depth-first search: follows one path as deep as possible, returns the first route."""
    adj = _adj(graph)
    stack, visited, order = [(start, [start])], set(), []
    while stack:
        node, path = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        if node == goal:
            return SearchResult(path, len(order), order)
        for nb, _ in adj[node]:
            if nb not in visited:
                stack.append((nb, path + [nb]))
    return SearchResult(None, len(order), order)


def _best_first(adj, start, goal, h):
    """Shared engine: always expand the location with the smallest f = g + h."""
    tie = itertools.count()
    heap = [(h(start), next(tie), 0.0, start)]
    g, parent, closed, order = {start: 0.0}, {start: None}, set(), []
    while heap:
        _, _, cost, node = heapq.heappop(heap)
        if node in closed:
            continue
        closed.add(node)
        order.append(node)
        if node == goal:
            break
        for nb, w in adj[node]:
            new = cost + w
            if nb not in closed and new < g.get(nb, math.inf):
                g[nb], parent[nb] = new, node
                heapq.heappush(heap, (new + h(nb), next(tie), new, nb))
    return SearchResult(_path(parent, goal), len(order), order)


def dijkstra(graph, start, goal, h=None):
    """Uniform-cost search: shortest distance, no estimate (h = 0)."""
    return _best_first(_adj(graph), start, goal, lambda n: 0.0)


def astar(graph, start, goal, h=None):
    """A* (AI component): f = g + h, h = straight-line metres to the goal.
    On a CampusGraph h is taken from the coordinates if not given."""
    if h is None:
        h = graph.heuristic(goal)
    return _best_first(_adj(graph), start, goal, h)


ALGORITHMS = {"BFS": bfs, "DFS": dfs, "Dijkstra": dijkstra, "A*": astar}
ROLE = {"BFS": "non-AI baseline", "DFS": "uninformed comparison",
        "Dijkstra": "informed comparison", "A*": "AI component"}


def distances_from(graph, start):
    """Shortest walking distance from start to every reachable location (Dijkstra, no goal).
    Returns ({node: metres}, {node: parent})."""
    adj = _adj(graph)
    tie = itertools.count()
    heap, dist, parent = [(0.0, next(tie), start)], {start: 0.0}, {start: None}
    done = set()
    while heap:
        d, _, node = heapq.heappop(heap)
        if node in done:
            continue
        done.add(node)
        for nb, w in adj[node]:
            if d + w < dist.get(nb, math.inf):
                dist[nb], parent[nb] = d + w, node
                heapq.heappush(heap, (d + w, next(tie), nb))
    return dist, parent
