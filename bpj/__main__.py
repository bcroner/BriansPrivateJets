import json, sys
from . import geom, sizing
def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "design/bpj1.json"
    d = geom.load(path)
    if "published" in d:
        q = d["published"]; r = sizing.report(d, sizing.analyse(d, q["mtow_lb"], fuel_cap=q.get("fuel_lb")))
        g = {"oew_lb": r["weights_lb"]["oew"], "range_nm": r["performance"]["range_nm"], "bfl_ft": r["performance"]["takeoff_bfl_ft"], "ldg_ft": r["performance"]["landing_ft"],
             "roc_sl_fpm": r["performance"]["roc_sl_fpm"], "vmax_ktas": r["performance"]["vmax_ktas"]}
        # range again with the published empty weight, to test aerodynamics and engine separately
        from . import perf
        pay = d["pax_design"] * d["pax_lb"]; a = sizing.analyse(d, q["mtow_lb"], fuel_cap=q.get("fuel_lb"))
        z = q["oew_lb"] + pay; fuel = min(q["mtow_lb"] - z, q.get("fuel_lb", 1e9))
        g2 = perf.mission(d, a["p"], z + fuel, z)["range_nm"]
        print(d["name"])
        for k, v in g.items():
            if k in q: print(f"  {k:9s} model {v:8.0f}  published {q[k]:7.0f}  error {100*(v/q[k]-1):+5.1f}%")
        print(f"  range_nm  model {g2:8.0f}  published {q['range_nm']:7.0f}  error {100*(g2/q['range_nm']-1):+5.1f}%  (using published empty weight)")
        return
    r = sizing.size(d); out = path.replace(".json", "_results.json")
    json.dump(r, open(out, "w"), indent=1); print(json.dumps(r, indent=1)); print("wrote", out)
main()
