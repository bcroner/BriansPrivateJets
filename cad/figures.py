"""Dimensioned three-view, payload-range and CG charts. Run after cad/build.py."""
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.image as mi
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from bpj import geom, sizing, perf
I = f"{ROOT}/docs/img/"; d = geom.load(f"{ROOT}/design/bpj1.json"); r = json.load(open(f"{ROOT}/design/bpj1_results.json")); dim = json.load(open(f"{ROOT}/cad/out/dimensions.json"))
g, wt = r["geometry_ft"], r["weights_lb"]; L2 = d["fuselage"]["length_ft"] / 2
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
ftin = lambda x: f"{int(round(x*12))//12} ft {int(round(x*12))%12} in ({x*.3048:.2f} m)"
def arrow(ax, a, b, txt, off=(0, .8), rot=0):
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color="#333", lw=1)); ax.text((a[0]+b[0])/2+off[0], (a[1]+b[1])/2+off[1], txt, ha="center", va="center", rotation=rot, fontsize=11)
fig, ax = plt.subplots(3, 1, figsize=(11, 17), gridspec_kw={"height_ratios": [62, 24, 24]})
im = mi.imread(I + "top.png"); ax[0].imshow(im, extent=(-31, 31, L2 + 31, L2 - 31)); ax[0].set_ylim(60, -5); ax[0].set_xlim(-34, 34)
arrow(ax[0], (-dim["span_over_winglets_ft"]/2, -2), (dim["span_over_winglets_ft"]/2, -2), "Span over winglets " + ftin(dim["span_over_winglets_ft"]), (0, -1.3))
arrow(ax[0], (-g["htail_span"]/2, 56), (g["htail_span"]/2, 56), "Tailplane " + ftin(g["htail_span"]), (0, 1.6))
sc = 11 * 1600 / 600
im = mi.imread(I + "side.png"); ax[1].imshow(im, extent=(L2 - sc, L2 + sc, 2 - 11, 2 + 11)); ax[1].set_ylim(-8, 14)
arrow(ax[1], (0, -5.5), (dim["overall_length_ft"], -5.5), "Overall length " + ftin(dim["overall_length_ft"]), (0, -1.2))
im = mi.imread(I + "front.png"); ax[2].imshow(im, extent=(-sc, sc, 2 - 11, 2 + 11)); ax[2].set_ylim(-8, 14)
D = d["fuselage"]["dia_ft"]; arrow(ax[2], (-D/2, -4.6), (D/2, -4.6), "Fuselage " + ftin(D), (0, -1.3))
for a in ax: a.axis("off"); a.set_aspect("equal")
fig.suptitle("BPJ-1 three-view (concept; landing gear not modelled)", fontsize=15, y=.995); fig.tight_layout(); fig.savefig(I + "three_view.png", dpi=110); plt.close(fig)

a = sizing.analyse(d, wt["mtow"]); p = a["p"]; oe, fm, W = a["oew"], a["fuel_max"], wt["mtow"]
P = [0] + [k * 100 for k in range(1, int(d["max_payload_lb"] / 100) + 1)]; X = [perf.mission(d, p, min(W, oe + q + fm), oe + q)["range_nm"] for q in P]
fig, ax = plt.subplots(figsize=(8, 4.6)); ax.plot([0] + X[::-1], [P[-1]] + P[::-1], color="#19407a", lw=2.5)
for n in (4, 8): x = perf.mission(d, p, min(W, oe + n*200 + fm), oe + n*200)["range_nm"]; ax.plot(x, n*200, "o", color="#19407a"); ax.annotate(f"{n} passengers: {x:,.0f} nm", (x, n*200), (-10, -16), textcoords="offset points", ha="right")
ax.set(xlabel="Range, nautical miles (100 nm alternate + 30 min hold)", ylabel="Payload, lb", title="Payload-range at Mach %.2f" % d["cruise_mach"], xlim=(0, None), ylim=(0, None)); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(I + "payload_range.png", dpi=130); plt.close(fig)

s = r["stability"]; fig, ax = plt.subplots(figsize=(8, 5))
for i, (k, v) in enumerate(s["cg_cases"].items(), 1): ax.plot(v["pct_mac"], v["lb"], "o", color="#19407a"); ax.annotate(str(i), (v["pct_mac"], v["lb"]), (6, 4), textcoords="offset points"); ax.plot([], [], " ", label=f"{i}  {k}")
ax.axvline(s["neutral_point_pct_mac"], color="#b3261e", ls="--"); ax.text(s["neutral_point_pct_mac"] - .4, wt["oew"] * 1.15, "neutral point", rotation=90, color="#b3261e", ha="right")
ax.set(xlabel="Centre of gravity, % mean chord", ylabel="Weight, lb", title="Loading cases"); ax.grid(alpha=.25); ax.legend(loc="center left", bbox_to_anchor=(1.01, .5), frameon=False, handlelength=0, fontsize=9); fig.tight_layout(); fig.savefig(I + "cg.png", dpi=130)
