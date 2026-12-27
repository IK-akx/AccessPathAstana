"""Thin HTTP layer: GET /v1/profiles, POST /v1/routes and a debug map at /."""
import json
import os
from dataclasses import asdict
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import routing
from .graph import inside
from .osm_import import read_osm
from .profiles import PRESETS, customise

BASE = Path(__file__).parent.parent
PILOT = json.loads((BASE / "data/pilot_area.geojson").read_text())
RING = PILOT["features"][0]["geometry"]["coordinates"][0]


def load():
    if url := os.environ.get("DATABASE_URL"):
        import psycopg

        from .store import load_snapshot
        with psycopg.connect(url) as conn:
            return load_snapshot(conn)
    return read_osm(os.environ.get("OSM_FILE", BASE / "tests/fixtures/demo.osm"))[0]


class Limits(BaseModel, extra="forbid"):
    steps_allowed: bool | None = None
    max_kerb_m: float | None = Field(None, ge=0, le=0.3)
    max_incline_pct: float | None = Field(None, gt=0, le=30)
    min_width_m: float | None = Field(None, ge=0, le=3)


class RouteRequest(BaseModel, extra="forbid"):
    origin: tuple[float, float]         # longitude, latitude (GeoJSON order)
    destination: tuple[float, float]
    profile: str
    overrides: Limits = Limits()
    mode: Literal["strict", "exploratory"] = "strict"
    algorithm: Literal["astar", "dijkstra"] = "astar"


def create_app(snapshot=None):
    app = FastAPI(title="AccessPath Astana (proof of concept)", version="0.1")
    app.state.graph = snapshot or load()

    def fail(status, code, message, **extra):
        raise HTTPException(status, {"code": code, "message": message, **extra})

    @app.get("/v1/profiles")
    def profiles():
        return [asdict(p) | {"required": sorted(p.required)} for p in PRESETS.values()]

    @app.post("/v1/routes")
    def routes(req: RouteRequest):
        g = app.state.graph             # one snapshot for the whole request
        if req.profile not in PRESETS:
            fail(404, "UNKNOWN_PROFILE", req.profile)
        p = customise(PRESETS[req.profile], req.overrides.model_dump(exclude_none=True))
        ends = []
        for name, point in (("origin", req.origin), ("destination", req.destination)):
            if not inside(point, RING):
                fail(422, "OUTSIDE_PILOT", f"{name} is outside the pilot area")
            node = g.nearest_node(point)
            if node is None:
                fail(422, "NO_CONNECTED_EDGE", f"no mapped path near the {name}")
            ends.append(node)
        strict = req.mode == "strict"
        found = routing.route(g, *ends, p, strict, req.algorithm)
        if found.edges is None:
            # Tell the user whether data are missing or the way is really blocked.
            relaxed = strict and routing.route(g, *ends, p, False).edges is not None
            code = "DATA_INSUFFICIENT" if relaxed else "NO_ROUTE"
            fail(409, code, "No suitable route. The limits were not relaxed.",
                 excluded=dict(found.excluded), snapshot_id=g.id)
        line = [g.nodes[ends[0]]] + [g.nodes[e.target] for e in found.edges]
        return {
            "type": "Feature",
            "geometry": {"type": "LineString", "coordinates": line},
            "properties": routing.summary(found.edges, p) | {
                "cost": round(found.cost, 2), "mode": req.mode, "algorithm": req.algorithm,
                "profile": f"{p.id}@{p.version}", "limits_edited": p != PRESETS[req.profile],
                "snapshot_id": g.id, "expanded_vertices": found.expanded,
                "attribution": "© OpenStreetMap contributors"},
        }

    @app.get("/debug/network", include_in_schema=False)
    def network():
        g = app.state.graph
        return {"ring": RING, "edges": [
            {"line": [g.nodes[e.source], g.nodes[e.target]], "steps": e.steps,
             "kerb": e.kerb_m, "kerb_unknown": e.kerb_unknown, "closed": e.id in g.closed,
             "unknown": sum(e.is_unknown(a) for a in ("kerb_m", "incline_pct", "width_m", "surface"))}
            for e in g.edges if e.id.endswith("f")]}

    @app.get("/", include_in_schema=False)
    def page():
        return FileResponse(BASE / "web/index.html")

    return app
