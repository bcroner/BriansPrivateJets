"""Cabin floor plan for BPJ-2H and the DMVE bench-test schematic."""
import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch as FB, Rectangle as Rc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I = f"{ROOT}/docs/img/"
c = json.load(open(f"{ROOT}/design/bpj2h_cabin.json")); N, W, A = "#19407a", c["inside_width_ft"], c["aisle_ft"]

def cabin():
    fig, ax = plt.subplots(figsize=(14, 3.7)); x = 0; h = W / 2; s = (W - A) / 2
    ax.add_patch(Rc((0, -h), sum(z["ft"] for z in c["zones"]), W, fc="#f4f5f7", ec="#444", lw=2))
    def box(x, y, w, d, t="", fc="#dfe5ee", fs=9, rot=0): ax.add_patch(FB((x + .12, y + .12), w - .24, d - .24, boxstyle="round,pad=0,rounding_size=.2", fc=fc, ec=N, lw=1)); ax.text(x + w / 2, y + d / 2, t, ha="center", va="center", fontsize=fs, rotation=rot)
    for z in c["zones"]:
        w = z["ft"]
        if z["name"] == "Suites":
            for r in range(z["rows"]):
                for k, y in enumerate((-h, h - s)): box(x + r * c["suite_ft"], y, c["suite_ft"], s, f"Suite {2*r+k+1}\nseat + 6.3 ft bed" + ("\n+ guest seat" if r in (2, 3) else ""), "#e9dff0" if r in (2, 3) else "#dfe5ee")
            xe = x + 3 * c["suite_ft"]
            for y in (-h, h): ax.plot([xe - .9, xe + .9], [y, y], color="#b3261e", lw=6, solid_capstyle="butt")
            ax.text(xe, -h - .75, "overwing exit, each side", ha="center", color="#b3261e", fontsize=9)
        elif "galley" in z["name"].lower(): box(x + 3.2, -h, w - 3.2, s, "Galley"); box(x + 3.2, h - s, w - 3.2, s, "Galley"); ax.plot([x + .2, x + 3], [-h, -h], color="#b3261e", lw=6, solid_capstyle="butt"); ax.text(x + 1.6, -h - .75, "entry door", ha="center", color="#b3261e", fontsize=9)
        elif "Crew" in z["name"]: box(x, -h, w, s, "Crew rest\n2 bunks", fs=8); box(x, h - s, w, s, "Crew rest\n2 bunks", fs=8)
        else: box(x, -h, w, s, "Lavatory", fs=8); box(x, h - s, w, s, "Robot dock\n+ closet", "#dcefe3", fs=8)
        x += w
    ax.annotate("", (0, h + .8), (x, h + .8), arrowprops=dict(arrowstyle="<->", color="#333")); ax.text(x / 2, h + 1.35, f"Cabin {x:.0f} ft (17.4 m), {W} ft wide inside, 6 ft 3 in high", ha="center")
    ax.text(-.4, 0, "flight\ndeck", ha="right", va="center"); ax.text(x + .4, 0, "baggage", va="center"); ax.set(xlim=(-3.5, x + 5), ylim=(-h - 1.4, h + 2.2)); ax.set_aspect("equal"); ax.axis("off"); fig.tight_layout(); fig.savefig(I + "bpj2h_cabin.png", dpi=130); plt.close(fig)

def rig():
    fig, ax = plt.subplots(figsize=(12, 6.2))
    def b(x, y, w, h, t, fc="#dfe5ee"): ax.add_patch(FB((x, y), w, h, boxstyle="round,pad=0,rounding_size=.12", fc=fc, ec=N, lw=1.3)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=10)
    def ar(a, q, col="#333", st="-|>", **k): ax.annotate("", q, a, arrowprops=dict(arrowstyle=st, color=col, lw=1.6, **k))
    ax.add_patch(Rc((2.6, 2.6), 6.2, 3.0, fc="#f7f8fa", ec="#666", lw=2)); ax.text(2.75, 5.3, "Wind tunnel or shielded enclosure (RF-tight)", fontsize=10, va="center")
    b(4.7, 3.75, 2.2, .8, "DMVE or dummy load\nin the same housing", "#e9dff0"); ax.plot([5.2, 5.2], [3.75, 1.9], color="#555", lw=5); ax.plot([6.4, 6.4], [3.75, 1.9], color="#555", lw=5); ax.text(4.95, 3.05, "two flexure\nblades", fontsize=9, ha="right", va="center")
    ax.plot([2.2, 9.2], [1.9, 1.9], color="#333", lw=5); ax.text(3.6, 1.6, "stiff base, on vibration pads", fontsize=9, ha="center", va="center")
    b(7.7, 3.8, .9, .7, "Load\ncell", "#fff2d6"); ax.plot([6.9, 7.7], [4.15, 4.15], color="#333", lw=2)
    for y in (3.35, 4.15, 4.95): ar((2.85, y), (3.75, y), "#2a7ab8")
    ax.text(3.3, 4.55, "airflow", color="#2a7ab8", ha="center", fontsize=9)
    ar((4.7, 4.3), (4.05, 4.3), "#7a2f8f"); ax.text(4.05, 4.42, "thrust", color="#7a2f8f", ha="left", va="bottom", fontsize=9)
    b(.1, 3.7, 1.7, .9, "Pitot tube:\nairspeed, density", "#fff2d6"); ar((1.8, 4.0), (2.6, 4.0))
    b(.1, .2, 2.0, .9, "Power supply"); b(2.9, .2, 2.4, .9, "Power analyzer\n(voltage and current\nat the device)", "#fff2d6"); ar((2.1, .65), (2.9, .65)); ax.plot([5.3, 5.95, 5.95], [.65, .65, 3.72], color="#b3261e", lw=1.4, ls="--"); ax.text(6.6, 3.1, "soft loop wires cross\nat right angles\nto the thrust", fontsize=8.5, color="#b3261e", va="center")
    b(9.6, 3.6, 2.2, 1.1, "Data logger\nforce, power, airspeed,\ntemperature, tilt"); ar((8.6, 4.15), (9.6, 4.15)); b(9.6, .2, 2.2, .9, "bench/analyze.py\nefficiency ± error"); ar((10.7, 3.6), (10.7, 1.1)); b(6.6, .2, 2.4, .9, "Emergency stop,\ndoor interlock", "#f9dcd9")
    ax.set(xlim=(-.1, 12), ylim=(0, 5.8)); ax.axis("off"); fig.tight_layout(); fig.savefig(I + "bench_rig.png", dpi=120); plt.close(fig)
if __name__ == "__main__":
    assert abs(sum(z["ft"] for z in c["zones"]) - 57) < 1e-9; cabin(); rig()
    d = c["trip_hours"] / 24; w = c["people"] * d * c["water_gal_per_person_day"] * 8.34; f = c["people"] * d * c["food_lb_per_person_day"]
    print(f"water {w:.0f} lb, food {f:.0f} lb, with margin {c['supplies_margin']*(w+f):.0f} lb; pilot duty at controls {c['trip_hours']*c['pilots_on_duty']/c['pilots']:.1f} h each")
