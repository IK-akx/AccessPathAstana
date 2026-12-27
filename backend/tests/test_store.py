"""PostGIS checks: thin end-to-end slice for T10-T12. Skipped without TEST_DATABASE_URL.

The test database is wiped. Never point TEST_DATABASE_URL at real data.
"""
import os
from pathlib import Path

import pytest

from accesspath.profiles import PRESETS
from accesspath.routing import route

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="TEST_DATABASE_URL is not set")
SCHEMA = Path(__file__).parent.parent / "db/schema.sql"


@pytest.fixture
def conn(demo):
    import psycopg

    from accesspath.store import save_graph
    with psycopg.connect(URL, autocommit=True) as c:
        c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")
        c.execute(SCHEMA.read_text())
        save_graph(c, demo, "demo.osm")
        c.execute("INSERT INTO app_user (email, password_hash, role) VALUES"
                  " ('c@test', 'x', 'contributor'), ('m@test', 'x', 'moderator')")
        yield c


def add_report(c, edge="w111.0f"):
    report = c.execute(
        "INSERT INTO barrier_report (contributor_id, idempotency_key, kind, geom, impassable,"
        " observed_at) VALUES (1, gen_random_uuid(), 'construction',"
        " ST_SetSRID(ST_MakePoint(71.4136, 51.0975), 4326), true, now()) RETURNING id").fetchone()[0]
    c.execute("INSERT INTO report_edge VALUES (%s, %s)", (report, edge))
    return report


def test_graph_survives_the_database_unchanged(conn, demo):
    from accesspath.store import load_snapshot
    assert load_snapshot(conn).id == demo.id


def test_T11_T12_only_moderated_reports_change_the_route(conn, demo):
    from accesspath.store import load_snapshot
    p = PRESETS["wheelchair"]
    report = add_report(conn)
    expected = {"pending": True, "confirmed": False, "stale": False, "resolved": True,
                "rejected": True}
    for status, has_route in expected.items():
        conn.execute("UPDATE barrier_report SET status = %s WHERE id = %s", (status, report))
        g = load_snapshot(conn)
        assert (route(g, 1, 4, p).edges is not None) is has_route, status


def test_T11_closure_survives_a_new_import(conn, demo):
    from accesspath.store import load_snapshot, save_graph
    report = add_report(conn)
    conn.execute("UPDATE barrier_report SET status = 'confirmed' WHERE id = %s", (report,))
    save_graph(conn, demo, "demo.osm, second import")
    assert load_snapshot(conn).closed == {"w111.0f"}


def test_T13_observer_cannot_verify_own_observation(conn):
    import psycopg
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute("INSERT INTO observation (edge_id, attribute, value, method, observer_id,"
                     " observed_at, status, verified_by) VALUES"
                     " ('w101.0f', 'width_m', '2', 'tape', 1, now(), 'verified', 1)")


def test_T21_same_idempotency_key_is_rejected(conn):
    import psycopg
    add_report(conn)
    with pytest.raises(psycopg.errors.UniqueViolation):
        conn.execute("INSERT INTO barrier_report (contributor_id, idempotency_key, kind, geom,"
                     " observed_at) SELECT contributor_id, idempotency_key, kind, geom, now()"
                     " FROM barrier_report")
