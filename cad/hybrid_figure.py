"""Range against DMVE efficiency. Run after python3 -m bpj.hybrid."""
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from bpj import geom, hybrid
d = geom.load(f"{ROOT}/design/bpj1h.json"); r = hybrid.setup(d); o = json.load(open(f"{ROOT}/design/bpj1h_results.json")); E = o["cases"]["circumnavigation"]["eta"]
d["hybrid"]["generator_kw"] = 3000                      # power limit lifted so the curve shows efficiency alone; weight unchanged
X = [.5 * 1.08 ** i for i in range(46)]; Y = [hybrid.fly(d, x, r)["range_nm"] for x in X]
fig, ax = plt.subplots(figsize=(8, 4.8)); plt.rcParams["font.size"] = 11
ax.axvspan(1, 20, color="#b3261e", alpha=.09, lw=0); ax.loglog(X, Y, color="#19407a", lw=2.5); ax.axhline(hybrid.EARTH_NM, color="#444", ls="--", lw=1)
ax.plot([1, E], [o["cases"]["eta_1.0"]["range_nm"], hybrid.EARTH_NM], "o", color="#19407a")
ax.text(.52, hybrid.EARTH_NM * 1.06, "once around the Earth, 21,639 nm"); ax.annotate(f"perfect engine:\n{o['cases']['eta_1.0']['range_nm']:,.0f} nm", (1, o["cases"]["eta_1.0"]["range_nm"]), (-14, 26), textcoords="offset points", ha="right")
ax.annotate(f"needed: {E:.1f}x perfect", (E, hybrid.EARTH_NM), (-75, -26), textcoords="offset points", ha="right"); ax.text(1.06, 1080, "more energy out than in:\nneeds a source outside the aircraft", color="#b3261e")
ax.set(xlim=(.5, 15), ylim=(1000, 32000), xlabel="DMVE efficiency: thrust power out / electrical power in", ylabel="Range, nautical miles", title="BPJ-1H range, 4 passengers, jets off in cruise")
ax.set_xticks([.5, 1, 2, 5, 10], ["0.5", "1", "2", "5", "10"]); ax.set_yticks([1000, 2000, 5000, 10000, 20000], ["1,000", "2,000", "5,000", "10,000", "20,000"]); ax.minorticks_off(); ax.grid(alpha=.25)
for q in ("top", "right"): ax.spines[q].set_visible(False)
fig.tight_layout(); fig.savefig(f"{ROOT}/docs/img/bpj1h_range.png", dpi=130)
