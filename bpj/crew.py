"""Crew options for BPJ-2H's round-the-world flight.   python3 -m bpj.crew"""
import copy, json, os
from . import geom, hybrid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def option(d, c, o):
    """Aircraft design with this crew aboard. Items not tied to a person stay the same."""
    q = copy.deepcopy(d); people = o["pilots"] + o["attendants"] + d["pax_design"]
    q["crew"] = o["pilots"] + o["attendants"]
    q["operating_items_lb"] = c["base_operating_items_lb"] + people * c["supplies_lb_per_person"] + o["robots"] * (c["robot_lb"] + c["dock_lb"])
    return q

def study(d, c):
    out = []
    for o in c["options"]:
        q = option(d, c, o); r = hybrid.setup(q); f = hybrid.fly(q, q["mission_eta"], r); T = hybrid.EARTH_NM / f["ktas"]
        kw = o["robots"] * c["robot_avg_kw"]
        out.append({**o, "crew_and_items_lb": q["crew"] * 200 + q["operating_items_lb"], "fuel_lb": f["fuel_lb"], "range_nm": f["range_nm"], "hours_at_controls_each": 2 * T / o["pilots"] if o["pilots"] else None,
                    "bunks_needed": max(0, o["pilots"] - 2) + (o["attendants"] + 1) // 2, "robot_fuel_lb": kw * T * d["hybrid"]["generator_lb_per_kwh"]})
    return out

if __name__ == "__main__":
    d = geom.load(f"{ROOT}/design/bpj2h.json"); c = json.load(open(f"{ROOT}/design/bpj2h_crew.json")); r = study(d, c)
    json.dump(r, open(f"{ROOT}/design/bpj2h_crew_results.json", "w"), indent=1); print(json.dumps(r, indent=1))
