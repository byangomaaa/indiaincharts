"""State-wise tables: every figure recomputed from the raw observation tables, without the pipeline's own helpers."""
import csv
from collections import defaultdict

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.pages import build, gate, statewise
from indicharts_pipeline.pages import load as L

GEO = DATA / "geo" / "india-states.json"
MEASURES = {"g": ("gsdp_current", "gsdp_constant"), "p": ("pcnsdp_current", "pcnsdp_constant")}


@pytest.fixture(scope="module")
def pages():
    inp = L.load(FROZEN)
    mp = build._Map(GEO, FROZEN / "geography.csv", inp)
    return {m: build._page("statewise", statewise.page_facts(inp, m), inp, mp) for m in MEASURES}


@pytest.fixture(scope="module")
def raw():
    out = defaultdict(lambda: defaultdict(dict))
    for name, only in (("mospi-nas-state", None), ("rbi-handbook-states", {"6", "18"})):
        with (FROZEN / "observations" / f"{name}.csv").open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if only is None or r["geo_id"] in only:
                    out[r["indicator_id"]][r["geo_id"]][r["period"]] = float(r["value"])
    return out


def test_table_and_csv_hold_every_value(pages, raw):
    for m, (cur, con) in MEASURES.items():
        f = pages[m]
        assert len(f["table"]) == 32 and len(f["years"]) == 15 and f["years"][0] == "2025-26"
        want = {g: s for g, s in raw[cur].items() if s}
        assert {r["geo"] for r in f["table"]} == set(want)
        for i, r in enumerate(f["table"], 1):
            assert r["rank"] == str(i) == str(1 + sum(s["2024-25"] > want[r["geo"]]["2024-25"] for s in want.values()))
            for y, cell in zip(f["years"], r["cells"], strict=True):
                if y not in want[r["geo"]]:
                    assert cell == "—"
                else:
                    v = want[r["geo"]][y] / (1e5 if m == "g" else 1)
                    assert abs(float(cell.replace(",", "")) - v) <= (0.00501 if m == "g" else 0.501), (r["name"], y)
        rows = f["csv"]["rows"]
        assert len(rows) == sum(len(s) for s in want.values()) == 463
        names = {r["name"]: r["geo"] for r in f["table"]}
        for name, y, a, b, *_ in rows:
            for shown, series in ((a, cur), (b, con)):
                v = raw[series][names[name]][y] / (1e5 if m == "g" else 1)
                assert abs(float(shown) - v) <= (0.00501 if m == "g" else 0.501)


def test_growth_bars_leave_out_jammu_and_kashmir(pages, raw):
    for m, (_, con) in MEASURES.items():
        grew = {g: ((s["2024-25"] / s["2011-12"]) ** (1 / 13) - 1) * 100 for g, s in raw[con].items() if s and g != "1"}
        want = sorted(grew, key=grew.get, reverse=True)[:10]
        bars = pages[m]["bars"]["growth"]
        assert [b["geo"] for b in bars] == want
        assert all(abs(float(b["value_str"].rstrip("%")) - grew[b["geo"]]) <= 0.0501 for b in bars)
        assert [b["is_lead"] for b in bars] == [True] + [False] * 9


def test_key_figures(pages):
    g, p = pages["g"], pages["p"]
    assert g["h1"] == "State-wise GDP of India" and p["h1"] == "State-wise per capita income of India"
    assert [s["figure"] for s in g["stand"]] == ["Maharashtra", "Mizoram", "48.0%"]
    assert g["stand"][2]["sub"].endswith("In 2011-12: 46.2%.")
    assert [(s["figure"], s["sub"]) for s in p["stand"][1:]] == [("Karnataka", "From 12th to 5th."),
                                                                 ("Uttarakhand", "From 7th to 17th.")]
    assert p["card"]["figure"] == "₹6,46,183" and g["card"]["name"] == "Mizoram"


def test_links_stay_on_the_measure_and_no_unit_is_red(pages):
    for m, base in (("g", "/economy/gsdp/"), ("p", "/economy/per-capita-income/")):
        f = pages[m]
        for rows, n in ((f["map"]["units"], 32), (f["table"], 32), (f["bars"]["growth"], 10),
                        (f["texts"]["all_states"]["items"], 32)):
            paths = [r["path"] for r in rows if r["path"]]
            assert len(paths) == n and all(x.startswith(base) for x in paths)
        assert not any(u["mine"] for u in f["map"]["units"])


def test_the_gate_passes(pages):
    ps = list(pages.values())
    assert [x for f in ps for x in gate.check_page(f, "statewise")] + gate.check_site(ps) == []
