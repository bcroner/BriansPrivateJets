"""Landing gear geometry and first checks for BPJ-2H.   python3 -m bpj.gear

Z up from the fuselage centreline, X aft from the nose, ft. "Static" = parked at takeoff weight.
"""
import json, math, sys
from . import geom, hybrid, stab

def tire(load):
    """Raymer transport regression: (diameter, width) in inches for a wheel load in lb."""
    return 1.63 * load ** .315, 0.1043 * load ** .480

def pod(d, xw):
    w, q = geom.wing(d), d["hybrid"]; y = q["y_ft"]; c = w.chord(y); r = q["pod_dia_ft"] / 2
    zw = -0.70 * d["fuselage"]["dia_ft"] / 2; zl = zw + y * math.tan(math.radians(d["wing"]["dihedral_deg"]))
    return {"y": y, "r": r, "z": zl - .06 * c - r - .30, "x": xw + y * w.tan_le + .30 * c}

def layout(d):
    r = hybrid.setup(d); w, f, g = geom.wing(d), d["fuselage"], d["gear"]; xw = r["xw"]; W = d["mtow_lb"]; R = f["dia_ft"] / 2
    env = stab.envelope(d, W, xw, r["T"], r["fuel_max"]); fwd, aft = min(x for _, x in env.values()), max(x for _, x in env.values())
    xm, xn = aft + g["aft_of_cg_ft"], g["nose_x_ft"]; zg = g["ground_z_ft"]; H = -zg; nm = g["main_wheels_per_leg"]
    fm = lambda x: (x - xn) / (xm - xn)
    D, B = tire(W * fm(aft) / (2 * nm)); dyn = W * (1 - fm(fwd)) + 10 / 32.2 * W * H / (xm - xn)      # nose load while braking at 10 ft/s2
    Dn, Bn = tire(dyn / g["nose_wheels"]); D, B, Dn, Bn = (a / 12 for a in (D, B, Dn, Bn))
    stroke = g["sink_fps"] ** 2 / (2 * 32.2 * .80 * g["gear_load_factor"]); left = stroke / 3 + .25 * D / 2
    yp = g["pivot_y_ft"]; half = (nm - 1) * (g["wheel_gap_ft"] + B) / 2 + B / 2; p = pod(d, xw)
    roll = lambda y, z: math.degrees(math.atan2(z - zg, y - (yp + half)))
    s = w.semi; tip = (-0.70 * R + s * math.tan(math.radians(d["wing"]["dihedral_deg"])))
    # tail strike: lowest line from the main-wheel contact point to the aft body, struts extended
    tail = min(math.degrees(math.atan2(geom.fus_radius(d, x)[1] - geom.fus_radius(d, x)[0] - zg + 2 / 3 * stroke, x - xm)) for x in [xm + 5 + i * .25 for i in range(int((f["length_ft"] - xm - 5) / .25) + 1)])
    base = xm - xn; b = aft - xn; turn = math.degrees(math.atan(H / ((fwd - xn) * math.sin(math.atan(yp / base)))))
    top = -0.70 * R + yp * math.tan(math.radians(d["wing"]["dihedral_deg"])) - .3; leg = top - (zg + D / 2)
    chord_x = (xm - (xw + yp * w.tan_le)) / (geom.te_x(d, yp) - yp * w.tan_le)
    out = {"cg_fwd_ft": fwd, "cg_aft_ft": aft, "main_x_ft": xm, "nose_x_ft": xn, "track_ft": 2 * yp, "wheelbase_ft": base,
      "main_tire_in": [12 * D, 12 * B], "nose_tire_in": [12 * Dn, 12 * Bn], "main_leg_ft": leg, "leg_pivot_z_ft": top, "stroke_in": 12 * stroke, "half_wheel_set_ft": half,
      "nose_load_pct": [100 * (1 - fm(aft)), 100 * (1 - fm(fwd))], "tipback_deg": math.degrees(math.atan((xm - aft) / H)), "tail_strike_deg": tail, "turnover_deg": turn,
      "pod_clearance_static_ft": p["z"] - p["r"] - zg, "pod_clearance_worst_ft": p["z"] - p["r"] - zg - left, "pod_roll_deg": min(roll(p["y"] + p["r"] * math.sin(a), p["z"] - p["r"] * math.cos(a)) for a in [i * math.pi / 40 for i in range(21)]),
      "wingtip_roll_deg": roll(s, tip), "gear_position_in_local_chord": chord_x,
      "stowed_wheel_inner_y_ft": yp - leg - D / 2, "stowed_wheel_top_z_ft": g["stow_z_ft"] + half, "stowed_wheel_bottom_z_ft": g["stow_z_ft"] - half, "cabin_floor_z_ft": -2.45}
    e = d["belly_fairing"]; yc = yp - leg
    out["fairing_fit"] = max(((xm + D / 2 * math.cos(a) - e["x_center_ft"]) / e["half_length_ft"]) ** 2 + ((yc + D / 2 * math.sin(a)) / e["half_width_ft"]) ** 2
                             + ((g["stow_z_ft"] - half - e["z_center_ft"]) / e["half_height_ft"]) ** 2 for a in [i * math.pi / 30 for i in range(60)])   # under 1 = wheels inside
    L = {"wheels_inside_fairing": out["fairing_fit"] < .97, "nose_load": out["nose_load_pct"][0] >= 5 and out["nose_load_pct"][1] <= 15, "tipback_exceeds_15_and_tail_angle": out["tipback_deg"] > max(15, tail), "tail_strike_10": tail >= 10,
         "turnover_63": turn <= 63, "pod_clear_flat_tire_6in": out["pod_clearance_worst_ft"] >= .5, "pod_roll_8": out["pod_roll_deg"] >= 8, "gear_on_wing_structure": .55 <= chord_x <= .80,
         "wheels_clear_each_other": out["stowed_wheel_inner_y_ft"] > .1, "wheels_below_floor": out["stowed_wheel_top_z_ft"] < out["cabin_floor_z_ft"] - .25}
    out["checks"] = {k: bool(v) for k, v in L.items()}; return out

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "design/bpj2h.json"
    o = layout(geom.load(path)); json.dump(o, open(path.replace(".json", "_gear.json"), "w"), indent=1); print(json.dumps(o, indent=1))
