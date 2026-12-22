"""First-pass loads: V-n, gust, wing root bending and spar caps, cabin pressure."""
import math
from . import geom, aero, weights
from .atmos import isa, G, RHO0

def loads(d, W, zfw, h_max):
    w = geom.wing(d); f = d["fuselage"]
    n = weights.nz(W) / 1.5
    vc = 300 * 1.68781                                         # design cruise, equivalent airspeed
    a = aero.cla(w, .45); mu = 2 * (zfw / w.S) / (RHO0 * w.mac * a * G)
    kg = .88 * mu / (5.3 + mu); ng = 1 + kg * RHO0 * 50 * vc * a / (2 * zfw / w.S)   # 50 ft/s derived gust
    nlim = max(n, ng)
    # Elliptic lift; relief from wing structure only (zero wing fuel is critical), at the side of body
    y0 = f["dia_ft"] / 2; s = w.semi; N = 2000; M = 0
    for i in range(N):
        y = y0 + (s - y0) * (i + .5) / N
        l = 4 * zfw / (math.pi * w.b) * math.sqrt(max(0, 1 - (y / s) ** 2))
        ws = 0.10 * W / w.S * w.chord(y)
        M += nlim * (l - ws) * (y - y0) * (s - y0) / N
    c = w.chord(y0); hbox = .85 * w.tc_root * c
    Mult = 1.5 * M; cap = Mult / hbox / 58000                  # in2 per cover, 58 ksi ultimate (7xxx/2xxx effective)
    dp = (isa(f["cabin_alt_ft"])[1] - isa(h_max)[1]) / 144
    r = f["dia_ft"] * 6
    return {"n_limit_maneuver": n, "n_limit_gust": ng, "n_ultimate": 1.5 * nlim, "root_moment_ult_ftlb": Mult, "spar_box_depth_in": hbox * 12,
            "cover_area_in2": cap, "cabin_dp_psi": dp, "skin_t_in": dp * r / 12000, "skin_hoop_ksi_at_0p050": dp * r / .050 / 1000}
