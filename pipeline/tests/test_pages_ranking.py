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
    out = [f["answer"]["text"], *f["summary"], *f["notes"], f["card"]["title"], f["card"]["figure"], f["card"]["unit"],
           f["card"]["bars_title"], f["card"]["label"], f["card"]["name"]]
    out += [s for r in f["related"] for s in (r["q"], r["a"])]
    out += [s for r in f["two_measures"] for s in (r["label"], r["name"], r["figure"], r["sub"])]
    out += [s for rows in f["bars"].values() for b in rows for s in (b["name"], b["value_str"], b["title"])]
    out += [s for r in f["table"] for k, s in r.items() if k not in ("geo", "path")]
    out += [s for b in f["card"]["bars"] for s in (b["name"], b["value_str"], b["rank_label"])]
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
    assert f["answer"]["text"].startswith("Bihar has both the lowest income per person (₹69,211, 2024-25)")
    assert f["summary"][-1].startswith("Bihar is lowest on income per person")
    assert [b["name"] for b in f["bars"]["p"]][:3] == ["Bihar", "Uttar Pradesh", "Jharkhand"]
    assert f["table"][0]["name"] == "Bihar" and f["table"][0]["rank_p"] == "32"


def test_richest_wording(inp):
    f = ranking.page_facts(inp, "richest")
    assert f["answer"] == {"figure": None, "text": ("Maharashtra has the largest economy (₹46.22 lakh crore) and Sikkim the highest income per "
                           "person (₹6,46,183), 2024-25.")}
    assert f["page_id"] == "richest-state" and f["path"] == "/economy/richest-state/"
    assert [x["href"] for x in f["links"]] == ["/economy/gsdp/maharashtra/", "/economy/gsdp/tamil-nadu/",
                                               "/economy/gsdp/uttar-pradesh/"]
    assert f["notes"][1] == ("The sources have no 2024-25 figure for "
                             "Dadra and Nagar Haveli and Daman and Diu, Ladakh, Lakshadweep and Nagaland.")
    assert ranking.page_facts(inp, "poorest")["notes"][1] == (
        "The sources have no 2024-25 income per person figure for Dadra and Nagar Haveli and Daman and Diu, "
        "Ladakh, Lakshadweep and Nagaland; each has a poverty share.")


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


@pytest.mark.parametrize("kind, title, name, fig", [("richest", "Richest state in India, 2024-25", "Maharashtra", "₹46.22"),
                                                     ("poorest", "Poorest state in India, 2024-25", "Bihar", "₹69,211")])
def test_card_follows_the_spec(inp, kind, title, name, fig):
    c = ranking.page_facts(inp, kind)["card"]
    assert (c["title"], c["name"], c["figure"]) == (title, name, fig)
    assert [b["is_self"] for b in c["bars"]] == [True, False, False, False, False]
    assert c["bars"][0]["name"] == name and c["bars"][0]["value_str"] == ""
    assert max(b["frac"] for b in c["bars"]) == 1.0 and all({"value", "rank_label"} <= set(b) for b in c["bars"])
    assert c["label"].startswith(f"Share card: {title}. {name} ") and fig in c["label"]


def test_poorest_card_fractions_are_over_the_five_bars(inp):
    c = ranking.page_facts(inp, "poorest")["card"]
    five = [b["value"] for b in c["bars"]]
    assert [b["frac"] for b in c["bars"]] == [x / max(five) for x in five]


def test_related_questions(inp):
    r = ranking.page_facts(inp, "richest")["related"]
    assert [x["q"] for x in r] == ["Which is the poorest state in India?", "Which state has the highest income per person?",
                                   "Which state has the largest economy?"]
    assert [x["href"] for x in r] == ["/economy/poorest-state/", None, None]
    assert r[0]["a"] == "By income per person in 2024-25: Bihar (₹69,211)."
    p = ranking.page_facts(inp, "poorest")["related"]
    assert p[0]["a"] == ("By total GSDP in 2024-25: Maharashtra (₹46.22 lakh crore). "
                         "By income per person: Sikkim (₹6,46,183).")
    assert [x["href"] for x in p] == ["/economy/richest-state/", None, None]
    assert p[2]["q"] == "What is multidimensional poverty?"


def test_richest_note_lists_units_missing_both_measures():
    i = L.load(FROZEN)
    i.nas["pcnsdp_current"]["13"] = dict(i.nas["pcnsdp_current"]["27"])   # Nagaland: income per person only
    f = ranking.page_facts(i, "richest")
    assert "Nagaland" not in f["notes"][1] and "Ladakh" in f["notes"][1]


def test_richest_card_bars_carry_one_decimal(inp):
    c = ranking.page_facts(inp, "richest")["card"]
    f = ranking.page_facts(inp, "richest")
    for b in c["bars"][1:]:
        assert re.fullmatch(r"\d+\.\d", b["value_str"]), b["value_str"]
        assert f["values"][f"card:{b['geo']}"] == b["value_str"]


def test_bar_values_are_bare_numbers(inp):
    """Owner review item 4: the unit is in the bar heading, so each bar shows only its number."""
    r, p = ranking.page_facts(inp, "richest"), ranking.page_facts(inp, "poorest")
    assert [b["value_str"] for b in r["bars"]["g"][:2]] == ["46.22", "31.19"]
    assert r["bars"]["p"][0]["value_str"] == "6,46,183"
    assert p["bars"]["p"][0]["value_str"] == "69,211" and p["bars"]["m"][0]["value_str"] == "33.76"
    for f in (r, p):
        for rows in f["bars"].values():
            assert not any(c in b["value_str"] for b in rows for c in "₹% "), rows
            assert all(b["title"].count("₹") + b["title"].count("%") == 1 for b in rows)


def test_poverty_note_on_the_poorest_page(inp):
    """Owner review item 6: the survey name comes from the NITI source line (NFHS-5, 2019-21)."""
    p = ranking.page_facts(inp, "poorest")
    assert p["notes"][-1] == "These are survey estimates (NFHS-5). Small differences between states may not be meaningful."
    assert len(p["notes"]) == 3
    assert not any("survey" in n for n in ranking.page_facts(inp, "richest")["notes"])


def test_ranking_cards_claim_and_leader_label(inp):
    """Owner review items 7, 8, 10: one claim line (a ratio or a percentage, never a second ₹ figure), the leader's
    bar labelled, and one "per person" in the poorest card's bar heading."""
    r, p = ranking.page_facts(inp, "richest"), ranking.page_facts(inp, "poorest")
    g = {k: v for k, v in ranking.measures(inp)["g"]["ranked"][:2]}
    ratio = f"{g['27'] / g['33']:.2f}"
    assert r["card"]["claim"] == [f"{ratio} times the size of Tamil Nadu in 2024-25"]
    assert r["card"]["claim_ratio"] is None and r["values"]["card_ratio"] == ratio
    low = sorted(ranking.measures(inp)["p"]["ranked"], key=lambda gv: gv[1])[:2]
    pct = f"{(1 - low[0][1] / low[1][1]) * 100:.1f}"
    assert p["card"]["claim"] == [f"{pct}% below Uttar Pradesh in 2024-25"]
    assert p["card"]["claim_ratio"] is None and p["values"]["card_below_pct"] == pct
    for f in (r, p):
        assert not any("₹" in s for s in f["card"]["claim"])
    assert r["card"]["bars"][0]["rank_label"] == "1st" and p["card"]["bars"][0]["rank_label"] == "Lowest"
    assert all(b["rank_label"] == "" for f in (r, p) for b in f["card"]["bars"][1:])
    assert p["card"]["bars_title"] == "Lowest income per person, 2024-25, ₹"
    assert r["card"]["bars_title"] == "Largest state economies, 2024-25, ₹ lakh crore"
    for f in (r, p):
        have = {t for s in f["values"].values() for t in TOKEN.findall(s)}
        for s in [*f["card"]["claim"], *(b["rank_label"] for b in f["card"]["bars"])]:
            assert all(t in have for t in TOKEN.findall(s)), s
