"""Planform geometry shared by the analysis and the CAD model."""
import json, math
from dataclasses import dataclass

@dataclass
class Surface:
    S: float; ar: float; taper: float; sweep_c4: float; tc_root: float; tc_tip: float
    vertical: bool = False
    @property
    def b(self): return math.sqrt(self.ar * self.S)          # full span, or height if vertical
    @property
    def semi(self): return self.b if self.vertical else self.b / 2
    @property
    def cr(self): return 2 * self.S / (self.b * (1 + self.taper))
    @property
    def ct(self): return self.cr * self.taper
    @property
    def mac(self): return 2 / 3 * self.cr * (1 + self.taper + self.taper ** 2) / (1 + self.taper)
    @property
    def y_mac(self): return self.semi / 3 * (1 + 2 * self.taper) / (1 + self.taper)
    @property
    def tan_le(self): return math.tan(math.radians(self.sweep_c4)) + 0.25 * (self.cr - self.ct) / self.semi
    def chord(self, y): return self.cr + (self.ct - self.cr) * y / self.semi
    @property
    def x_ac(self): return self.y_mac * self.tan_le + 0.25 * self.mac   # aft of root leading edge

def load(path):
    with open(path) as f: return json.load(f)

def wing(d):
    w = d["wing"]
    return Surface(w["area_ft2"], w["ar"], w["taper"], w["sweep_c4_deg"], w["tc_root"], w["tc_tip"])

def te_extension(d):
    """Inboard trailing-edge extension that gives the main gear structure to mount on.
    Returns (added root chord, spanwise station where it ends, total area for both sides)."""
    e = d["wing"].get("te_ext")
    if not e: return 0.0, 0.0, 0.0
    return e["root_ft"], e["y_end_ft"], e["root_ft"] * e["y_end_ft"]

def te_x(d, y):
    """Trailing edge, ft aft of the root leading edge."""
    w = wing(d); a, ye, _ = te_extension(d)
    return y * w.tan_le + w.chord(y) + (a * (1 - y / ye) if ye and y < ye else 0)

def tails(d, x_wing_ac):
    """Size both tails from volume coefficients. Fin tip ends at the fuselage tail; T-tail on top."""
    w, L = wing(d), d["fuselage"]["length_ft"]
    v, h = d["vtail"], d["htail"]
    lv = lh = 0.45 * L
    for _ in range(60):
        V = Surface(v["vol"] * w.b * w.S / lv, v["ar"], v["taper"], v["sweep_c4_deg"], v["tc"], v["tc"], True)
        H = Surface(h["vol"] * w.mac * w.S / lh, h["ar"], h["taper"], h["sweep_c4_deg"], h["tc"], h["tc"])
        xv = L - 2.0 - V.cr                       # fin root leading edge
        xh = xv + V.semi * V.tan_le + 0.10 * V.ct # tailplane root leading edge
        lv, lh = xv + V.x_ac - x_wing_ac, xh + H.x_ac - x_wing_ac
    return H, xh, lh, V, xv, lv

def fus_radius(d, x):
    """Outer radius and centreline height of the round fuselage at station x (ft)."""
    f = d["fuselage"]; L, R, n = f["length_ft"], f["dia_ft"] / 2, f["nose_ft"]
    xt = n + f["cabin_ft"]
    if x < n:
        s = max(x, 0) / n
        return R * (1 - (1 - s) ** 1.9) ** 0.62, -0.28 * R * (1 - s) ** 2
    if x > xt:
        s = (x - xt) / (L - xt)
        return R * (1 - 0.88 * s ** 1.75), 0.55 * R * s ** 1.6
    return R, 0.0

def fus_wetted(d, n=400):
    L = d["fuselage"]["length_ft"]; dx = L / n; A = 0
    for i in range(n):
        r0, r1 = fus_radius(d, i * dx)[0], fus_radius(d, (i + 1) * dx)[0]
        A += math.pi * (r0 + r1) * math.hypot(dx, r1 - r0)
    return A
