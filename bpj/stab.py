"""Centre of gravity, neutral point, and tail checks."""
import math
from . import geom, aero, weights
from .atmos import RHO0

def neutral(d, xw, H, xh, m=0.7):
    """Stick-fixed neutral point, ft from nose."""
    w = geom.wing(d); f = d["fuselage"]
    aw, ah = aero.cla(w, m), aero.cla(H, m)
    de = 2 * aw / (math.pi * w.ar)
    dn = 0.95 * H.S / w.S * ah * (1 - de)
    pos = (xw + 0.25 * w.cr) / f["length_ft"]; kf = 0.0115 + 0.05 * max(0, pos - 0.4)   # per degree
    cmf = kf * f["dia_ft"] ** 2 * f["length_ft"] / (w.mac * w.S) * 57.3
    return (aw * (xw + w.x_ac) + dn * (xh + H.x_ac) - cmf * w.mac) / (aw + dn)

def cg_items(d, W, xw, T):
    H, xh, lh, V, xv, lv = T; w = geom.wing(d); f = d["fuselage"]; e = d["engine"]; L = f["length_ft"]
    e_w = weights.empty(d, W, H, lh, V, lv); xc = xw + w.y_mac * w.tan_le + 0.42 * w.mac
    xe = e["x_front_ft"] + 0.45 * e["nac_len_ft"]; cab = f["nose_ft"] + f["cabin_ft"] / 2
    gear = 0.15 * d["gear"]["nose_x_ft"] + 0.85 * (xw + w.y_mac * w.tan_le + 0.60 * w.mac)
    pos = {"wing": xc, "htail": xh + .45 * H.cr, "vtail": xv + V.y_mac * V.tan_le + .42 * V.mac, "fuselage": .45 * L, "landing gear": gear,
           "engines (installed)": xe, "nacelles+pylons": xe, "fuel system": xc, "flight controls+hydraulics": .55 * L,
           "electrical": .42 * L, "avionics": 0.13 * L, "air conditioning, pressurization, ice protection": .56 * L,
           "furnishings+equipment": cab, "paint, oxygen, fire, misc": .45 * L}
    if "hybrid" in d:
        y = d["hybrid"]["y_ft"]; pos["DMVE pods (placeholder)"] = xw + y * w.tan_le + 0.35 * w.chord(y); pos["generators+power electronics"] = d["hybrid"]["generator_x_ft"]
    items = [(k, v, pos[k]) for k, v in e_w.items()]
    items.append(("weight growth margin", d.get("weight_margin", 0) * sum(e_w.values()), sum(i[1] * i[2] for i in items) / sum(e_w.values())))
    return items + [("crew", d["crew"] * 200, 8.6), ("operating items", d.get("operating_items_lb", 110), cab)]

def envelope(d, W, xw, T, fuel_max):
    """CG (weight, x) over loading states."""
    w = geom.wing(d); f = d["fuselage"]; it = cg_items(d, W, xw, T)
    m0 = sum(i[1] for i in it); M0 = sum(i[1] * i[2] for i in it)
    xf = xw + w.y_mac * w.tan_le + 0.40 * w.mac
    n = d["pax_max"]; seats = [f["nose_ft"] + 3.5 + (i // 2) * d.get("seat_pitch_ft", 3.55) for i in range(n)]
    out = {"operating empty": (m0, M0 / m0)}
    def add(name, idx, bag, fuel):
        fuel = min(fuel, W - m0 - len(idx) * d["pax_lb"] - bag, fuel_max)
        m = m0 + len(idx) * d["pax_lb"] + bag + fuel
        M = M0 + sum(seats[i] for i in idx) * d["pax_lb"] + bag * 0.70 * f["length_ft"] + fuel * xf
        out[name] = (m, M / m)
    a = list(range(n))
    bag = d.get("bags_lb", 600); k = n // 2
    add(f"{n} pax + bags, no fuel", a, bag, 0); add(f"{n} pax + bags, fuel to MTOW", a, bag, 1e9)
    add(f"{k} front pax, no fuel", a[:k], 0, 0); add(f"{n - k} rear pax + bags, no fuel", a[k:], bag, 0)
    add(f"{k} pax, full fuel", a[:k], 0, 1e9); add("no pax, full fuel", [], 0, 1e9); add("no pax, 1,000 lb fuel", [], 0, 1000)
    return out

def trim_clh(d, W, x_cg, xw, H, xh):
    """Tailplane CL needed at approach stall CL with landing flap (negative = down)."""
    w = geom.wing(d); cl = d["wing"]["clmax_land"] / 1.0; cm0 = -0.30
    cm = cm0 + cl * (x_cg - (xw + w.x_ac)) / w.mac
    return cm * w.S * w.mac / (0.95 * H.S * (xh + H.x_ac - x_cg))

def vmc_fin(d, W, V, xv, x_cg):
    """Fin CL needed to hold one engine out at 1.13 Vs takeoff."""
    w = d["wing"]; e = d["engine"]; q = 1.13 ** 2 * W / (w["area_ft2"] * w["clmax_to"])
    return e["thrust_lbf"] * 1.08 * 0.9 * e["y_ft"] / (q * V.S * (xv + V.x_ac - x_cg))
