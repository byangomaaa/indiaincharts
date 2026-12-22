import json
import re
from pathlib import Path

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.pages import gsdp
from indicharts_pipeline.pages import load as L

GOLD = json.loads((Path(__file__).parent / "fixtures" / "prototype-golden.json").read_text())
TOKEN = re.compile(r"\d{4}-\d{2}|\d+(?:st|nd|rd|th)\b|\d+(?:,\d+)*(?:\.\d+)?")  # as site/prototype/tests/test_number_match.py
YEAR = re.compile(r"\d{4}-\d{2}")


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


def strip(s):
    return s.replace("**", "")


def printed(f):
    """Every visible string of the answer, summary, stand, card and table."""
    out = [f["answer"]["text"], *f["summary"]]
    out += [s for row in f["stand"] for s in row.values()]
    c = f["card"]
    out += [c["title"], c["figure"], c["unit"], *c["claim"], c["bars_title"], c["label"]]
    out += [s for b in c["bars"] for s in (b["name"], b["value_str"], b["rank_label"])]
    out += [s for row in f["table"] for s in row.values()]
    return out


def test_golden_maharashtra_on_mospi_only():
    f = gsdp.state_facts(L.load(FROZEN, datasets=("mospi-nas-state",)), "27")
    g = GOLD["state"]["Maharashtra"]
    assert f["latest"] == g["latest"] and f["rank_year"] == g["rank_year"]
    for k, v in g["facts"].items():
        assert f["values"][k] == v, k
    assert [[r["year"], r["cur"], r["con"], r["growth"], r["pc"]] for r in f["table"]] == g["table"]


def test_rank_year_with_assam_and_haryana(inp):
    assert gsdp.ranked_units(inp) >= {"18", "6", "27"}
    assert len(gsdp.ranked_units(inp)) == 32
    assert gsdp.rank_year(inp, "gsdp_current", gsdp.ranked_units(inp)) == "2024-25"


def test_state_latest_year_is_its_own(inp):
    a = gsdp.state_facts(inp, "18")
    assert a["latest"] == "2024-25" and "no_latest" in a["note_keys"]
    assert "in 2024-25 at current prices" in strip(a["answer"]["text"])
    assert "(MoSPI" not in a["answer"]["text"]
    m = gsdp.state_facts(inp, "27")
    assert m["latest"] == "2025-26" and "no_latest" not in m["note_keys"]
    assert m["answer"]["figure"] == "₹51.01 lakh crore"
    assert m["answer"]["text"] == (
        "Maharashtra's GDP (Gross State Domestic Product) was **₹51.01 lakh crore** in 2025-26 at current prices, "
        "the largest of any state or UT in 2024-25.")


def test_summary_rank_sentence_counts_units(inp):
    m = gsdp.state_facts(inp, "27")
    assert m["summary"][2].startswith(
        "In 2024-25, the latest year with a figure for every state and UT ranked (32 of 36), Maharashtra ranked **1st** by GSDP")


def test_summary_branches(inp):
    seen_rank1 = seen_other = False
    for geo in gsdp.ranked_units(inp):
        f = gsdp.state_facts(inp, geo)
        text = " ".join(strip(s) for s in f["summary"])
        assert "  " not in text and " ." not in text and ",," not in text
        assert text.count("The only year of real contraction") <= 1
        if f["values"]["rank"] == "1st":
            seen_rank1 = True
            assert "times the size of second-placed" in text
        else:
            seen_other = True
            assert "second-placed" not in text
    assert seen_rank1 and seen_other


def test_jk_note_and_neighbours(inp):
    assert "jk_former_state" in gsdp.state_facts(inp, "1")["note_keys"]
    top = gsdp.ranking(inp, "gsdp_current", "2024-25")
    first, second, last = top[0][0], top[1][0], top[-1][0]
    assert gsdp.state_facts(inp, first)["neighbours"] == {"above": None, "below": second}
    assert gsdp.state_facts(inp, last)["neighbours"]["below"] is None


def test_computed_growth_matches_constant_prices(inp):
    f = gsdp.state_facts(inp, "27")
    row = next(r for r in f["table"] if r["year"] == "2020-21")
    assert row["growth"] == "−9.5%"
    assert f["trend"]["labels"]["dip"] == {"year": "2020-21", "text": "−9.5% in 2020-21"}


def test_bars_mark_the_state_outside_the_top(inp):
    f = gsdp.state_facts(inp, "18")  # Assam, outside the top 10
    assert len(f["rank_bars"]) == 10 and f["rank_bars"][-1]["geo"] == "18" and f["rank_bars"][-1]["is_self"]
    assert len(f["card"]["bars"]) == 5 and f["card"]["bars"][-1]["is_self"]
    assert f["card"]["bars"][-1]["rank_label"] == f["values"]["rank"] and f["card"]["bars"][-1]["value_str"] == ""
    assert f["card"]["claim_ratio"] is None
    m = gsdp.state_facts(inp, "27")
    assert m["card"]["claim"][1] == "1.48 times the size of Tamil Nadu" and m["card"]["claim_ratio"] == "1.48 times"
    assert [r["href"] for r in m["related"]] == ["/economy/richest-state/", "#trend", "#method"]


def test_datasets_and_obs(inp):
    a = gsdp.state_facts(inp, "18")
    assert "rbi-handbook-states" in a["datasets"]
    assert all(isinstance(o, L.Obs) for o in a["obs"])
    assert L.last_updated(inp, a["obs"])


def test_live_data_invariants():
    live = L.load(DATA)
    units = gsdp.ranked_units(live)
    assert units
    for geo in units:
        f = gsdp.state_facts(live, geo)
        allowed = set(f["values"].values())
        for s in printed(f):
            bad = [t for t in TOKEN.findall(s) if t not in allowed and not YEAR.fullmatch(t)]
            assert not bad, (geo, s, bad)
