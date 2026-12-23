"""Turn thrust-stand runs into DMVE efficiency, with honest error bars.

    python3 bench/analyze.py runs.csv          # analyse a real test
    python3 bench/analyze.py --demo            # made-up data, to show the output

CSV columns: block, speed_m_s, load, direction, state, force_N, power_W
  load       dmve | dummy    dummy = same power into a resistor or absorber in the same housing
  direction  1 | -1          -1 = device turned to push the other way (zero airspeed only)
  state      off1 | on | off2   each block is off-on-off; the two offs remove drift and air drag
"""
import csv, math, random, sys
from collections import defaultdict
CAL_FORCE, CAL_SPEED, CAL_POWER, FORCE_FLOOR = 0.01, 0.02, 0.01, 0.02     # fractions, and N: replace with your calibration
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 15: 2.13, 20: 2.09, 30: 2.04}

def t95(n): return T95[max([k for k in T95 if k <= n], default=1)]

def stat(x):
    m = sum(x) / len(x); n = len(x)
    if n < 2: raise ValueError("need at least 2 blocks of every condition")
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / (n - 1) / n), n - 1

def analyse(rows):
    """rows: dicts with the CSV columns. Returns one result per airspeed."""
    g = defaultdict(lambda: defaultdict(list))
    for r in rows: g[(float(r["speed_m_s"]), r["load"], int(r["direction"]), r["block"])][r["state"]].append((float(r["force_N"]), float(r["power_W"])))
    df, pw = defaultdict(list), defaultdict(list); av = lambda q, i: sum(a[i] for a in q) / len(q)
    for (v, load, d, _), s in g.items():
        if set(s) != {"off1", "on", "off2"}: raise ValueError("every block needs off1, on and off2")
        df[v, load, d].append(av(s["on"], 0) - (av(s["off1"], 0) + av(s["off2"], 0)) / 2)
        pw[v, load].append(av(s["on"], 1) - (av(s["off1"], 1) + av(s["off2"], 1)) / 2)
    out = []
    for v in sorted({k[0] for k in df}):
        if (v, "dummy", 1) not in df: raise ValueError(f"no dummy-load runs at {v} m/s: the zero check is not optional")
        f, sf, nf = stat(df[v, "dmve", 1]); z, sz, nz = stat(df[v, "dummy", 1]); P = stat(pw[v, "dmve"])[0]
        if (v, "dmve", -1) in df:
            b, sb, nb = stat(df[v, "dmve", -1]); T, false_, st = (f - b) / 2, (f + b) / 2, math.hypot(sf, sb) / 2; nf = min(nf, nb)
        else: T, false_, st = f - z, z, math.hypot(sf, sz); nf = min(nf, nz)
        # 95% interval: random scatter, calibration, and the whole false force counted as possible error
        u = math.sqrt((t95(nf) * st) ** 2 + (2 * CAL_FORCE * T) ** 2 + (2 * FORCE_FLOOR) ** 2 + max(abs(false_), abs(z)) ** 2)
        r = {"speed_m_s": v, "thrust_N": T, "u95_N": u, "false_force_N": false_, "dummy_N": z, "power_W": P, "N_per_kW": 1000 * T / P, "u95_N_per_kW": 1000 * u / P}
        if v > 0:
            e = T * v / P; ue = math.sqrt((u * v / P) ** 2 + (2 * e * math.hypot(CAL_SPEED, CAL_POWER)) ** 2)
            r.update(efficiency=e, u95_efficiency=ue, verdict="no thrust detected" if T < u else "above 100%: find the error or replicate" if e - ue > 1 else "consistent with known physics" if e - ue <= 1 and e + ue < 1.5 else "not decided: reduce the error")
        out.append(r)
    return out

def simulate(eta, power=100.0, speeds=(0, 10, 20, 30), blocks=6, false=0.03, noise=0.03, drift=0.05, seed=1):
    """Invented data for checking the analysis. eta sets thrust at speed; the static value is arbitrary."""
    R = random.Random(seed); rows = []; n = 0
    for v in speeds:
        T = eta * power / v if v else 6.0 * min(eta, 1)
        for load, d in [("dmve", 1), ("dummy", 1)] + ([("dmve", -1)] if v == 0 else []):
            for _ in range(blocks):
                n += 1; base = -0.004 * v * v + R.gauss(0, .1); dr = R.gauss(0, drift)
                for i, s in enumerate(("off1", "on", "off2")):
                    on = s == "on"; F = base + dr * i + on * (false + (T * d if load == "dmve" else 0)) + R.gauss(0, noise)
                    rows.append(dict(block=n, speed_m_s=v, load=load, direction=d, state=s, force_N=F, power_W=on * power * R.gauss(1, .003)))
    return rows

def show(res):
    print(f"{'m/s':>5} {'thrust N':>16} {'false N':>8} {'N/kW':>16} {'efficiency':>16}  verdict")
    for r in res:
        e = f"{r['efficiency']:.2f} +/- {r['u95_efficiency']:.2f}" if "efficiency" in r else "(static)"
        print(f"{r['speed_m_s']:5.0f} {r['thrust_N']:8.3f} +/-{r['u95_N']:5.3f} {r['false_force_N']:8.3f} {r['N_per_kW']:8.1f} +/-{r['u95_N_per_kW']:4.1f} {e:>16}  {r.get('verdict', 'static thrust proves nothing about cruise')}")

if __name__ == "__main__":
    if sys.argv[1:] == ["--demo"]:
        for e, t in ((0.0, "A dead device"), (0.5, "An ordinary 50% device"), (10.0, "A 10x device")): print(f"\nINVENTED DATA: {t}"); show(analyse(simulate(e)))
    elif len(sys.argv) == 2: show(analyse(list(csv.DictReader(open(sys.argv[1])))))
    else: print(__doc__)
