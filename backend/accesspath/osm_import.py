"""Turn an OpenStreetMap XML extract into graph edges and a missing-data report.

Usage: python -m accesspath.osm_import data/file.osm
"""
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter

from .graph import Edge, Snapshot, distance

WALKABLE = {"footway", "path", "pedestrian", "steps", "living_street", "residential", "service"}
# OSM wiki, Key:kerb: flush is about 0 cm, lowered is about 3 cm, raised is more than 3 cm.
# 'raised' gives no exact height, so a cautious 0.15 m is assumed.
KERB_M = {"flush": 0.0, "no": 0.0, "lowered": 0.03, "raised": 0.15}


def number(text, unit=""):
    try:
        return float(text.replace(unit, "").strip()) if text else None
    except ValueError:
        return None      # e.g. incline=up: a direction without a value stays unknown


def kerb_height(tags):
    measured = number(tags.get("kerb:height"), "m")
    return measured if measured is not None else KERB_M.get(tags.get("kerb"))


def tags_of(element):
    return {t.get("k"): t.get("v") for t in element.findall("tag")}


def read_osm(path):
    root = ET.parse(path).getroot()
    nodes, node_tags, edges, rejected = {}, {}, [], []
    for n in root.findall("node"):
        nodes[int(n.get("id"))] = (float(n.get("lon")), float(n.get("lat")))
        node_tags[int(n.get("id"))] = tags_of(n)
    for w in root.findall("way"):
        tags = tags_of(w)
        if tags.get("highway") not in WALKABLE or tags.get("foot") in ("no", "private") \
                or tags.get("access") in ("no", "private"):
            continue
        refs = [int(r.get("ref")) for r in w.findall("nd")]
        if len(refs) < 2 or any(r not in nodes for r in refs):
            rejected.append(w.get("id"))
            continue
        crossing = tags.get("footway") == "crossing"
        incline = number(tags.get("incline"), "%")
        for i, (a, b) in enumerate(zip(refs, refs[1:])):
            if a == b:
                continue
            # A crossing should have a kerb at each end. Elsewhere only tagged kerbs count.
            kerbs = []
            for n, is_end in ((a, i == 0), (b, i == len(refs) - 2)):
                if "kerb" in node_tags[n] or "kerb:height" in node_tags[n]:
                    kerbs.append(kerb_height(node_tags[n]))
                elif crossing and is_end:
                    kerbs.append(kerb_height(tags))
            common = dict(
                length_m=distance(nodes[a], nodes[b]),
                steps=tags["highway"] == "steps",
                kerb_m=max((k for k in kerbs if k is not None), default=None),
                kerb_unknown=None in kerbs,
                width_m=number(tags.get("width"), "m"), surface=tags.get("surface"))
            for direction, s, t, sign in (("f", a, b, 1), ("b", b, a, -1)):
                edges.append(Edge(
                    id=f"w{w.get('id')}.{i}{direction}", source=s, target=t,
                    incline_pct=None if incline is None else sign * incline, **common))
    used = {e.source for e in edges} | {e.target for e in edges}
    return Snapshot({n: nodes[n] for n in used}, edges), rejected


def missing_report(g: Snapshot, rejected=()):
    """Share of network length for which each attribute is unknown."""
    one_way = [e for e in g.edges if e.id.endswith("f")]
    total = sum(e.length_m for e in one_way)
    kerb_edges = [e for e in one_way if e.kerb_unknown or e.kerb_m is not None]
    report = {"snapshot": g.id, "nodes": len(g.nodes), "directed_edges": len(g.edges),
              "length_km": round(total / 1000, 2), "rejected_ways": len(rejected),
              "unknown_share_by_length": {}}
    for a in ("incline_pct", "width_m", "surface"):
        missing = sum(e.length_m for e in one_way if e.is_unknown(a))
        report["unknown_share_by_length"][a] = round(missing / total, 3) if total else None
    report["edges_with_kerbs"] = len(kerb_edges)
    report["edges_with_undescribed_kerb"] = sum(e.is_unknown("kerb_m") for e in kerb_edges)
    report["surfaces"] = dict(Counter(e.surface or "unknown" for e in one_way).most_common())
    return report


if __name__ == "__main__":
    print(json.dumps(missing_report(*read_osm(sys.argv[1])), indent=2))
