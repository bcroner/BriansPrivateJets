"""BPJ-1H: two jets plus two electric Dark Matter Vectoring Engines (DMVE).

    python3 -m bpj.hybrid                      # BPJ-1H: what would the DMVE have to do?
    python3 -m bpj.hybrid design/bpj2h.json    # BPJ-2H: round the world, DMVE efficiency assumed

No DMVE exists and no test data exists, so it is treated as a black box with one unknown:

    eta = (thrust x airspeed) / (electrical power in)

eta = 1 is a perfect engine. An engine powered only by the onboard generators cannot exceed 1,
whatever its mechanism, because that would put out more energy than it takes in.
This module finds the range for any eta, and the eta that a nonstop circumnavigation would need.
"""
import json, math, sys
from . import geom, sizing, perf, aero
from .atmos import isa, G, RHO0
from .engine import thrust, tsfc
EARTH_NM = 21639.0                      # great circle
LBF, KT = 4.44822, 0.514444
FTLBF_S_PER_KW = 737.562

def setup(d):
    r = sizing.analyse(d, d["mtow_lb"]); return r

def dmve_thrust(d, v, eta):
    """Available DMVE thrust, lbf, at v ft/s: rated thrust or generator power, whichever is less."""
    q = d["hybrid"]; return min(q["n"] * q["thrust_lbf"], eta * q["generator_kw"] * FTLBF_S_PER_KW / v)

def dmve_fuel(d, T, v, eta):
    """Generator fuel flow, lb/hr, for DMVE thrust T at v ft/s."""
    return T * v / FTLBF_S_PER_KW / eta * d["hybrid"]["generator_lb_per_kwh"]

def climb_rate(d, p, W, h, m, eta, jets=1.0, dmve=1.0):
    v = m * isa(h)[3]; L, _ = perf.ld(p, W, d["wing"]["area_ft2"], h, m)
    return (thrust(d, h, m) * jets + dmve_thrust(d, v, eta) * dmve - W / L) / W * v * 60

def fly(d, eta, r=None, payload=None, trace=False):
    """Four-engine climb to 41,000 ft, then DMVE-only cruise down to jet reserves."""
    r = r or setup(d); p, q, S, m = r["p"], d["hybrid"], d["wing"]["area_ft2"], d["cruise_mach"]
    pay = d["pax_design"] * d["pax_lb"] if payload is None else payload
    zfw = r["oew"] + pay; fuel = min(d["mtow_lb"] - zfw, r["fuel_max"]); W = zfw + fuel
    W -= 0.004 * W; x = t = 0.0; h = 1500.0; H = q["cruise_alt_ft"]
    while h < H:
        dh = min(1000, H - h); hm = h + dh / 2; mm = perf.climb_mach(hm, m); v = mm * isa(hm)[3]
        rc = 0.93 * climb_rate(d, p, W, hm, mm, eta)
        if rc < 100: raise ValueError(f"cannot climb through {hm:.0f} ft")
        dt = dh / rc / 60
        W -= dt * (thrust(d, hm, mm) * tsfc(d, hm, mm) + dmve_fuel(d, dmve_thrust(d, v, eta), v, eta))
        x += v * 3600 / perf.NM * dt; t += dt; h += dh
    W_top, x_top = W, x; v = m * isa(H)[3]; kt = v * 3600 / perf.NM
    end = zfw + perf.reserve(d, p, zfw * 1.08) + 0.006 * zfw; tr = []; short = 0.0
    while W > end:
        D = W / perf.ld(p, W, S, H, m)[0] * (1 + q["jets_off_drag"])
        if D > dmve_thrust(d, v, eta): short = max(short, D / dmve_thrust(d, v, eta) - 1)
        ff = dmve_fuel(d, D, v, eta); dt = min(0.25, (W - end) / ff); W -= ff * dt; x += kt * dt; t += dt
        if trace: tr.append((x, W))
        if dt < 1e-9: break
    x += H / 1000 * 2.7
    D0 = W_top / perf.ld(p, W_top, S, H, m)[0] * (1 + q["jets_off_drag"])
    return {"range_nm": 0.97 * x, "hours": t, "fuel_lb": fuel, "climb_fuel_lb": d["mtow_lb"] - W_top, "cruise_drag_lbf": D0, "cruise_kw": D0 * v / FTLBF_S_PER_KW / eta,
            "n_per_kw": 1000 * eta / (v * 0.3048), "thrust_shortfall": short, "ktas": kt, "trace": tr, "zfw": zfw}

def required_eta(d, target=EARTH_NM, r=None):
    lo, hi = 1.0, 60.0
    for _ in range(50):
        m = (lo + hi) / 2
        if fly(d, m, r)["range_nm"] < target: lo = m
        else: hi = m
    return hi

def takeoff(d, p, W, jets, dmve):
    """Second-segment climb gradient with the given number of each engine working."""
    c = d["wing"]["clmax_to"] / 1.44; cd = p.cd(c, .2, 0) + 0.020
    return (jets * d["engine"]["thrust_lbf"] * 0.88 + dmve * d["hybrid"]["thrust_lbf"]) / W - cd / c

def jets_only_range(d, p, W, zfw):
    """How far the jets alone could go from W at 25,000 ft, keeping no reserve."""
    S = d["wing"]["area_ft2"]; h, m = d["hybrid"].get("divert_alt_ft", 25000), d["hybrid"].get("divert_mach", .50); x = 0; v = m * isa(h)[3] * 3600 / perf.NM
    while W > zfw:
        D = W / perf.ld(p, W, S, h, m)[0]; W -= D * tsfc(d, h, m, D / thrust(d, h, m)) * .1; x += v * .1
    return x

def dark_matter_supply(T_lbf, v):
    """Collector area (m2) if thrust came from stopping, or converting, the local dark matter flow."""
    rho = 0.3 * 1.78266e-27 * 1e6; u = 2.3e5; T = T_lbf * LBF            # 0.3 GeV/cm3, 230 km/s
    return {"stop_the_flow_m2": T / (rho * u * u), "convert_all_mass_m2": T * v * .3048 / (rho * u * (2.998e8) ** 2)}

def study(d):
    r = setup(d); p = r["p"]; W = d["mtow_lb"]; out = {"name": d["name"], "mtow_lb": W, "oew_lb": r["oew"]}
    E = required_eta(d, r=r); m = d["cruise_mach"]; v = m * isa(41000)[3]
    keep = lambda q: {k: a for k, a in q.items() if k not in ("trace", "zfw")}
    out["cases"] = {f"eta_{e}": keep(fly(d, e, r)) for e in (0.8, 1.0)}; out["cases"]["circumnavigation"] = {"eta": E, **keep(fly(d, E, r))}
    g = json.loads(json.dumps(d)); g["hybrid"]["generator_lb_per_kwh"] = 0.40; out["range_eta1_45pct_generator_nm"] = fly(g, 1.0, setup(g))["range_nm"]
    f = fly(d, E, r, trace=True); out["jets_only_diversion_nm"] = {str(k): jets_only_range(d, p, min(f["trace"], key=lambda a: abs(a[0] - k))[1], f["zfw"]) for k in (5000, 10000, 15000, 18000)}
    out["takeoff_gradient"] = {"all_four": takeoff(d, p, W, 2, 2), "one_jet_failed": takeoff(d, p, W, 1, 2), "one_dmve_failed": takeoff(d, p, W, 2, 1), "both_dmve_failed": takeoff(d, p, W, 2, 0), "one_jet_and_both_dmve_failed": takeoff(d, p, W, 1, 0)}
    Wt = W - f["climb_fuel_lb"]
    out["climb_rate_41000_fpm"] = {"all_four": climb_rate(d, p, Wt, 41000, m, 1.0), "jets_only": climb_rate(d, p, Wt, 41000, m, 1.0, dmve=0), "dmve_only": climb_rate(d, p, Wt, 41000, m, 1.0, jets=0)}
    out["photon_thruster_n_per_kw"] = 1e3 / 2.998e8; out["perfect_engine_n_per_kw"] = 1000 / (v * .3048)
    out["dark_matter_collector"] = dark_matter_supply(f["cruise_drag_lbf"], v)
    out["fuel_fraction_needed_pct"] = {str(ld): 100 * (1 - math.exp(-EARTH_NM / breguet(ld))) for ld in (14, 20, 25, 30, 37)}
    s = sizing.report(d, r); out["stability"] = {k: s["stability"][k] for k in ("static_margin_aft", "cg_fwd_pct_mac", "cg_aft_pct_mac", "neutral_point_pct_mac")}; out["geometry_ft"] = s["geometry_ft"]
    return out

def breguet(ld, gen=0.40, prop=0.85):
    """Range per unit ln(weight ratio), nm: generator efficiency x electric propulsor efficiency x L/D x fuel energy / g."""
    return ld * gen * prop * 43.2e6 / 9.80665 / 1852

def mission(d):
    """Round-the-world mission at the assumed efficiency d["mission_eta"], and what happens if that is wrong."""
    r = setup(d); p, W, E = r["p"], d["mtow_lb"], d["mission_eta"]; f = fly(d, E, r, trace=True); s = sizing.report(d, r); q = d["hybrid"]
    at = lambda x: min(f["trace"], key=lambda a: abs(a[0] - x))[1]; Wt = W - f["climb_fuel_lb"]; m = d["cruise_mach"]; X = q["n"] * q["thrust_lbf"]
    used = W - at(EARTH_NM)
    t = lambda j, k: takeoff(d, p, W, j, k)
    return {"name": d["name"], "assumed_eta": E, "weights_lb": {"mtow": W, "oew": r["oew"], "fuel": f["fuel_lb"], "payload": d["pax_design"] * d["pax_lb"], "fuel_volume_limit": r["fuel_max"], "components": s["weights_lb"]["components"]},
      "range_nm": f["range_nm"], "ktas": f["ktas"], "hours_round_world": EARTH_NM / f["ktas"], "fuel_used_round_world_lb": used, "fuel_left_round_world_lb": f["fuel_lb"] - used,
      "eta_needed_round_world": required_eta(d, r=r), "cruise_drag_lbf": f["cruise_drag_lbf"], "cruise_ld": Wt / f["cruise_drag_lbf"], "cruise_electrical_kw": f["cruise_kw"], "cruise_thrust_power_kw": f["cruise_kw"] * E, "n_per_kw": f["n_per_kw"],
      "range_by_eta_nm": {str(e): fly(d, e, r)["range_nm"] for e in (4, 6, 8, 10)},
      "jets_only_range_nm": {str(x): jets_only_range(d, p, at(x) if x else W, f["zfw"]) for x in (0, 5000, 10000, 15000, 20000, 21600)},
      "climb_rate_41000_fpm": {"all_four": climb_rate(d, p, Wt, 41000, m, E), "jets_only": climb_rate(d, p, Wt, 41000, m, E, dmve=0), "dmve_only": climb_rate(d, p, Wt, 41000, m, E, jets=0)},
      "takeoff_gradient": {"all_four": t(2, 2), "one_jet_failed": t(1, 2), "one_dmve_failed": t(2, 1), "both_dmve_failed": t(2, 0), "one_jet_and_both_dmve_failed": t(1, 0)},
      "takeoff_ft": perf.field(d, p, W, 0, X)[0], "takeoff_no_dmve_ft": perf.field(d, p, W)[0], "landing_end_of_trip_ft": perf.landing(d, at(EARTH_NM))[0], "landing_mlw_ft": s["performance"]["landing_ft"],
      "stability": s["stability"], "structure": s["structure"], "geometry_ft": s["geometry_ft"]}

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "design/bpj1h.json"
    d = geom.load(path); o = mission(d) if "mission_eta" in d else study(d); json.dump(o, open(path.replace(".json", "_results.json"), "w"), indent=1); print(json.dumps(o, indent=1))
