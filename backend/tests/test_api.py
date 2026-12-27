"""Automated checks for T02 and the API part of T01, T04, T05 and T06."""
import pytest
from fastapi.testclient import TestClient

from accesspath.api import create_app


@pytest.fixture(scope="module")
def client(demo):
    return TestClient(create_app(demo))


def ask(client, demo, a=1, b=4, **body):
    return client.post("/v1/routes", json={
        "origin": demo.nodes[a], "destination": demo.nodes[b], "profile": "wheelchair", **body})


def test_T05_route_response(client, demo):
    r = ask(client, demo)
    info = r.json()["properties"]
    assert r.status_code == 200
    assert info["known_violations"] == 0 and info["snapshot_id"] == demo.id
    assert info["attribution"] == "© OpenStreetMap contributors"
    line = r.json()["geometry"]["coordinates"]
    assert tuple(line[0]) == demo.nodes[1] and tuple(line[-1]) == demo.nodes[4]


def test_T01_edited_limit_is_used(client, demo):
    # With a 0.15 m kerb limit the shorter northern way becomes possible.
    r = ask(client, demo, overrides={"max_kerb_m": 0.15}).json()["properties"]
    assert r["limits_edited"] and r["distance_m"] < ask(client, demo).json()["properties"]["distance_m"]
    assert ask(client, demo, overrides={"max_kerb_m": -1}).status_code == 422


@pytest.mark.parametrize("origin, code", [
    ([71.50, 51.10], "OUTSIDE_PILOT"), ([71.4250, 51.1050], "NO_CONNECTED_EDGE")])
def test_T02_bad_points_get_clear_errors(client, demo, origin, code):
    r = ask(client, demo, origin=origin)
    assert r.status_code == 422 and r.json()["detail"]["code"] == code


def test_T06_missing_data_and_real_block_are_different(demo):
    no_long_way = demo.with_closed({"w111.0f"})
    r = ask(TestClient(create_app(no_long_way)), demo)
    assert r.status_code == 409 and r.json()["detail"]["code"] == "DATA_INSUFFICIENT"
    nothing = no_long_way.with_closed({"w108.0f"})
    r = ask(TestClient(create_app(nothing)), demo, mode="exploratory")
    assert r.status_code == 409 and r.json()["detail"]["code"] == "NO_ROUTE"
