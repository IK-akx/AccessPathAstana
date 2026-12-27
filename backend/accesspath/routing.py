"""Eligibility rules, generalised cost, Dijkstra and A*."""
import heapq
from collections import Counter
from dataclasses import dataclass

from .graph import Edge, Snapshot, distance
from .profiles import ROUGHNESS, Profile


def violations(e: Edge, p: Profile) -> list[str]:
    """Known values that break a hard limit. Unknown values are not violations."""
    found = []
    if e.steps and not p.steps_allowed:
        found.append("steps")
    if e.kerb_m is not None and e.kerb_m > p.max_kerb_m:
        found.append("kerb_m")
    if not e.steps and e.incline_pct is not None and abs(e.incline_pct) > p.max_incline_pct:
        found.append("incline_pct")
    if e.width_m is not None and e.width_m < p.min_width_m:
        found.append("width_m")
    if e.surface is not None and ROUGHNESS.get(e.surface, 1.0) > p.max_roughness:
        found.append("surface")
    return found


def unknowns(e: Edge, p: Profile) -> list[str]:
    return sorted(a for a in p.required if e.is_unknown(a))


def exclusion_reason(e: Edge, p: Profile, strict: bool, closed) -> str | None:
    if e.id in closed:
        return "confirmed_closure"
    if bad := violations(e, p):
        return bad[0]
    if strict and unknowns(e, p):
        return "unknown_data"
    return None


def cost(e: Edge, p: Profile) -> float:
    """C = L * (1 + ws*S + wr*R + wu*U) + B. Always >= L, so A* stays correct."""
    s = 0 if e.steps else min(abs(e.incline_pct or 0) / p.max_incline_pct, 1)
    r = ROUGHNESS.get(e.surface, 1.0) if e.surface else 0
    u = len(unknowns(e, p)) / len(p.required)
    b = p.steps_penalty_m if e.steps else 0
    return e.length_m * (1 + p.w_slope * s + p.w_surface * r + p.w_unknown * u) + b


@dataclass
class Result:
    edges: list | None      # None means that no route exists
    cost: float
    expanded: int
    excluded: Counter


def search(g: Snapshot, start, goal, edge_cost, reason, heuristic) -> Result:
    """One best-first search. With heuristic = 0 it is Dijkstra, otherwise A*."""
    best = {start: 0.0}
    came_from = {}
    done = set()
    excluded = Counter()
    queue = [(heuristic(start), start)]
    while queue:
        _, node = heapq.heappop(queue)
        if node in done:
            continue
        done.add(node)
        if node == goal:
            path = []
            while node != start:
                path.append(came_from[node])
                node = came_from[node].source
            return Result(path[::-1], best[goal], len(done), excluded)
        for e in g.out[node]:
            if e.target in done:
                continue
            if why := reason(e):
                excluded[why] += 1
                continue
            new = best[node] + edge_cost(e)
            if new < best.get(e.target, float("inf")):
                best[e.target] = new
                came_from[e.target] = e
                heapq.heappush(queue, (new + heuristic(e.target), e.target))
    return Result(None, float("inf"), len(done), excluded)


def route(g, start, goal, p: Profile, strict=True, algorithm="astar") -> Result:
    if algorithm == "astar":
        end = g.nodes[goal]
        h = lambda n: distance(g.nodes[n], end)
    elif algorithm == "dijkstra":
        h = lambda n: 0.0
    else:
        raise ValueError(algorithm)
    return search(g, start, goal, lambda e: cost(e, p),
                  lambda e: exclusion_reason(e, p, strict, g.closed), h)


def shortest(g, start, goal) -> Result:
    """Distance-only baseline: ignores every accessibility attribute."""
    return search(g, start, goal, lambda e: e.length_m, lambda e: None, lambda n: 0.0)


def summary(edges, p: Profile) -> dict:
    length = sum(e.length_m for e in edges)
    unknown = sum(e.length_m for e in edges if unknowns(e, p))
    warnings = Counter()
    for e in edges:
        warnings.update(f"unknown:{a}" for a in unknowns(e, p))
        if e.steps:
            warnings["steps"] += 1
    return {
        "distance_m": round(length, 1),
        "unknown_share": round(unknown / length, 4) if length else 0.0,
        "known_violations": sum(bool(violations(e, p)) for e in edges),
        "warnings": dict(sorted(warnings.items())),
    }
