# AccessPath backend: proof of concept

Finds pedestrian routes inside explicit mobility limits and reports missing data. The mobile app, sign-in, reports API and catalogue are not built yet.

## Run with Docker

    cd backend
    echo "DB_PASSWORD=choose-one" > .env
    docker compose up --build

Open http://localhost:8000 for the map page and http://localhost:8000/docs for the API. The network is synthetic.

## Run without a database

    python -m venv .venv
    .venv/bin/pip install -r requirements-dev.txt        # Windows: .venv\Scripts\pip
    .venv/bin/uvicorn --factory accesspath.api:create_app

## Test

    .venv/bin/pytest

Database tests are skipped unless `TEST_DATABASE_URL` points to an empty PostGIS database. **They wipe that database.**

    docker run -d --name aptest -e POSTGRES_PASSWORD=test -p 127.0.0.1:55432:5432 postgis/postgis:16-3.4
    TEST_DATABASE_URL=postgresql://postgres:test@127.0.0.1:55432/postgres .venv/bin/pytest

Speed check: `.venv/bin/python bench/benchmark.py`. The saved result is `bench/result.json`.

## Files

| File | Content |
|---|---|
| `accesspath/profiles.py` | Four presets and their limits |
| `accesspath/graph.py` | Edges, snapshot, distance |
| `accesspath/routing.py` | Limits, cost, Dijkstra and A* |
| `accesspath/osm_import.py` | OSM file to graph, missing-data report |
| `accesspath/store.py` | PostGIS to snapshot |
| `accesspath/api.py` | HTTP endpoints |
| `db/schema.sql` | Database schema |

## Load a real extract

Save an `.osm` XML file of the pilot area, then run `python -m accesspath.osm_import data/file.osm` for the report, or set `OSM_FILE=data/file.osm` to use it in the API. OSM data are © OpenStreetMap contributors, ODbL.
