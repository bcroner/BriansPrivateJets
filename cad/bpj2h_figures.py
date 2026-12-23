"""BPJ-2H three-view and range chart. Run after bpj.hybrid and cad/build.py bpj2h."""
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.image as mi
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from bpj import geom, hybrid
I = f"{ROOT}/docs/img/bpj2h_"; d = geom.load(f"{ROOT}/design/bpj2h.json"); o = json.load(open(f"{ROOT}/design/bpj2h_results.json")); dim = json.load(open(f"{ROOT}/cad/out/bpj2h_dimensions.json"))
L = d["fuselage"]["length_ft"]; k = L / 50; c = L / 2; sc = 11 * k * 1600 / 600
ft = lambda x: f"{int(round(x*12))//12} ft {int(round(x*12))%12} in ({x*.3048:.1f} m)"
def arrow(ax, a, b, y, t): ax.annotate("", (a, y), (b, y), arrowprops=dict(arrowstyle="<->", color="#333")); ax.text((a + b) / 2, y - 1.0, t, ha="center", va="top", fontsize=11)
fig, ax = plt.subplots(3, 1, figsize=(11, 17), gridspec_kw={"height_ratios": [62, 24, 24]})
ax[0].imshow(mi.imread(I + "top.png"), extent=(-31*k, 31*k, -c - 31*k, -c + 31*k)); ax[0].set(ylim=(-c - 31*k, 12), xlim=(-31*k, 31*k)); s = dim["span_over_winglets_ft"]; arrow(ax[0], -s/2, s/2, 9, "Span over winglets " + ft(s))
ax[1].imshow(mi.imread(I + "side.png"), extent=(c - sc, c + sc, 2 - 11*k, 2 + 11*k)); ax[1].set_ylim(-17, 24); arrow(ax[1], 0, dim["overall_length_ft"], -10, "Overall length " + ft(dim["overall_length_ft"]))
ax[2].imshow(mi.imread(I + "front.png"), extent=(-sc, sc, 2 - 11*k, 2 + 11*k)); ax[2].set_ylim(-17, 24); D = d["fuselage"]["dia_ft"]; arrow(ax[2], -D/2, D/2, -10, "Fuselage " + ft(D))
for a in ax: a.axis("off"); a.set_aspect("equal")
fig.suptitle("BPJ-2H three-view (concept; landing gear not modelled)", fontsize=15, y=.995); fig.tight_layout(); fig.savefig(I + "three_view.png", dpi=110); plt.close(fig)
r = hybrid.setup(d); X = [3.5 + .25 * i for i in range(35)]; Y = [hybrid.fly(d, x, r)["range_nm"] for x in X]; E = o["eta_needed_round_world"]
fig, ax = plt.subplots(figsize=(8, 4.6)); ax.plot(X, Y, color="#19407a", lw=2.5); ax.axhline(hybrid.EARTH_NM, color="#444", ls="--", lw=1); ax.text(12, hybrid.EARTH_NM - 600, "once around the Earth, 21,639 nm", ha="right", va="top")
ax.plot([E, 10], [hybrid.EARTH_NM, o["range_nm"]], "o", color="#19407a"); ax.annotate(f"minimum: {E:.1f}x", (E, hybrid.EARTH_NM), (-10, 10), textcoords="offset points", ha="right"); ax.annotate(f"assumed 10x: {o['range_nm']:,.0f} nm", (10, o["range_nm"]), (-10, 8), textcoords="offset points", ha="right")
ax.set(xlim=(3.5, 12), ylim=(0, None), xlabel="Assumed DMVE efficiency (thrust power / electrical power)", ylabel="Range, nautical miles", title="BPJ-2H range, 12 passengers"); ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}"); ax.grid(alpha=.25)
for q in ("top", "right"): ax.spines[q].set_visible(False)
fig.tight_layout(); fig.savefig(I + "range.png", dpi=130)
