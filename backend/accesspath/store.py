"""Save a graph to PostGIS and build a snapshot from it.

Usage: DATABASE_URL=... python -m accesspath.store data/file.osm
"""
import os
import sys

import psycopg

from .graph import Edge, Snapshot
from .osm_import import read_osm


def save_graph(conn, g: Snapshot, source: str) -> int:
    with conn.transaction(), conn.cursor() as cur:
        import_id = cur.execute(
            "INSERT INTO graph_import (source, checksum) VALUES (%s, %s) RETURNING id",
            (source, g.id)).fetchone()[0]
        cur.executemany(
            "INSERT INTO node (import_id, id, geom)"
            " VALUES (%s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))",
            [(import_id, n, *xy) for n, xy in g.nodes.items()])
        cur.executemany(
            "INSERT INTO edge (import_id, id, source, target, length_m, steps, kerb_m, kerb_unknown,"
            " incline_pct, width_m, surface) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            [(import_id, e.id, e.source, e.target, e.length_m, e.steps, e.kerb_m, e.kerb_unknown,
              e.incline_pct, e.width_m, e.surface) for e in g.edges])
    return import_id


def load_snapshot(conn) -> Snapshot:
    """Newest import plus the closures from reports that a moderator has confirmed."""
    row = conn.execute("SELECT max(id) FROM graph_import").fetchone()
    if row[0] is None:
        raise LookupError("no graph has been imported")
    nodes = {n: (x, y) for n, x, y in conn.execute(
        "SELECT id, ST_X(geom), ST_Y(geom) FROM node WHERE import_id = %s", row)}
    edges = [Edge(*r) for r in conn.execute(
        "SELECT id, source, target, length_m, steps, kerb_m, kerb_unknown, incline_pct, width_m,"
        " surface FROM edge WHERE import_id = %s ORDER BY id", row)]
    closed = {r[0] for r in conn.execute(
        "SELECT edge_id FROM active_closure WHERE import_id = %s", row)}
    return Snapshot(nodes, edges, closed)


if __name__ == "__main__":
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        graph, _ = read_osm(sys.argv[1])
        print("import", save_graph(connection, graph, sys.argv[1]), "snapshot", graph.id)
