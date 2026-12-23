"""Close the design: take-off weight, wing position, tail sizes, performance."""
import math
from . import geom, aero, weights, perf, stab, struct

def fuel_volume_lb(d):
    w = geom.wing(d); tau = w.tc_tip / w.tc_root; l = w.taper
    return .54 * w.S ** 2 / w.b * w.tc_root * (1 + l * math.sqrt(tau) + l * l * tau) / (1 + l) ** 2 * 7.4805 * 6.7

def place_wing(d, W, fuel):
    """Slide the wing until the aft-most loaded CG gives the target static margin."""
    w = geom.wing(d); lo, hi = 0.2 * d["fuselage"]["length_ft"], 0.65 * d["fuselage"]["length_ft"]
    for _ in range(50):
        xw = (lo + hi) / 2; T = geom.tails(d, xw + w.x_ac)
        aft = max(x for _, x in stab.envelope(d, W, xw, T, fuel).values())
        sm = (stab.neutral(d, xw, T[0], T[1]) - aft) / w.mac
        if sm < d["target_static_margin"]: lo = xw
        else: hi = xw
    return xw, T

def analyse(d, W, xw=None, fuel_cap=None):
    fuel_max = fuel_cap or fuel_volume_lb(d); w = geom.wing(d)
    xw, T = place_wing(d, W, fuel_max)
    H, xh, lh, V, xv, lv = T; p = aero.Polar(d, H, V)
    oew = weights.oew(d, W, H, lh, V, lv); pay = d["pax_design"] * d["pax_lb"]
    fuel = min(W - oew - pay, fuel_max)
    return {"W": W, "xw": xw, "T": T, "p": p, "oew": oew, "fuel": fuel, "fuel_max": fuel_max, "tow": oew + pay + fuel,
            "mis": perf.mission(d, p, oew + pay + fuel, oew + pay)}

def size(d):
    """Find the MTOW whose design mission range equals the target."""
    lo, hi = 13000.0, 24000.0
    for _ in range(22):
        W = (lo + hi) / 2; r = analyse(d, W)
        if r["mis"]["range_nm"] < d["design_range_nm"] and r["fuel"] < r["fuel_max"]: lo = W
        else: hi = W
    r = analyse(d, math.ceil(hi / 50) * 50)
    if r["mis"]["range_nm"] < d["design_range_nm"] - 5:
        raise ValueError("wing cannot hold enough fuel: %.0f nm" % r["mis"]["range_nm"])
    return report(d, r)

def report(d, r):
    W = r["W"]; w = geom.wing(d); H, xh, lh, V, xv, lv = r["T"]; p = r["p"]; m = d["cruise_mach"]
    env = stab.envelope(d, W, r["xw"], r["T"], r["fuel_max"]); np_ = stab.neutral(d, r["xw"], H, xh)
    xle = r["xw"] + w.y_mac * w.tan_le; pc = lambda x: 100 * (x - xle) / w.mac
    cgs = [x for _, x in env.values()]; fwd, aft = min(cgs), max(cgs)
    mzfw = r["oew"] + d["max_payload_lb"]; mlw = max(0.915 * W, mzfw + 1100)
    bfl, gam = perf.field(d, p, W); hbfl, hgam = perf.field(d, p, W, 5000); ldg, vref = perf.landing(d, mlw)
    Wm = r["tow"] - 0.4 * r["fuel"]
    vmax = 0
    for h in range(29000, 43000, 2000):
        for mm in range(60, int(d["mmo"] * 100) + 1):
            if perf.roc(d, p, Wm, h, mm / 100) > 0: vmax = max(vmax, mm / 100 * perf.isa(h)[3] / 1.68781)
    full = perf.mission(d, p, min(W, r["oew"] + 1600 + r["fuel_max"]), r["oew"] + 1600)
    ferry = perf.mission(d, p, min(W, r["oew"] + r["fuel_max"]), r["oew"])
    s = struct.loads(d, W, mzfw, d["max_alt_ft"])
    x_main = aft + d["gear"].get("aft_of_cg_ft", 0.13 * w.mac + 0.25); nx = d["gear"]["nose_x_ft"]
    nose = lambda x: 100 * (x_main - x) / (x_main - nx)
    return {
      "name": d["name"],
      "weights_lb": {"mtow": W, "oew": r["oew"], "mzfw": mzfw, "mlw": mlw, "fuel_design": r["fuel"], "fuel_volume_limit": r["fuel_max"], "payload_design": d["pax_design"] * d["pax_lb"], "payload_full_fuel": W - r["oew"] - r["fuel_max"],
                     "components": weights.empty(d, W, H, lh, V, lv)},
      "geometry_ft": {"wing_x_le": r["xw"], "wing_span": w.b, "wing_root_chord": w.cr, "wing_tip_chord": w.ct, "mac": w.mac, "htail_area": H.S, "htail_span": H.b, "htail_x_le": xh, "vtail_area": V.S, "vtail_height": V.b, "vtail_x_le": xv, "main_gear_x": x_main},
      "aero": {"cd0_cruise": aero.cd0(d, H, V, 41000, m), "oswald_e": aero.oswald(d), "cruise_ld": r["mis"]["ld"]},
      "performance": {"range_nm": r["mis"]["range_nm"], "cruise_ktas": r["mis"]["ktas"], "block_hr": r["mis"]["time_min"] / 60, "cruise_alt_start_ft": r["mis"]["h_init"], "cruise_alt_end_ft": r["mis"]["h_final"], "reserve_lb": r["mis"]["reserve_lb"],
                      "range_8pax_nm": full["range_nm"], "range_ferry_nm": ferry["range_nm"], "vmax_ktas": vmax, "roc_sl_fpm": perf.roc(d, p, W, 1500, .38), "roc_oei_fpm": perf.roc(d, p, W, 1500, .30, .5),
                      "ceiling_oei_ft": perf.ceiling(d, p, Wm, .45, 100, .5), "takeoff_bfl_ft": bfl, "takeoff_bfl_5000ft_ft": hbfl, "oei_gradient": gam, "oei_gradient_5000ft": hgam, "landing_ft": ldg, "vref_kt": vref},
      "stability": {"cg_fwd_pct_mac": pc(fwd), "cg_aft_pct_mac": pc(aft), "neutral_point_pct_mac": pc(np_), "static_margin_aft": (np_ - aft) / w.mac, "static_margin_fwd": (np_ - fwd) / w.mac,
                    "tail_cl_landing_fwd_cg": stab.trim_clh(d, mlw, fwd, r["xw"], H, xh), "fin_cl_engine_out": stab.vmc_fin(d, r["oew"] + 1500, V, xv, aft), "nose_gear_load_pct": [nose(aft), nose(fwd)],
                    "cg_cases": {k: {"lb": a, "pct_mac": pc(x)} for k, (a, x) in env.items()}},
      "structure": s}
