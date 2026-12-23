"""Drag build-up (flat-plate friction, form factors, Korn wave drag) and lift slopes."""
import math
from . import geom
from .atmos import isa

def cf(re, m): return 0.455 / (math.log10(re) ** 2.58 * (1 + 0.144 * m * m) ** 0.65)

def cd0(d, H, V, h, m):
    rho, _, _, a, mu = isa(h); u = rho * m * a / mu
    w = geom.wing(d); f = d["fuselage"]; e = d["engine"]
    out = {}
    def surf(s, Swet, q):
        t = (s.tc_root + s.tc_tip) / 2
        ff = (1 + 0.6 / 0.38 * t + 100 * t ** 4) * 1.34 * m ** 0.18 * math.cos(math.radians(s.sweep_c4)) ** 0.28
        # 15 percent of chord laminar
        c = 0.85 * cf(u * s.mac, m) + 0.15 * 1.328 / math.sqrt(u * s.mac * .15)
        return c * max(ff, 1.0) * q * Swet / w.S
    Sexp = w.S - f["dia_ft"] * w.chord(f["dia_ft"] / 2) + geom.te_extension(d)[2]
    out["wing"] = surf(w, 2.05 * Sexp, 1.05)
    out["htail"] = surf(H, 2.05 * H.S, 1.04)
    out["vtail"] = surf(V, 2.05 * V.S, 1.04)
    fr = f["length_ft"] / f["dia_ft"]
    out["fuselage"] = cf(u * f["length_ft"], m) * (1 + 60 / fr ** 3 + fr / 400) * geom.fus_wetted(d) / w.S
    fn = e["nac_len_ft"] / e["nac_dia_ft"]
    Sn = 0.9 * math.pi * e["nac_dia_ft"] * e["nac_len_ft"] * e["n"]
    out["nacelles+pylons"] = cf(u * e["nac_len_ft"], m) * (1 + 0.35 / fn) * 1.3 * Sn * 1.15 / w.S
    out["leaks, gaps, antennas, trim"] = d.get("excrescence", 0.22) * sum(out.values())
    return out

def oswald(d):
    w = geom.wing(d)
    return 1 / (1.05 + 0.007 * math.pi * w.ar) * (1 - 0.0004 * w.sweep_c4) * d.get("winglet_e", 1.0)

def wave(d, cl, m):
    w = geom.wing(d); c = math.cos(math.radians(w.sweep_c4)); t = (w.tc_root + w.tc_tip) / 2
    mdd = 0.925 / c - t / c ** 2 - cl / (10 * c ** 3)
    mcr = mdd - (0.1 / 80) ** (1 / 3)
    return 20 * max(0.0, m - mcr) ** 4

class Polar:
    """CD(CL, M, h); caches the friction build-up."""
    def __init__(self, d, H, V): self.d, self.H, self.V, self.c = d, H, V, {}; self.k = 1 / (math.pi * d["wing"]["ar"] * oswald(d))
    def cd(self, cl, m, h):
        key = (round(m, 2), round(h / 1000))
        if key not in self.c: self.c[key] = sum(cd0(self.d, self.H, self.V, key[1] * 1000, max(key[0], .1)).values())
        return self.c[key] + self.k * cl * cl + wave(self.d, cl, m)

def cla(s, m=0.0, ar=None):
    """Lift slope per radian (Helmbold/DATCOM form)."""
    A = ar or s.ar; b2 = 1 - m * m; t = math.tan(math.radians(s.sweep_c4))
    return 2 * math.pi * A / (2 + math.sqrt(4 + A * A * b2 / 0.95 ** 2 * (1 + t * t / b2)))
