"""Mobility presets.

The numbers are PROPOSED configuration values, not medical or legal limits.
They must be validated with users and in the field before the evaluation (task PB-07).
"""
from dataclasses import dataclass, replace

# Normalised surface roughness R(e): 0 = smooth, 1 = very rough.
ROUGHNESS = {
    "asphalt": 0.0, "concrete": 0.0, "paving_stones": 0.2, "wood": 0.3,
    "compacted": 0.4, "sett": 0.6, "unpaved": 0.8, "fine_gravel": 0.8,
    "gravel": 1.0, "ground": 1.0, "dirt": 1.0, "grass": 1.0, "sand": 1.0,
}


@dataclass(frozen=True)
class Profile:
    id: str
    version: str
    steps_allowed: bool
    max_kerb_m: float
    max_incline_pct: float
    min_width_m: float
    max_roughness: float
    required: frozenset       # attributes that must be known in strict mode
    w_slope: float            # ws in the cost formula
    w_surface: float          # wr
    w_unknown: float          # wu
    steps_penalty_m: float    # B, in equivalent metres


def _p(id, steps, kerb, incline, width, rough, required, ws, wr, wu, b):
    return Profile(id, "0.1", steps, kerb, incline, width, rough,
                   frozenset(required), ws, wr, wu, b)


PRESETS = {p.id: p for p in [
    _p("wheelchair", False, 0.03, 6, 0.9, 0.5,
       ["steps", "kerb_m", "incline_pct", "width_m", "surface"], 1.0, 1.0, 1.0, 0),
    _p("stroller", False, 0.06, 10, 0.7, 0.8,
       ["steps", "kerb_m", "surface"], 0.5, 1.0, 1.0, 0),
    _p("crutches", True, 0.15, 10, 0.7, 0.8,
       ["steps", "incline_pct", "surface"], 1.0, 1.0, 1.0, 150),
    _p("older", True, 0.15, 10, 0.6, 0.8,
       ["steps", "surface"], 0.7, 0.8, 1.0, 100),
]}

EDITABLE = {"steps_allowed", "max_kerb_m", "max_incline_pct", "min_width_m"}


def customise(profile: Profile, overrides: dict) -> Profile:
    """Apply the user's edited limits without changing the stored preset."""
    unknown = set(overrides) - EDITABLE
    if unknown:
        raise ValueError(f"not editable: {sorted(unknown)}")
    return replace(profile, **overrides)
