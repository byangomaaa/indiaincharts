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
    assert f["default"]["value_str"] == "₹190.54" and "4.9%" in f["default"]["rate_str"]
    assert f["answer"] == {"text": "₹100 in 2013 = **₹190.54** in Nov 2026. Average inflation 4.9% a year.",
                           "figure": "₹190.54"}
    assert f["table_heading"] == "₹100 in earlier years, in 2025 prices"
    assert f["months"][0] == {"value": "2026-11", "label": "Nov 2026"}
    assert f["chart"][0] == ("2013", 100.0) and f["chart"][-1][0] == "2025"
    assert [r["year"] for r in f["table"]] == ["2013", "2015", "2020"]
    assert f["table"][0]["value_str"] == "₹177.29"
    assert f["index_json"]["first"] == "2013-01" and f["index_json"]["latest"] == "2026-11"
    assert f["summary"] == [] and f["card"]["figure"] == "₹177"


def test_live_data_invariants():
    f = calc.page_facts(L.load(DATA))
    assert f["default"]["from"] == "2013" and f["datasets"] == {"indicharts-cpi-linked"}


def test_every_printed_number_is_in_values():
    import re
    token = re.compile(r"\d{4}-\d{2}|\d+(?:st|nd|rd|th)\b|\d+(?:,\d+)*(?:\.\d+)?")
    f = calc.page_facts(L.load(FROZEN))
    d, c = f["default"], f["card"]
    out = [f["answer"]["text"], f["answer"]["figure"], d["lead"], d["value_str"], d["when"], d["rate_str"], *f["notes"], f["table_heading"],
           c["title"], c["figure"], c["unit"], c["label"], *(m["label"] for m in f["months"]),
           *(r[k] for r in f["table"] for k in r)]
    have = {t for s in f["values"].values() for t in token.findall(s)}
    for text in out:
        for t in token.findall(str(text)):
            assert t in have, (t, text)
    assert c["label"].startswith("Share card: ₹100 in 2013 is worth ₹177 in 2025 prices")


def test_card_chart_label_names_the_line_and_its_years():
    c = calc.page_facts(L.load(FROZEN))["card"]
    assert c["chart_label"] == "Value by year, 2013–2025"


def test_notes_and_card_claim():
    """Owner review items 9 and 11: the result and the table say which prices they use; the card names the page's
    own average rate with the period it is computed over (2013 to the latest month)."""
    f = calc.page_facts(L.load(FROZEN))
    assert f["notes"] == ["Annual figures use the average of the twelve monthly indices.",
                          "The result above uses the latest month, Nov 2026. The table uses yearly averages."]
    assert f["card"]["claim"] == ["Prices rose 4.9% a year on average, 2013–2025"]
    assert f["values"]["card_rate"] == "4.9" and "₹" not in f["card"]["claim"][0]
    assert f["default"]["to"] == "2026-11" and f["values"]["rate"] == "4.9"   # the page keeps its latest-month rate


def test_card_claim_period_is_the_figure_and_chart_period():
    """The card's figure ("in 2025 prices"), chart (2013–2025) and claim cover one period: first year to last full year."""
    f = calc.page_facts(L.load(FROZEN))
    c, v = f["card"], f["values"]
    span = f"{v['first_year']}–{v['last_year']}"
    assert c["claim"][0].endswith(f", {span}") and c["chart_label"].endswith(span)
    assert c["unit"] == f"in {v['last_year']} prices" and f["chart"][-1][0] == v["last_year"]
    s = calc.from_months({k: o.value for k, o in L.load(FROZEN).cpi.items()})
    assert v["card_rate"] == f"{calc.convert(s, 100, v['first_year'], v['last_year'])['annual_rate']:.1f}"
