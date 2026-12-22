import json
import re
from pathlib import Path

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.pages import load as L
from indicharts_pipeline.pages import ranking

GOLD = json.loads((Path(__file__).parent / "fixtures" / "prototype-golden.json").read_text())
TOKEN = re.compile(r"\d{4}-\d{2}|\d+(?:st|nd|rd|th)\b|\d+(?:,\d+)*(?:\.\d+)?")


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


def printed(f):
    out = [f["answer"], *f["summary"], *f["notes"], f["card"]["title"], f["card"]["figure"], f["card"]["unit"],
           f["card"]["bars_title"]]
    out += [s for r in f["two_measures"] for s in (r["label"], r["name"], r["figure"], r["sub"])]
    out += [s for rows in f["bars"].values() for b in rows for s in (b["name"], b["value_str"], b["title"])]
    out += [s for r in f["table"] for k, s in r.items() if k != "geo"]
    out += [b["value_str"] for b in f["card"]["bars"]]
    out += [x["text"] for x in f["links"]]
    return out


def test_golden_richest_on_mospi_only():
    f = ranking.page_facts(L.load(FROZEN, datasets=("mospi-nas-state",)), "richest")
    g, v = GOLD["richest"], f["values"]
    assert (v["lead_g_name"], v["lead_g"]) == tuple(g["lead_g"])
    assert (v["lead_p_name"], v["lead_p"]) == tuple(g["lead_p"])
    for k in ("g", "p"):
        assert [(v[f"top3_{k}_{i}_name"], v[f"top3_{k}_{i}"]) for i in (1, 2, 3)] == [tuple(x) for x in g[f"top3_{k}"]]
        assert v[f"n_ranked_{k}"] == str(g[f"n_ranked_{k}"])
        assert v[f"year_{k}"] == g[f"year_{k}"]


@pytest.mark.parametrize("only_mospi", [True, False])
def test_golden_poorest(only_mospi):
    """The poorest figures do not move when Assam and Haryana join (both are mid-table), so both runs match."""
    i = L.load(FROZEN, datasets=("mospi-nas-state",)) if only_mospi else L.load(FROZEN)
    f = ranking.page_facts(i, "poorest")
    g, v = GOLD["poorest"], f["values"]
    assert (v["low_p_name"], v["low_p"]) == tuple(g["low_p"])
    assert [(v[f"low3_p_{n}_name"], v[f"low3_p_{n}"]) for n in (1, 2, 3)] == [tuple(x) for x in g["low3_p"]]
    assert (v["high_m_name"], v["high_m"]) == tuple(g["high_m"])
    assert [(v[f"high3_m_{n}_name"], v[f"high3_m_{n}"]) for n in (1, 2, 3)] == [tuple(x) for x in g["high3_m"]]
    assert v["india_m"] == g["india_m"]


def test_assam_and_haryana_ranked(inp):
    f = ranking.page_facts(inp, "richest")
    geos = [r["geo"] for r in f["table"] if r["rank_g"] != "—"]
    assert "18" in geos and "6" in geos and len(geos) == 32
    assert len(f["table"]) == 36 and f["table"][-1]["rank_g"] == "—"


def test_live_data_invariants():
    for kind in ("richest", "poorest"):
        f = ranking.page_facts(L.load(DATA), kind)
        assert f["values"]["n_ranked_p"] == "32"


def test_poorest_leads(inp):
    f = ranking.page_facts(inp, "poorest")
    assert f["measures"][0]["key"] == "p" and f["measures"][0]["lead"] == "min"
    assert [m["key"] for m in f["measures"]] == ["p", "m"]
    assert f["values"]["high_m_name"] == "Bihar" and f["values"]["india_m"] == "14.96"
    assert f["answer"].startswith("Bihar has both the lowest income per person (₹69,211, 2024-25)")
    assert f["summary"][-1].startswith("Bihar is lowest on income per person")
    assert [b["name"] for b in f["bars"]["p"]][:3] == ["Bihar", "Uttar Pradesh", "Jharkhand"]
    assert f["table"][0]["name"] == "Bihar" and f["table"][0]["rank_p"] == "32"


def test_richest_wording(inp):
    f = ranking.page_facts(inp, "richest")
    assert f["answer"] == ("Maharashtra has the largest economy (₹46.22 lakh crore) and Sikkim the highest income per "
                           "person (₹6,46,183), 2024-25.")
    assert f["page_id"] == "richest-state" and f["path"] == "/economy/richest-state/"
    assert [x["href"] for x in f["links"]] == ["/economy/gsdp/maharashtra/", "/economy/gsdp/tamil-nadu/",
                                               "/economy/gsdp/uttar-pradesh/"]
    assert f["notes"][1] == ("No figure is published for Dadra and Nagar Haveli and Daman and Diu, "
                             "Ladakh, Lakshadweep and Nagaland.")


@pytest.mark.parametrize("kind", ["richest", "poorest"])
def test_every_printed_number_is_in_values(inp, kind):
    f = ranking.page_facts(inp, kind)
    have = {t for s in f["values"].values() for t in TOKEN.findall(s)}
    for text in printed(f):
        for t in TOKEN.findall(text):
            assert t in have, (t, text)


@pytest.mark.parametrize("kind", ["richest", "poorest"])
def test_shapes(inp, kind):
    f = ranking.page_facts(inp, kind)
    assert len(f["bars"][f["measures"][0]["key"]]) == 10
    assert len(f["card"]["bars"]) == 5 and len(f["notes"]) <= 3
    assert f["datasets"] == {o.dataset for o in f["obs"]}
    for m in f["measures"]:
        assert not re.search(r"grew [−-]", " ".join(f["summary"]))
    assert len(ranking.measures(inp)) == 3 and ranking.measures(inp)["m"]["all_india"] == 14.96
