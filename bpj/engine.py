"""Generic flat-rated medium-bypass turbofan. Not any manufacturer's data."""
import math
from .atmos import isa, P0, T0

def thrust(d, h, m):
    """Total maximum climb/cruise thrust, lbf (all engines)."""
    e = d["engine"]; _, p, T, _, _ = isa(h)
    d0 = p / P0 * (1 + 0.2 * m * m) ** 3.5
    th0 = T / T0 * (1 + 0.2 * m * m)
    lapse = d0 * (1 - 0.49 * math.sqrt(m))
    if th0 > 1.0: lapse -= d0 * 3 * (th0 - 1.0) / (1.5 + m)
    return e["n"] * e["thrust_lbf"] * min(0.82 * (1 - 0.49 * math.sqrt(m)), e["flat_factor"] * lapse)

def tsfc(d, h, m, part=1.0):
    """lb/lbf/hr; part = thrust used / thrust available (small engines burn relatively more when throttled)"""
    e = d["engine"]; return (1 + 0.45 * (1 - min(part, 1)) ** 2) * (e["tsfc_a"] + e["tsfc_b"] * m) * math.sqrt(isa(h)[2] / T0)
