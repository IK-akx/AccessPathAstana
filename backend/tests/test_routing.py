"""Automated checks for T01, T03-T06, T11 (routing part), T19 and T22."""
import random
from dataclasses import replace

import pytest

from accesspath.graph import Edge, Snapshot, distance
from accesspath.profiles import PRESETS, customise
from accesspath.routing import cost, exclusion_reason, route, shortest, summary, unknowns, violations

ALL = list(PRESETS.values())
WHEELCHAIR = PRESETS["wheelchair"]
GOOD = Edge("good", 1, 2, 10, steps=False, kerb_m=0.0, incline_pct=0, width_m=2, surface="asphalt")


def ways(result):
    return [e.id.split(".")[0] for e in result.edges]


# T01 ------------------------------------------------------------------------------------------
def test_T01_four_presets_and_edited_limits():
    assert set(PRESETS) == {"wheelchair", "stroller", "crutches", "older"}
    edited = customise(WHEELCHAIR, {"max_kerb_m": 0.05})
    assert edited.max_kerb_m == 0.05 and WHEELCHAIR.max_kerb_m == 0.03
    with pytest.raises(ValueError):
        customise(WHEELCHAIR, {"w_unknown": 0})


# T03 and T22: every hard exclusion has a fixture that fails and one that passes -------------------
@pytest.mark.parametrize("p", ALL, ids=lambda p: p.id)
@pytest.mark.parametrize("field, limit, step", [
    ("kerb_m", "max_kerb_m", 0.01), ("incline_pct", "max_incline_pct", 0.5),
    ("width_m", "min_width_m", -0.05)])
def test_T22_limit_boundaries(p, field, limit, step):
    value = getattr(p, limit)
    assert violations(replace(GOOD, **{field: value}), p) == []
    assert violations(replace(GOOD, **{field: value + step}), p) == [field]


def test_T22_downhill_slope_is_also_limited():
    assert violations(replace(GOOD, incline_pct=-7), WHEELCHAIR) == ["incline_pct"]


@pytest.mark.parametrize("p", ALL, ids=lambda p: p.id)
def test_T22_steps_and_surface(p):
    assert ("steps" in violations(replace(GOOD, steps=True), p)) is (not p.steps_allowed)
    assert violations(replace(GOOD, surface="sand"), p) == ["surface"]


def test_T03_shortest_way_breaks_limits_but_the_route_does_not(demo):
    assert ways(shortest(demo, 1, 4)) == ["w101", "w102", "w103"]
    result = route(demo, 1, 4, WHEELCHAIR)
    assert set(ways(result)) == {"w110", "w111", "w112"}
    assert summary(result.edges, WHEELCHAIR)["known_violations"] == 0


# T04 ------------------------------------------------------------------------------------------
def test_T04_strict_excludes_unknown_and_exploratory_warns(demo):
    strict = route(demo, 1, 4, WHEELCHAIR)
    assert summary(strict.edges, WHEELCHAIR)["unknown_share"] == 0
    exploratory = route(demo, 1, 4, WHEELCHAIR, strict=False)
    info = summary(exploratory.edges, WHEELCHAIR)
    assert set(ways(exploratory)) == {"w107", "w108", "w109"}
    assert info["unknown_share"] == 1 and "unknown:kerb_m" in info["warnings"]


def test_T04_exploratory_never_overrides_a_known_violation():
    half_known = replace(GOOD, kerb_m=0.15, kerb_unknown=True)   # one kerb is high, one unknown
    assert exclusion_reason(half_known, WHEELCHAIR, False, frozenset()) == "kerb_m"


def test_T04_not_applicable_is_not_unknown():
    assert unknowns(replace(GOOD, kerb_m=None, kerb_unknown=False), WHEELCHAIR) == []
    assert unknowns(replace(GOOD, kerb_m=None, kerb_unknown=True), WHEELCHAIR) == ["kerb_m"]


# T05 ------------------------------------------------------------------------------------------
def test_T05_summary_counts_distance_and_unknown_share():
    unknown = replace(GOOD, id="u", length_m=30, surface=None)
    info = summary([GOOD, unknown], WHEELCHAIR)
    assert info["distance_m"] == 40 and info["unknown_share"] == 0.75


# T06 ------------------------------------------------------------------------------------------
def test_T06_no_route_is_reported_and_limits_are_not_relaxed(demo):
    closed = demo.with_closed({"w111.0f"})
    result = route(closed, 1, 4, WHEELCHAIR)
    assert result.edges is None
    assert result.excluded["confirmed_closure"] == 1 and result.excluded["steps"] == 1


# T11, routing part ----------------------------------------------------------------------------
def test_T11_closure_changes_route_and_snapshot_id(demo):
    closed = demo.with_closed({"w108.0f"})
    assert closed.id != demo.id
    before = route(demo, 1, 4, PRESETS["older"])
    after = route(closed, 1, 4, PRESETS["older"])
    assert "w108" in ways(before) and "w108" not in ways(after)


# T19 ------------------------------------------------------------------------------------------
def random_graph(rng, n=40):
    nodes = {i: (71.41 + rng.random() * 0.01, 51.09 + rng.random() * 0.01) for i in range(n)}
    edges = []
    for k in range(n * 5):
        a, b = rng.sample(range(n), 2)
        edges.append(Edge(
            f"e{k}", a, b, distance(nodes[a], nodes[b]) * rng.uniform(1, 1.4) + 0.001,
            steps=rng.random() < 0.1,
            kerb_m=rng.choice([None, 0, 0.03, 0.15]), kerb_unknown=rng.random() < 0.1,
            incline_pct=rng.choice([None, 0, 2, -4, 5, 12]),
            width_m=rng.choice([None, 0.8, 1.2, 2]),
            surface=rng.choice([None, "asphalt", "paving_stones", "gravel"])))
    return Snapshot(nodes, edges)


def brute_force_cost(g, start, goal, p, strict):
    """Bellman-Ford: a separate, simple algorithm that checks both searches."""
    best = {start: 0.0}
    allowed = [e for e in g.edges if exclusion_reason(e, p, strict, g.closed) is None]
    for _ in g.nodes:
        for e in allowed:
            if e.source in best and best[e.source] + cost(e, p) < best.get(e.target, 1e18):
                best[e.target] = best[e.source] + cost(e, p)
    return best.get(goal, float("inf"))


@pytest.mark.parametrize("seed", range(50))
def test_T19_dijkstra_astar_and_bellman_ford_agree(seed):
    rng = random.Random(seed)
    g = random_graph(rng)
    start, goal = rng.sample(range(40), 2)
    for p in ALL:
        for strict in (True, False):
            d = route(g, start, goal, p, strict, "dijkstra")
            a = route(g, start, goal, p, strict, "astar")
            b = brute_force_cost(g, start, goal, p, strict)
            assert d.cost == pytest.approx(b, rel=1e-6)
            assert a.cost == pytest.approx(b, rel=1e-6)
            assert a.expanded <= d.expanded
            for e in a.edges or []:
                assert violations(e, p) == [] and not (strict and unknowns(e, p))


def test_T19_same_input_gives_same_snapshot_and_cost(demo):
    copy = Snapshot(demo.nodes, demo.edges)
    assert copy.id == demo.id
    assert route(copy, 1, 4, WHEELCHAIR).cost == route(demo, 1, 4, WHEELCHAIR).cost


def test_heuristic_assumption_is_checked_when_the_graph_is_built(demo):
    e = demo.edges[0]
    with pytest.raises(ValueError):
        Snapshot(demo.nodes, [replace(e, length_m=e.length_m / 2)])
