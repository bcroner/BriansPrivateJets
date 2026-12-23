import json, os, sys, pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{ROOT}/bench")
import analyze as a
from bpj import gear, geom

@pytest.mark.parametrize("eta", [0.0, 0.3, 0.9, 5.5, 10.0])
def test_analysis_recovers_known_efficiency(eta):
    for seed in range(20):
        for r in a.analyse(a.simulate(eta, seed=seed)):
            if "efficiency" in r: assert abs(r["efficiency"] - eta) <= r["u95_efficiency"] and r["verdict"].startswith("above") == (eta > 1)

def test_false_force_is_not_reported_as_thrust():
    """A dead device with a large heating or cable force must not look like thrust."""
    for seed in range(20): assert all(r["verdict"] == "no thrust detected" for r in a.analyse(a.simulate(0.0, false=1.0, seed=seed)) if "verdict" in r)

def test_missing_dummy_runs_are_refused():
    with pytest.raises(ValueError): a.analyse([r for r in a.simulate(.5) if r["load"] == "dmve"])

def test_gear():
    o = gear.layout(geom.load(f"{ROOT}/design/bpj2h.json")); c = json.load(open(f"{ROOT}/design/bpj2h_gear.json"))
    assert all(o["checks"].values()) and c["main_x_ft"] == pytest.approx(o["main_x_ft"])

def test_cabin_adds_up():
    c = json.load(open(f"{ROOT}/design/bpj2h_cabin.json")); d = geom.load(f"{ROOT}/design/bpj2h.json")
    assert sum(z["ft"] for z in c["zones"]) == pytest.approx(d["fuselage"]["cabin_ft"])
