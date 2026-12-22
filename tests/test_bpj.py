import json, math, os, pytest
from bpj import atmos, geom, perf, sizing
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda n: geom.load(f"{ROOT}/design/{n}.json")

def test_standard_atmosphere():
    assert atmos.isa(0)[3] == pytest.approx(1116.4, rel=1e-3)
    assert atmos.isa(35000)[1] == pytest.approx(498.0, rel=3e-3)     # published ISA table, psf
    assert atmos.isa(45000)[1] == pytest.approx(308.0, rel=5e-3)

def test_wing_geometry():
    w = geom.wing(D("bpj1"))
    assert (w.cr + w.ct) / 2 * w.b == pytest.approx(w.S) and w.b ** 2 / w.S == pytest.approx(w.ar)

@pytest.mark.parametrize("name,tol", [("check_cj4", {"oew": .05, "range": .08, "bfl": .12}), ("check_phenom300", {"oew": .10, "range": .08, "bfl": .25})])
def test_check_aircraft(name, tol):
    """Tolerances record how accurate the model really is; tighten them when it improves."""
    d = D(name); q = d["published"]; r = sizing.report(d, sizing.analyse(d, q["mtow_lb"], fuel_cap=q.get("fuel_lb")))
    assert r["weights_lb"]["oew"] == pytest.approx(q["oew_lb"], rel=tol["oew"])
    assert r["performance"]["range_nm"] == pytest.approx(q["range_nm"], rel=tol["range"])
    assert r["performance"]["takeoff_bfl_ft"] == pytest.approx(q["bfl_ft"], rel=tol["bfl"])

@pytest.fixture(scope="module")
def r(): return sizing.size(D("bpj1"))

def test_requirements(r):
    w, p, s = r["weights_lb"], r["performance"], r["stability"]
    assert w["mtow"] <= 19000                                        # 14 CFR 23.2005(a)
    assert p["range_nm"] >= 2000 and p["takeoff_bfl_ft"] < 4000 and p["oei_gradient"] > .024
    assert w["oew"] + w["payload_design"] + w["fuel_design"] == pytest.approx(w["mtow"])
    assert w["fuel_design"] <= w["fuel_volume_limit"]
    assert s["static_margin_aft"] >= .095 and s["static_margin_fwd"] < .35
    assert abs(s["tail_cl_landing_fwd_cg"]) < .9 and s["fin_cl_engine_out"] < .8
    assert 4 < s["nose_gear_load_pct"][0] and s["nose_gear_load_pct"][1] < 16

def test_committed_results_are_current(r):
    c = json.load(open(f"{ROOT}/design/bpj1_results.json"))
    assert c["weights_lb"]["oew"] == pytest.approx(r["weights_lb"]["oew"]) and c["performance"]["range_nm"] == pytest.approx(r["performance"]["range_nm"])
