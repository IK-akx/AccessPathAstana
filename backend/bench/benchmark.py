"""First performance check on a synthetic grid close to 50,000 directed edges (NFR-01, T16, T19).

Usage: python bench/benchmark.py > bench/result.json
This is not the final evaluation: the grid is synthetic and the server is not the target one.
"""
import json
import os
import platform
import random
import statistics
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import httpx
import uvicorn

from accesspath.api import create_app
from accesspath.graph import Edge, Snapshot, distance
from accesspath.profiles import PRESETS
from accesspath.routing import route

SEED, SIDE, PAIRS, REPEATS, REQUESTS, CLIENTS = 42, 112, 10, 5, 200, 10


def grid(rng):
    nodes = {r * SIDE + c: (71.408 + 0.014 * c / SIDE, 51.090 + 0.016 * r / SIDE)
             for r in range(SIDE) for c in range(SIDE)}
    edges = []
    for n in nodes:
        for m in ([n + 1] if n % SIDE < SIDE - 1 else []) + ([n + SIDE] if n + SIDE in nodes else []):
            incline = rng.uniform(-5, 5) if rng.random() > 0.1 else None
            same = dict(length_m=distance(nodes[n], nodes[m]) + 1e-6, steps=rng.random() < 0.03,
                        kerb_m=rng.choice([0, 0.02, 0.15]) if rng.random() < 0.2 else None,
                        width_m=rng.choice([0.8, 1.5, 2, 3]),
                        surface=rng.choice(["asphalt", "asphalt", "paving_stones", "sett"]))
            for d, a, b, s in (("f", n, m, 1), ("b", m, n, -1)):
                edges.append(Edge(f"g{n}-{m}{d}", a, b, **same,
                                  incline_pct=None if incline is None else s * incline))
    return Snapshot(nodes, edges)


def p95(values):
    return statistics.quantiles(values, n=20)[-1]


def algorithms(g, rng):
    pairs = [rng.sample(sorted(g.nodes), 2) for _ in range(PAIRS)]
    jobs = [(a, b, p, alg) for a, b in pairs for p in PRESETS.values()
            for alg in ("dijkstra", "astar")]
    times, expanded, costs = {"dijkstra": [], "astar": []}, {"dijkstra": [], "astar": []}, {}
    for a, b, p, alg in jobs:                   # warm-up, also collects costs
        r = route(g, a, b, p, algorithm=alg)
        expanded[alg].append(r.expanded)
        costs.setdefault((a, b, p.id), []).append(r.cost)
    for a, b, p, alg in rng.sample(jobs * REPEATS, len(jobs) * REPEATS):
        start = time.perf_counter()
        route(g, a, b, p, algorithm=alg)
        times[alg].append((time.perf_counter() - start) * 1000)
    found = [c for c in costs.values() if c[0] != float("inf")]
    return {
        "requests": len(costs), "routes_found": len(found),
        "cost_mismatches": sum(abs(x - y) > 1e-6 * max(1, x) if x != y else 0
                               for x, y in costs.values()),
        **{alg: {"median_ms": round(statistics.median(times[alg]), 1),
                 "p95_ms": round(p95(times[alg]), 1),
                 "median_expanded": statistics.median(expanded[alg])} for alg in times}}


def http_load(g, rng):
    config = uvicorn.Config(create_app(g), port=8099, log_level="error")
    server = uvicorn.Server(config)
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    bodies = []
    for _ in range(REQUESTS):
        a, b = rng.sample(sorted(g.nodes), 2)
        bodies.append({"origin": g.nodes[a], "destination": g.nodes[b],
                       "profile": rng.choice(sorted(PRESETS))})
    out = {}
    for alg in ("astar", "dijkstra"):
        with httpx.Client(timeout=60) as client, ThreadPoolExecutor(CLIENTS) as pool:
            def call(body):
                start = time.perf_counter()
                status = client.post("http://127.0.0.1:8099/v1/routes",
                                     json=body | {"algorithm": alg}).status_code
                return (time.perf_counter() - start) * 1000, status
            done = list(pool.map(call, bodies))
        ms = [d[0] for d in done]
        statuses = [d[1] for d in done]
        out[alg] = {"median_ms": round(statistics.median(ms)), "p95_ms": round(p95(ms)),
                    "statuses": {str(s): statuses.count(s) for s in sorted(set(statuses))}}
    server.should_exit = True
    return {"clients": CLIENTS, "requests": REQUESTS, **out}


if __name__ == "__main__":
    rng = random.Random(SEED)
    start = time.perf_counter()
    graph = grid(rng)
    build = time.perf_counter() - start
    print(json.dumps({
        "seed": SEED, "python": platform.python_version(), "cpus": os.cpu_count(),
        "snapshot": graph.id, "nodes": len(graph.nodes), "directed_edges": len(graph.edges),
        "graph_build_s": round(build, 2),
        "single_thread": algorithms(graph, rng), "http": http_load(graph, rng)}, indent=2))
