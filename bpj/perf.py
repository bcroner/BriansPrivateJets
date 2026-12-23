"""Mission, climb, field length."""
import math
from . import geom
from .atmos import isa, G, RHO0
from .engine import thrust, tsfc
NM = 6076.12

def ld(p, W, S, h, m):
    rho, _, _, a, _ = isa(h); q = .5 * rho * (m * a) ** 2; cl = W / (q * S)
    return cl / p.cd(cl, m, h), cl

def roc(d, p, W, h, m, frac=1.0):
    """Steady climb rate, ft/min. frac = fraction of engines operating."""
    L, cl = ld(p, W, d["wing"]["area_ft2"], h, m); D = W / L
    if frac < 1: D *= 1.12                                   # windmilling and yaw trim
    return (thrust(d, h, m) * frac - D) / W * m * isa(h)[3] * 60

def climb_mach(h, mc):
    kt = 250 if h < 10000 else 270                           # approx. calibrated speed schedule, kt
    v = kt * 1.68781 * math.sqrt(RHO0 / isa(h)[0]); return min(mc, v / isa(h)[3])

def ceiling(d, p, W, m, need=300, frac=1.0):
    h = 5000
    while h < 60000 and roc(d, p, W, h, min(m, climb_mach(h, m)), frac) > need: h += 250
    return h

def climb(d, p, W, h1, mc, h0=1500):
    x = t = 0; h = h0; W0 = W
    while h < h1:
        dh = min(1000, h1 - h); hm = h + dh / 2; m = climb_mach(hm, mc)
        r = max(roc(d, p, W, hm, m) * 0.93, 60); dt = dh / r * 60   # 7% for acceleration
        W -= thrust(d, hm, m) * tsfc(d, hm, m) * dt / 3600
        x += m * isa(hm)[3] * dt; t += dt; h += dh
    return W0 - W, x / NM, t / 60

def reserve(d, p, Wl):
    """100 nm alternate, then 30 min hold at 5,000 ft (NBAA IFR style)."""
    S = d["wing"]["area_ft2"]
    L, _ = ld(p, Wl, S, 25000, .50); v = .50 * isa(25000)[3] * 3600 / NM
    D = Wl / L
    alt = D * tsfc(d, 25000, .5, D / thrust(d, 25000, .5)) * 100 / v + 0.028 * Wl    # plus missed approach and climb
    def ff(m):
        D = Wl / ld(p, Wl, S, 5000, m)[0]; return D * tsfc(d, 5000, m, D / thrust(d, 5000, m))
    best = min(ff(m / 100) for m in range(24, 40))
    return alt + 0.5 * best

def mission(d, p, tow, zfw, mach=None):
    """Fly fuel = tow - zfw to reserves. Range in nm includes a 3% route allowance."""
    m = mach or d["cruise_mach"]; S = d["wing"]["area_ft2"]
    W = tow - 0.004 * tow                                     # takeoff and climb to 1,500 ft
    h = max(25000, min(d["max_alt_ft"], 2000 * ((ceiling(d, p, W, m)) // 2000) + 1000))
    f, x, t = climb(d, p, W, h, m); W -= f; h_init = h
    end = zfw + reserve(d, p, zfw * 1.08)
    desc_x, desc_f = h / 1000 * 2.7, 0.006 * zfw; x += desc_x; end += desc_f; t += desc_x / 300 * 60
    lds = []
    v = m * isa(h)[3] * 3600 / NM
    while W > end:
        if h + 2000 <= d["max_alt_ft"] and roc(d, p, W, h + 2000, m) > 300: h += 2000; W -= 0.0015 * W
        L, cl = ld(p, W, S, h, m); ff = W / L * tsfc(d, h, m, W / L / thrust(d, h, m))
        dt = min(0.05, (W - end) / ff); W -= ff * dt; x += v * dt; t += dt * 60; lds.append(L)
        if dt < 1e-6: break
    return {"range_nm": 0.97 * x, "time_min": t, "h_init": h_init, "h_final": h, "ld": sum(lds) / max(len(lds), 1), "ktas": v, "reserve_lb": end - zfw - desc_f}

def field(d, p, W, h=0, extra=0.0):
    """Balanced field and one-engine-out gradient. extra = DMVE thrust, lbf, which stays on if a jet fails."""
    w = d["wing"]; e = d["engine"]; rho = isa(h)[0]; S = w["area_ft2"]; sig = rho / RHO0
    T = e["n"] * e["thrust_lbf"] * min(1, sig * 1.12)
    cl2 = w["clmax_to"] / 1.44
    cd2 = p.cd(cl2, .2, 0) + 0.020                             # takeoff flap, OEI yaw; gear up
    gam = T / e["n"] * (e["n"] - 1) * 0.88 / W + extra / W - cd2 / cl2     # second-segment gradient at V2
    Tav = .75 * T * (5 + e["bpr"]) / (4 + e["bpr"]) + extra
    U = .01 * w["clmax_to"] + .02
    bfl = .863 / (1 + 2.3 * (gam - .024)) * (W / S / (rho * G * cl2) + 35) * (1 / (Tav / W - U) + 2.7) + 655 / math.sqrt(sig)
    return bfl, gam

def landing(d, W, h=0):
    w = d["wing"]; sig = isa(h)[0] / RHO0
    vs = math.sqrt(2 * W / (isa(h)[0] * w["area_ft2"] * w["clmax_land"]))
    return 80 * W / w["area_ft2"] / (sig * w["clmax_land"]) + 1000, 1.3 * vs / 1.68781
