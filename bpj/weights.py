"""Component empty weights: Raymer transport regressions plus simple system allowances."""
import math
from . import geom

def nz(mtow): return 1.5 * max(2.5, min(3.8, 2.1 + 24000 / (mtow + 10000)))

def empty(d, W, H, lh, V, lv):
    w, f, e = geom.wing(d), d["fuselage"], d["engine"]; N = nz(W); c = lambda s: math.cos(math.radians(s.sweep_c4))
    L, D = f["length_ft"], f["dia_ft"]; o = {}
    o["wing"] = 0.0051 * (W * N) ** .557 * w.S ** .649 * w.ar ** .5 * w.tc_root ** -.4 * (1 + w.taper) ** .1 / c(w) * (0.12 * w.S) ** .1
    o["wing"] += 4.0 * geom.te_extension(d)[2]
    o["htail"] = 0.0379 * (1 + 1.0 / H.b) ** -.25 * W ** .639 * N ** .1 * H.S ** .75 / lh * (0.3 * lh) ** .704 / c(H) * H.ar ** .166 * 1.25 ** .1
    o["vtail"] = 0.0026 * 2 ** .225 * W ** .556 * N ** .536 * lv ** -.5 * V.S ** .5 * lv ** .875 / c(V) * V.ar ** .35 * V.tc_root ** -.5
    kws = .75 * (1 + 2 * w.taper) / (1 + w.taper) * w.b * math.tan(math.radians(w.sweep_c4)) / L
    o["fuselage"] = 0.3280 * 1.06 * 1.0 * (W * N) ** .5 * L ** .25 * geom.fus_wetted(d) ** .302 * (1 + kws) ** .04 * (L / D) ** .1
    o["landing gear"] = 0.040 * W
    T = e["n"] * e["thrust_lbf"]
    o["engines (installed)"] = 1.12 * e["n"] * e["dry_lb"]
    o["nacelles+pylons"] = 0.055 * T
    o["fuel system"] = 0.012 * W
    o["flight controls+hydraulics"] = 0.70 * W ** (2 / 3)
    o["electrical"] = d.get("electrical_lb", 560)
    o["avionics"] = d.get("avionics_lb", 480)
    o["air conditioning, pressurization, ice protection"] = 26 * f["cabin_ft"] + 0.15 * w.S
    o["furnishings+equipment"] = d.get("interior_lb", 62 * d["pax_max"] + 32 * f["cabin_ft"])
    o["paint, oxygen, fire, misc"] = 0.012 * W
    if "hybrid" in d:
        q = d["hybrid"]
        o["DMVE pods (placeholder)"] = q["n"] * q["pod_lb"]
        o["generators+power electronics"] = q["generator_kw"] / q["kw_per_kg"] * 2.2046
    return o

def oew(d, W, *t):
    """Operating empty weight: empty + crew + unusable fuel, oil and cabin supplies."""
    return sum(empty(d, W, *t).values()) * (1 + d.get("weight_margin", 0)) + d["crew"] * 200 + d.get("operating_items_lb", 110)
