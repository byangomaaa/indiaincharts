import json
import re
import shutil
from pathlib import Path

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline import tables
from indicharts_pipeline.pages import gsdp
from indicharts_pipeline.pages import load as L
from indicharts_pipeline.store import OBS_SORT

GOLD = json.loads((Path(__file__).parent / "fixtures" / "prototype-golden.json").read_text())
TOKEN = re.compile(r"\d{4}-\d{2}|\d+(?:st|nd|rd|th)\b|\d+(?:,\d+)*(?:\.\d+)?")  # as site/prototype/tests/test_number_match.py
YEAR = re.compile(r"\d{4}-\d{2}")


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


def strip(s):
    return s.replace("**", "")


def printed(f):
    """Every visible string: answer, summary, stand, card, table, rank bars, trend labels, related."""
    out = [f["answer"]["text"], *f["summary"]]
    out += [s for row in f["stand"] for s in row.values()]
    c = f["card"]
    out += [c["title"], c["figure"], c["unit"], *c["claim"], c["bars_title"], c["label"]]
    out += [s for b in c["bars"] for s in (b["name"], b["value_str"], b["rank_label"])]
    out += [s for row in f["table"] for s in row.values()]
    out += [s for b in f["rank_bars"] for s in (b["name"], b["value_str"], b["title"])]
    lab = f["trend"]["labels"]
    out += [lab["nominal"], lab["real"]] + ([lab["dip"]["text"]] if lab["dip"] else [])
    out += [s for r in f["related"] for s in (r["q"], r["a"])]
    return out


def unmatched(f):
    allowed = set(f["values"].values())
    return [(s, t) for s in printed(f) for t in TOKEN.findall(s) if t not in allowed and not YEAR.fullmatch(t)]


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
    assert a["answer"]["text"] == (
        "Assam's GDP (Gross State Domestic Product) was **₹6.44 lakh crore** in 2024-25 at current prices, "
        "17th among states and UTs.")
    assert a["summary"][3] == (
        "Assam's income per person (per-capita net state domestic product) was ₹1,59,185 in 2024-25, "
        "and ranked **25th** of 32.")
    m = gsdp.state_facts(inp, "27")
    assert m["latest"] == "2025-26" and "no_latest" not in m["note_keys"]
    assert m["answer"]["figure"] == "₹51.01 lakh crore"
    assert m["answer"]["text"] == (
        "Maharashtra's GDP (Gross State Domestic Product) was **₹51.01 lakh crore** in 2025-26 at current prices, "
        "the largest of any state or UT in 2024-25.")


def test_summary_rank_sentence_counts_units(inp):
    m = gsdp.state_facts(inp, "27")
    assert m["summary"][0] == ("Maharashtra's economy grew **7.9%** in real terms in 2025-26, after 7.3% in 2024-25. "
                               "At current prices Maharashtra's GSDP reached ₹51.01 lakh crore.")
    assert m["summary"][1].startswith("Since 2011-12, Maharashtra's economy has grown 4.0 times")
    assert m["summary"][3].endswith("was ₹3,47,903 in 2025-26, and in 2024-25 it ranked **10th** of 32.")
    assert m["summary"][2].startswith(
        "In 2024-25, the latest year with a figure for every state and UT ranked (32 of 36), Maharashtra ranked **1st** by GSDP")


def test_summary_branches(inp):
    seen_rank1 = seen_other = False
    for geo in gsdp.ranked_units(inp):
        f = gsdp.state_facts(inp, geo)
        text = " ".join(strip(s) for s in f["summary"])
        assert "  " not in text and " ." not in text and ",," not in text
        assert text.count("only year of real contraction") <= 1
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


def _lower_constant(tmp_path, changes):
    """FROZEN copy with Maharashtra's GSDP at 2011-12 prices for some years replaced (a later release)."""
    shutil.copytree(FROZEN, tmp_path / "data", ignore=shutil.ignore_patterns("raw"))
    p = tmp_path / "data" / "observations" / "mospi-nas-state.csv"
    rows = tables.read(p)
    for period, value in changes.items():
        rows.append({"indicator_id": "gsdp_constant", "geo_id": "27", "period": period, "value": f"{value:.0f}",
                     "release_id": "mospi-nas-state@2027-01-01T00:00:00Z", "flags": "", "ref": ""})
    tables.write(p, list(rows[0]), rows, OBS_SORT)
    return L.load(tmp_path / "data")


@pytest.mark.parametrize("both, before", [(False, "after growth of 7.3% in 2024-25"),
                                          (True, "after a contraction of 3.0% in 2024-25")])
def test_contraction_wording(tmp_path, inp, both, before):
    con = {y: o.value for y, o in inp.nas["gsdp_constant"]["27"].items()}
    prev = con["2023-24"] * 0.97 if both else con["2024-25"]
    changes = {"2025-26": prev * 0.98} | ({"2024-25": prev} if both else {})
    f = gsdp.state_facts(_lower_constant(tmp_path, changes), "27")
    assert f["summary"][0].startswith(f"Maharashtra's economy contracted **2.0%** in real terms in 2025-26, {before}.")
    assert f["related"][1]["a"] == "Contracted 2.0% in real terms in 2025-26."
    text = " ".join(printed(f))
    assert "grew −" not in text and "grew -" not in text
    assert f["values"]["growth_real_latest"] == "−2.0" and f["values"]["growth_real_latest_n"] == "2.0"
    assert not unmatched(f)


def test_missing_latest_value_names_geo_and_year(tmp_path):
    shutil.copytree(FROZEN, tmp_path / "data", ignore=shutil.ignore_patterns("raw"))
    p = tmp_path / "data" / "observations" / "mospi-nas-state.csv"
    rows = tables.read(p)
    rows.append({"indicator_id": "pcnsdp_current", "geo_id": "27", "period": "2025-26", "value": "",
                 "release_id": "mospi-nas-state@2027-01-01T00:00:00Z", "flags": "withdrawn", "ref": ""})
    tables.write(p, list(rows[0]), rows, OBS_SORT)
    with pytest.raises(ValueError, match=r"geo 27 \(Maharashtra\): no per-capita NSDP for 2025-26"):
        gsdp.state_facts(L.load(tmp_path / "data"), "27")


def test_live_data_invariants():
    live = L.load(DATA)
    units = gsdp.ranked_units(live)
    assert units
    for geo in units:
        f = gsdp.state_facts(live, geo)
        assert not unmatched(f), geo


def test_possessive_for_a_name_ending_in_s(inp):
    f = gsdp.state_facts(inp, "35")  # Andaman and Nicobar Islands
    assert f["answer"]["text"].startswith("Andaman and Nicobar Islands' GDP")
    text = " ".join([f["answer"]["text"], *f["summary"], *(r["q"] for r in f["related"])])
    assert "Islands's" not in text and "Islands’s" not in text


def test_card_bars_heading_says_which_bars_are_shown(inp):
    m, g = gsdp.state_facts(inp, "27"), gsdp.state_facts(inp, "30")  # Maharashtra (1st), Goa (outside the top 5)
    ry = m["rank_year"]
    assert m["card"]["bars_title"] == f"Five largest state economies, {ry}, ₹ lakh crore"
    assert g["card"]["bars_title"] == f"Four largest state economies and Goa, {ry}, ₹ lakh crore"
    assert [b["is_self"] for b in g["card"]["bars"]] == [False, False, False, False, True]


def test_jk_growth_since_the_union_territory(inp):
    """J&K before 2019-20 is the former state with Ladakh: the since-sentence and average growth start at 2019-20."""
    f = gsdp.state_facts(inp, "1")
    con = {y: o.value for y, o in inp.nas["gsdp_constant"]["1"].items()}
    cur = {y: o.value for y, o in inp.nas["gsdp_current"]["1"].items()}
    assert f["since"] == "2019-20" and f["first"] == "2011-12"
    assert f["values"]["nominal_multiple"] == f"{cur['2025-26'] / cur['2019-20']:.1f}"
    assert f["values"]["real_cagr"] == f"{((con['2025-26'] / con['2019-20']) ** (1 / 6) - 1) * 100:.1f}"
    since = f["summary"][1]
    assert since.startswith("Since 2019-20, Jammu and Kashmir's economy has grown ")
    assert "2011-12" not in since and "2014-15" not in since and "2019-20 (" not in since
    assert "jk_former_state" in f["note_keys"]
    assert not unmatched(f)
    assert gsdp.state_facts(inp, "27")["since"] == "2011-12"


def test_jk_since_sentence_dropped_without_three_years(inp, monkeypatch):
    monkeypatch.setattr(gsdp, "JK_SINCE", "2024-25")   # two periods from the start: too few for a growth span
    f = gsdp.state_facts(inp, "1")
    assert not any(s.startswith("Since ") for s in f["summary"]) and len(f["summary"]) == 3
    assert "nominal_multiple" not in f["values"] and "real_cagr" not in f["values"]
    assert not unmatched(f)


def test_card_claim_counts_states_and_uts(inp):
    """The card rank counts union territories too, as the page's own rank lines do ("21st of 32")."""
    f = gsdp.state_facts(inp, "1")
    assert f["card"]["claim"] == ["21st of 32 states and UTs", "by GSDP in 2024-25"]
    assert not any("state economy" in s for s in f["card"]["claim"])
    assert gsdp.state_facts(inp, "27")["card"]["claim"][0] == "India’s largest state economy:"


def test_two_or_more_contraction_years_get_one_sentence(inp):
    """Owner review 2026-12-23 (item 3): states with several real contraction years say how many and the deepest."""
    f = gsdp.state_facts(inp, "30")  # Goa: 2012-13, 2013-14, 2020-21, 2022-23
    assert f["summary"][1].endswith(" Goa had 4 years of real contraction, the deepest in 2012-13 (−15.4%).")
    assert "only year of real contraction" not in f["summary"][1]
    assert f["values"]["contraction_count"] == "4" and f["values"]["contraction_n"] == "15.4"
    assert not unmatched(f)
    j = gsdp.state_facts(inp, "1")  # J&K: the span starts in 2019-20, so one contraction (2020-21) counts
    assert j["summary"][1].endswith(" Jammu and Kashmir's only year of real contraction was 2020-21 (−1.3%).")
    assert "years of real contraction" not in j["summary"][1] and "contraction_count" not in j["values"]
    a = gsdp.state_facts(inp, "12")  # Arunachal Pradesh: two
    assert a["summary"][1].endswith(" Arunachal Pradesh had 2 years of real contraction, the deepest in 2020-21 (−3.7%).")
    assert not unmatched(a)


def test_a_break_marks_the_own_bar_outside_the_top(inp):
    """Owner review item 2: a state ranked below the bars shown gets a dotted break before its own bar."""
    a = gsdp.state_facts(inp, "18")  # Assam, 17th
    assert [b["break"] for b in a["rank_bars"]] == [False] * 9 + [True]
    assert [b["break"] for b in a["card"]["bars"]] == [False] * 4 + [True]
    ap = gsdp.state_facts(inp, "28")  # Andhra Pradesh, 10th: the tenth bar follows the ninth
    assert not any(b["break"] for b in ap["rank_bars"])
    assert [b["break"] for b in ap["card"]["bars"]] == [False] * 4 + [True]
    m = gsdp.state_facts(inp, "27")
    assert not any(b["break"] for b in m["rank_bars"] + m["card"]["bars"])
