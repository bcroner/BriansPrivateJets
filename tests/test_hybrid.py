import json, os, pytest
from bpj import geom, hybrid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@pytest.fixture(scope="module")
def o(): return hybrid.study(geom.load(f"{ROOT}/design/bpj1h.json"))

def test_perfect_engine_obeys_energy_conservation(o):
    c = o["cases"]["eta_1.0"]; v = c["ktas"] * hybrid.KT
    assert c["cruise_drag_lbf"] * hybrid.LBF * v / 1000 == pytest.approx(c["cruise_kw"], rel=1e-3)

def test_closed_form_range_agrees(o):
    """The cruise integration must match the Breguet equation to within a few percent."""
    d = geom.load(f"{ROOT}/design/bpj1h.json"); r = hybrid.setup(d); f = hybrid.fly(d, 1.0, r, trace=True)
    import math
    W0, W1 = f["trace"][0][1], f["trace"][-1][1]; x = f["trace"][-1][0] - f["trace"][0][0]
    Wm = (W0 + W1) / 2; ld = hybrid.perf.ld(r["p"], Wm, d["wing"]["area_ft2"], 41000, d["cruise_mach"])[0] / 1.05
    nm_per_lb_energy = 3600 * hybrid.FTLBF_S_PER_KW / 0.60 / 6076.12
    assert x == pytest.approx(nm_per_lb_energy * ld * math.log(W0 / W1), rel=.03)

def test_all_four_engines_are_needed_at_41000_ft(o):
    c = o["climb_rate_41000_fpm"]
    assert c["jets_only"] < 0 and c["dmve_only"] < 300 < c["all_four"]

def test_takeoff_survives_one_failure(o):
    t = o["takeoff_gradient"]; assert min(t["one_jet_failed"], t["one_dmve_failed"], t["both_dmve_failed"]) > .024

def test_committed_results_are_current(o):
    c = json.load(open(f"{ROOT}/design/bpj1h_results.json"))
    assert c["cases"]["circumnavigation"]["eta"] == pytest.approx(o["cases"]["circumnavigation"]["eta"], rel=1e-6)
