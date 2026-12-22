import json
from pathlib import Path

from conftest import DATA, FROZEN

from indicharts_pipeline.pages import calc
from indicharts_pipeline.pages import load as L

CASES = json.loads((Path(__file__).parents[2] / "site/prototype/tests/cpi_cases.json").read_text())
GOLD = json.loads((Path(__file__).parent / "fixtures" / "prototype-golden.json").read_text())["calc"]


def test_same_results_as_prototype_cases():
    s = calc.from_months(CASES["series"])
    for c in CASES["ok"]:
        r = calc.convert(s, c["amount"], c["from"], c["to"])
        assert r["value"] == c["value"], c


def test_golden_cases_and_decade_rows_on_frozen_data():
    s = calc.from_months({k: o.value for k, o in L.load(FROZEN).cpi.items()})
    for c in GOLD["cases"]:
        r = calc.convert(s, c["amount"], c["from"], c["to"])
        assert (r["value"], r["annual_rate"]) == (c["value"], c["annual_rate"]), c
    assert [list(r) for r in calc.decade_rows(s, "2025")] == GOLD["decade_rows"]


def test_latest_month_january():
    months = {f"{y}-{m:02d}": 100.0 + y - 2013 for y in (2013, 2014) for m in range(1, 13)}
    months["2015-01"] = 103.0
    inp = L.load(FROZEN)
    inp.cpi = {k: L.Obs(v, "indicharts-cpi-linked", next(iter(inp.release_date))) for k, v in months.items()}
    f = calc.page_facts(inp)
    assert f["default"]["to"] == "2015-01"
    assert f["chart"][-1][0] == "2014"
    assert f["months"][0]["value"] == "2015-01"
    assert f["months"][1]["value"] == "2014"


def test_real_series_default():
    f = calc.page_facts(L.load(FROZEN))
    assert f["default"]["from"] == "2013" and f["default"]["to"] == "2026-11"
    assert f["default"]["value_str"] == "₹177.29".replace("177.29", f["values"]["value"])
    assert f["months"][0] == {"value": "2026-11", "label": "Nov 2026"}
    assert f["chart"][0] == ("2013", 100.0) and f["chart"][-1][0] == "2025"
    assert [r["year"] for r in f["table"]] == ["2013", "2015", "2020"]
    assert f["table"][0]["value_str"] == "₹177.29"
    assert f["index_json"]["first"] == "2013-01" and f["index_json"]["latest"] == "2026-11"
    assert f["summary"] == [] and f["card"]["figure"].startswith("₹")


def test_live_data_invariants():
    f = calc.page_facts(L.load(DATA))
    assert f["default"]["from"] == "2013" and f["datasets"] == {"indicharts-cpi-linked"}
