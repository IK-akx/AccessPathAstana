"""Pedestrian graph and its immutable snapshot."""
import hashlib
import math
from dataclasses import dataclass

LAT0 = 51.0975   # centre of the pilot area
M_PER_DEG_LAT = 111_320.0
M_PER_DEG_LON = M_PER_DEG_LAT * math.cos(math.radians(LAT0))


def to_metres(lon, lat):
    """Local planar projection. Good enough for an area about 2 x 3 km."""
    return lon * M_PER_DEG_LON, lat * M_PER_DEG_LAT


def distance(a, b):
    (ax, ay), (bx, by) = to_metres(*a), to_metres(*b)
    return math.hypot(ax - bx, ay - by)


@dataclass(frozen=True)
class Edge:
    """One direction of one walkable segment. None always means UNKNOWN, never 'fine'."""
    id: str
    source: int
    target: int
    length_m: float
    steps: bool | None = None
    kerb_m: float | None = None        # highest KNOWN kerb on this edge, None if there is none
    kerb_unknown: bool = False         # True if a kerb is expected here but was not described
    incline_pct: float | None = None   # signed, in the direction of travel
    width_m: float | None = None
    surface: str | None = None

    def is_unknown(self, attribute):
        if attribute == "kerb_m":
            return self.kerb_unknown   # 'no kerb expected here' is different from unknown
        if attribute == "incline_pct" and self.steps:
            return False               # slope limits are for ramps, steps have their own rule
        return getattr(self, attribute) is None


class Snapshot:
    """Nodes, edges and confirmed closures that do not change after they are built."""

    def __init__(self, nodes: dict, edges: list, closed=frozenset()):
        self.nodes = dict(nodes)       # id -> (lon, lat)
        self.edges = tuple(edges)
        self.closed = frozenset(closed)
        self.out = {n: [] for n in self.nodes}
        for e in self.edges:
            straight = distance(self.nodes[e.source], self.nodes[e.target])
            if e.length_m < straight - 1e-6:
                raise ValueError(f"edge {e.id} is shorter than a straight line")
            self.out[e.source].append(e)
        text = "\n".join(sorted(map(repr, self.edges))) + repr(sorted(self.closed)) \
            + repr(sorted(self.nodes.items()))
        self.id = hashlib.sha256(text.encode()).hexdigest()[:12]

    def with_closed(self, edge_ids):
        return Snapshot(self.nodes, self.edges, self.closed | set(edge_ids))

    def nearest_node(self, point, limit_m=60):
        best = min(self.nodes, key=lambda n: distance(point, self.nodes[n]), default=None)
        if best is None or distance(point, self.nodes[best]) > limit_m:
            return None
        return best


def inside(point, ring):
    """Ray casting: is the point inside the polygon ring?"""
    x, y = point
    result = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            result = not result
    return result
