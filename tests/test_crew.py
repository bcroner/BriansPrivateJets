import json, os, pytest
from bpj import crew, geom
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_selected_crew_matches_design():
    d = geom.load(f"{ROOT}/design/bpj2h.json"); c = json.load(open(f"{ROOT}/design/bpj2h_crew.json")); b = json.load(open(f"{ROOT}/design/bpj2h_cabin.json"))
    q = crew.option(d, c, c["options"][c["selected"]]); r = crew.study(d, c)[c["selected"]]
    assert (q["crew"], q["operating_items_lb"]) == (d["crew"], d["operating_items_lb"])
    assert sum(z.get("bunks", 0) for z in b["zones"]) >= r["bunks_needed"] and b["pilots"] == r["pilots"]
    assert r["pilots"] >= 2                             # two human pilots at the controls at all times
    assert d["pax_max"] <= 19                           # above this a flight attendant is required
    assert r["range_nm"] == pytest.approx(json.load(open(f"{ROOT}/design/bpj2h_results.json"))["range_nm"])
