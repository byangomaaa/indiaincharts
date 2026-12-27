"""Page texts (texts.py, Ruling P26): the prototypes' headings, ledes, captions and share titles, figures from the facts."""
import copy

import pytest
from conftest import FROZEN

from indicharts_pipeline.pages import calc, gate, geo_map, gsdp, ranking, text, texts
from indicharts_pipeline.pages import load as L

MOSPI = "Source: MoSPI, National Accounts Statistics, state series (2011-12 base)."
NITI = ("Source: NITI Aayog, National Multidimensional Poverty Index: A Progress Review 2023 (NFHS-5, 2019-21), "
        "published 17 July 2023.")
CPI = ("Source: MoSPI, Consumer Price Index, All India, Combined, General (2012=100 to December 2025; "
       "2024=100 from January 2025, linked with factor 0.5267).")


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


@pytest.fixture(scope="module")
def pages(inp):
    out = {g: ("state", gsdp.state_facts(inp, g)) for g in ("27", "18")}
    out["richest"] = ("ranking", ranking.page_facts(inp, "richest"))
    out["poorest"] = ("ranking", ranking.page_facts(inp, "poorest"))
    out["calc"] = ("calc", calc.page_facts(inp))
    return out


def _texts(inp, pages, key):
    kind, f = pages[key]
    return texts.texts_for(kind, f, inp)


def test_state_texts_rank_one(inp, pages):
    """Maharashtra on FROZEN: the a_atlas.py / common.py strings, figures from the facts."""
    t = _texts(inp, pages, "27")
    assert t["stand_h2"] == "Where Maharashtra stands"
    assert t["trend_h2"] == "Maharashtra’s economy is 4.0 times its 2011-12 size"
    assert t["trend_lede"] == ("GSDP, ₹ lakh crore, 2011-12 to 2025-26. Solid line: current prices. Dashed line: "
                               "2011-12 prices; 2.25 times the 2011-12 level, average growth 6.0% a year.")
    assert t["trend_title"] == "Maharashtra GSDP, 2011-12 to 2025-26"
    assert t["trend_desc"] == ("Line chart in lakh crore rupees. At current prices GSDP rose from 12.80 to 51.01; "
                               "at 2011-12 prices from 12.80 to 28.83.")
    assert t["trend_unit"] == "₹ lakh crore" and t["trend_ends"] == ["current prices", "2011-12 prices"]
    assert t["rank_h2"] == "Maharashtra is 1.48 times the size of Tamil Nadu"
    assert t["rank_lede"] == ("GSDP at current prices, ₹ lakh crore, 2024-25. The 10 largest of 32 states and UTs "
                              "with a figure.")
    assert t["rank_all"] == {"text": "All 32 ranked", "href": "/economy/gsdp/ranking/"}
    assert t["bars_aria"] == "Top 10 states and UTs by GSDP, 2024-25, ₹ lakh crore"
    assert t["map_aria"] == ("Map of India by state and UT, shaded by GSDP in 2024-25, darker is larger. "
                             "Maharashtra is shown in red. Hatched: no figure.")
    assert t["legend"]["h"] == "GSDP, 2024-25, ₹ lakh crore" and t["legend"]["nd"] == "No data"
    # 32 ranked units now (Assam and Haryana from RBI), so the shades differ from the 30-unit prototype
    assert t["legend"]["items"] == ["₹0.1–0.6", "₹0.7–3.5", "₹5.2–12.13", "₹12.14–17.0", "₹18.1–46.2"]
    assert t["table_h2"] == "Maharashtra GSDP by year"
    assert t["table_caption"] == (
        "Maharashtra GSDP by year. Small figure with the 2011-12 prices value: real growth on the previous year. "
        "1 lakh crore = ₹1 trillion. Income per person is per-capita NSDP. A dash marks a figure not available. "
        "Source: MoSPI.")
    assert t["table_cols"] == ["Year", "GSDP, current (₹ lakh crore)", "GSDP, 2011-12 prices (₹ lakh crore), growth",
                               "Income per person (₹)"]
    s = t["share"]
    assert list(s) == ["map", "card", "trend", "rank", "table"]
    assert s["map"]["title"] == ("Maharashtra: 13.5% of the combined GSDP of the 32 states and UTs with a figure, "
                                 "2024-25")
    assert s["map"]["sub"] == "Maharashtra in red. Darker shade: larger GSDP. Hatched: no figure."
    assert s["map"]["credit"] == "Boundaries: Survey of India."
    assert s["map"]["link"] == s["rank"]["link"] == "https://indicharts.com/economy/gsdp/ranking/"
    assert s["card"] == {"title": "GDP of Maharashtra, 2025-26: ₹51.01 lakh crore", "sub": "",
                         "link": "https://indicharts.com/economy/gsdp/maharashtra/#card", "source": MOSPI}
    assert s["trend"]["title"] == t["trend_h2"]
    assert s["trend"]["sub"] == ("GSDP, ₹ lakh crore. Solid: current prices. Dashed: 2011-12 prices, inflation "
                                 "removed (2.25 times).")
    assert s["rank"]["title"] == "Maharashtra is 1.48 times the size of Tamil Nadu, 2024-25"
    assert s["rank"]["sub"] == "GSDP at current prices, ₹ lakh crore. The 10 largest state economies."
    assert s["table"]["title"] == "Maharashtra GSDP by year, 2011-12 to 2025-26"
    assert s["table"]["sub"] == "GSDP in ₹ lakh crore. Income per person (per-capita NSDP) in ₹."
    assert s["table"]["link"] == "https://indicharts.com/economy/gsdp/maharashtra/#table"
    all_lines = " ".join(text.sources(pages["27"][1], inp))
    assert s["map"]["source"] == all_lines   # the map shows Assam and Haryana (RBI)
    assert s["rank"]["source"] == MOSPI      # the ten largest are all MoSPI figures, as the rank caption says
    assert text.captions("state", pages["27"][1], inp)["rank"] == "Data: 2024-25. Source: MoSPI."
    assert s["trend"]["source"] == s["table"]["source"] == MOSPI
    assert t["credit"] == all_lines + " Chart: IndiCharts, CC BY 4.0."
    lu = L.last_updated(inp, pages["27"][1]["obs"])
    assert t["updated_long"] == f"{lu.day} {text.fmt.MONTHS[lu.month - 1]} {lu.year}"
    assert [x["id"] for x in t["toc"]] == ["map", "stand", "card", "trend", "rank", "table", "summary", "method",
                                           "related"]
    assert t["toc"][1]["label"] == "Where Maharashtra stands" and t["toc"][3]["label"] == "Trend since 2011-12"
    below = pages["27"][1]["neighbours"]["below"]
    assert t["siblings"] == [
        {"name": "Maharashtra", "path": "/economy/per-capita-income/maharashtra/",
         "label": "Per capita income of Maharashtra"},
        {"name": inp.names[below], "path": f"/economy/gsdp/{text.slugs.slug(below)}/",
         "label": f"GDP of {inp.names[below]}"},
        {"name": "Richest state in India", "path": "/economy/richest-state/", "label": "Richest state in India"},
        {"name": "Poorest state in India", "path": "/economy/poorest-state/", "label": "Poorest state in India"},
        {"name": "Inflation calculator", "path": "/tools/inflation-calculator/", "label": "Inflation calculator"}]


def test_state_texts_outside_top_ten(inp):
    """A state below 10th: the rank heading names its place, and no line claims the bars are the ten largest."""
    f = gsdp.state_facts(inp, "30")   # Goa
    t = texts.texts_for("state", f, inp)
    v = f["values"]
    assert t["rank_h2"] == f"Goa ranks {v['rank']} of 32 by GSDP"
    assert t["rank_lede"] == "GSDP at current prices, ₹ lakh crore, 2024-25."
    assert t["bars_aria"] == "States and UTs by GSDP, 2024-25, ₹ lakh crore"
    assert t["share"]["rank"]["sub"] == "GSDP at current prices, ₹ lakh crore."
    assert t["siblings"][0]["label"] == "Per capita income of Goa"
    assert [x["label"] for x in t["siblings"][1:3]] == [f"GDP of {inp.names[g]}" for g in
                                                       (f["neighbours"]["above"], f["neighbours"]["below"])]


def test_state_texts_rbi_state(inp, pages):
    """Assam's own series is RBI: the trend, table and card share sources and the table caption say so."""
    t = _texts(inp, pages, "18")
    rbi = text.sources(pages["18"][1], inp)[0]
    assert rbi.startswith("Source: RBI, Handbook")
    assert t["share"]["trend"]["source"] == t["share"]["table"]["source"] == rbi
    assert t["table_caption"].endswith("A dash marks a figure not available. Source: RBI.")
    assert t["trend_lede"].startswith("GSDP, ₹ lakh crore, 2011-12 to 2024-25.")


def test_ranking_texts(inp, pages):
    t = _texts(inp, pages, "richest")
    assert t["stand_h2"] == "The two measures"
    assert t["map_aria"] == ("Map of India: states shaded by the selected measure; the leader is in red; "
                             "no-figure areas are hatched.")
    assert t["bars_h2"] == {"g": "Ten largest economies, 2024-25, ₹ lakh crore", "p": "Ten highest incomes per person, 2024-25, ₹"}
    assert t["lede"]["g"] == ("GSDP at current prices, ₹ lakh crore, 2024-25. Ten largest of 32 states and UTs with "
                              "a figure. Every state is in the table below.")
    assert t["lede"]["p"] == ("Income per person (per-capita net state domestic product, current prices), ₹, 2024-25. "
                              "Ten highest of 32 states and UTs with a figure. Every state is in the table below.")
    assert t["bars_aria"] == {"g": "Total GDP by state and UT, 2024-25",
                              "p": "Income per person by state and UT, 2024-25"}
    assert t["legend"]["g"]["h"] == "Total GDP, ₹ lakh crore, 2024-25"
    assert t["legend"]["p"]["h"] == "Income per person, ₹ per person, 2024-25; labels in ₹ lakh"
    assert t["legend"]["g"]["items"] == ["0.13–0.60", "0.68–3.48", "5.16–12.13", "12.14–17.01", "18.12–46.22"]
    assert t["legend"]["p"]["items"][0] == "69,211–1,57,141" and t["legend"]["p"]["nd"] == "No figure"
    m, r = t["share"]["map"], t["share"]["rank"]
    assert m["title"] == {"g": "Maharashtra has the largest economy: ₹46.22 lakh crore, 2024-25",
                          "p": "Sikkim has the highest income per person: ₹6,46,183, 2024-25"}
    assert m["sub"] == {"g": "Maharashtra in red. Darker shade: larger GSDP. Hatched: no figure.",
                        "p": "Sikkim in red. Darker shade: higher income per person. Hatched: no figure."}
    assert m["credit"] == "Boundaries: Survey of India." and m["link"] == "https://indicharts.com/economy/richest-state/"
    assert r["title"] == {"g": "Largest state economies, 2024-25: Maharashtra first",
                          "p": "Highest income per person, 2024-25: Sikkim first"}
    assert r["sub"] == {"g": "GSDP at current prices, ₹ lakh crore. Ten largest state economies.",
                        "p": "Income per person, ₹, current prices. Ten highest."}
    rbi_ah = text.sources(pages["richest"][1], inp)[1]
    assert m["source"]["g"] == f"{MOSPI} {rbi_ah}"
    assert t["share"]["table"] == {
        "title": "Richest state in India: all states and UTs",
        "sub": "Figure after each value: rank, 1 = highest value. A dash marks a figure not available in this dataset.",
        "link": "https://indicharts.com/economy/richest-state/#table",
        "source": " ".join(text.sources(pages["richest"][1], inp))}
    assert t["table_h2"] == "All states and UTs"
    assert t["table_cols"] == ["State", "GSDP, 2024-25 (₹ lakh crore)", "Income per person, 2024-25 (₹)"]
    assert t["table_caption"] == ("Figure after each value: rank, 1 = highest value. A dash marks a figure not "
                                  "available in this dataset. Source: MoSPI; RBI.")
    assert [x["id"] for x in t["toc"]] == ["map", "stand", "rank", "table", "summary", "method", "related"]
    assert [x["label"] for x in t["siblings"][:2]] == ["State-wise GDP of India", "State-wise per capita income of India"]
    assert t["siblings"][2] == {"name": "Maharashtra", "path": "/economy/gsdp/maharashtra/",
                                "label": "GDP of Maharashtra"}

    p = _texts(inp, pages, "poorest")
    assert p["bars_h2"] == {"p": "Ten lowest incomes per person, 2024-25, ₹", "m": "Ten highest poverty shares, 2019-21, %"}
    assert p["share"]["map"]["title"]["p"] == "Bihar has the lowest income per person: ₹69,211, 2024-25"
    assert p["share"]["map"]["title"]["m"] == "Bihar has the highest poverty share: 33.76%, 2019-21"
    assert p["share"]["map"]["source"]["m"] == NITI
    assert p["share"]["rank"]["sub"]["p"] == "Income per person, ₹, current prices. Ten lowest."
    assert p["lede"]["p"].startswith("Income per person (per-capita net state domestic product, current prices), ₹, "
                                     "2024-25. Ten lowest of 32")
    assert p["table_cols"] == ["State", "Income per person, 2024-25 (₹)", "Poverty share, 2019-21 (%)"]
    assert p["table_caption"] == ("Figure after each value: rank, 1 = highest value. Listed lowest income first. "
                                  "A dash marks a figure not available in this dataset. Source: MoSPI; RBI; NITI Aayog.")
    assert p["share"]["table"]["sub"] == ("Figure after each value: rank, 1 = highest value; lowest income first. "
                                          "A dash marks a figure not available in this dataset.")
    assert p["legend"]["m"]["items"] == ["0.55–3.43", "3.52–5.88", "6.06–9.67", "11.66–15.68", "16.37–33.76"]


def test_calc_texts(inp, pages):
    t = _texts(inp, pages, "calc")
    f = pages["calc"][1]
    end = f["values"]["chart_end"]
    assert t["chart_h2"] == t["chart_title"] == "Value of ₹100 from 2013, by year"
    assert t["chart_desc"] == f"Line chart in rupees. ₹100 in 2013 equals ₹{f['values']['chart:2025']} in 2025 prices."
    assert t["chart_unit"] == "₹, annual average prices"
    assert t["share"]["chart"] == {"title": f"₹100 in 2013 is worth ₹{end} in 2025 prices",
                                   "sub": "Annual average prices, 2013–2025.",
                                   "link": "https://indicharts.com/tools/inflation-calculator/", "source": CPI}
    assert t["table_h2"] == f["table_heading"] == "₹100 in earlier years, in 2025 prices"
    assert t["table_caption"] == "₹100 in each year, in 2025 prices. Data: 2013 to 2025. Source: MoSPI."
    assert t["table_cols"] == ["Year", "Value in 2025 (₹)"]
    assert t["share"]["table"] == {"title": "₹100 in earlier years, in 2025 prices",
                                   "sub": "Consumer Price Index, all-India, 2013 onward.",
                                   "link": "https://indicharts.com/tools/inflation-calculator/#table", "source": CPI}
    assert t["toc"] == [{"id": "calc", "label": "Calculator"}, {"id": "chart", "label": "Chart"},
                        {"id": "table", "label": "Table"}, {"id": "method", "label": "Source and method"}]
    assert t["credit"] == CPI + " Chart: IndiCharts, CC BY 4.0."
    assert [x["path"] for x in t["siblings"]] == [
        "/economy/richest-state/", "/economy/poorest-state/", "/economy/gsdp/ranking/", "/economy/per-capita-income/ranking/"]


def test_texts_are_deterministic_and_clean(inp, pages):
    for key, (kind, f) in pages.items():
        a, b = texts.texts_for(kind, f, inp), texts.texts_for(kind, f, inp)
        assert a == b, key
        flat = repr(a)
        for label in ("provisional", "advance estimate", "revised", "quick estimate"):   # no status labels
            assert label not in flat.lower(), (key, label)


def test_bar_count_comes_from_the_data(inp):
    """The lede counts the bars drawn, and adds only that count to values: a stray 10 elsewhere is caught."""
    f = copy.deepcopy(gsdp.state_facts(inp, "27"))
    dropped = f["rank_bars"].pop()
    for k in [k for k in f["values"] if k.startswith(f"bar:{dropped['geo']}")]:
        del f["values"][k]
    t = texts.texts_for("state", f, inp)
    assert t["rank_lede"] == "GSDP at current prices, ₹ lakh crore, 2024-25. The 9 largest of 32 states and UTs with a figure."
    assert t["bars_aria"] == "Top 9 states and UTs by GSDP, 2024-25, ₹ lakh crore"
    page = {**f, "texts": t}
    assert "10" not in page["values"].values() and gate.check_page(page, "state") == []
    page["summary"] = [*page["summary"][:-1], page["summary"][-1] + " 10 more."]
    assert any("number 10 is not in values" in p for p in gate.check_page(page, "state"))
    assert "lakh_crore_in_trillion" not in f["values"] and "1 lakh crore = ₹1 trillion." in t["table_caption"]


def test_ranking_values_hold_no_constants(inp):
    f = ranking.page_facts(inp, "richest")
    before = dict(f["values"])
    t = texts.texts_for("ranking", f, inp)
    added = set(f["values"]) - set(before)
    # only the legend numbers it prints, and the count of state pages in the all-states block
    assert added and all(k.startswith("legend:") or k == "all_states_n" for k in added), added
    assert t["table_caption"].startswith("Figure after each value: rank, 1 = highest value.")


def test_fixed_texts_are_banned_checked_only(inp, pages):
    kind, f = pages["poorest"]
    page = {**f, "texts": texts.texts_for(kind, f, inp)}
    assert gate.check_page(page, kind) == []
    bad = copy.deepcopy(page)
    bad["texts"]["table_caption"] += " Just 777."
    bad["texts"]["share"]["table"]["sub"] += " Simply 888."
    problems = gate.check_page(bad, kind)
    assert any("texts.table_caption" in p and "'just'" in p for p in problems)
    assert any("texts.share.table.sub" in p and "'simply'" in p for p in problems)
    assert not any("number 777" in p or "number 888" in p for p in problems)
    sub = copy.deepcopy(page)
    sub["texts"]["share"]["map"]["sub"]["p"] += " 999."   # other subs are number-matched
    assert any("999" in p for p in gate.check_page(sub, kind))


def test_public_helpers():
    assert geo_map.bins({"a": 1.0, "b": 2.0, "c": 3.0, "d": 4.0, "e": 5.0}) == {"a": 0, "b": 1, "c": 2, "d": 3, "e": 4}
    assert ranking.bare({"fmt": "indian"}, 69211.0) == "69,211" and ranking.bare({"fmt": "pct2"}, 33.76) == "33.76"
    assert text.short(["niti-mpi", "mospi-nas-state"]) == "MoSPI; NITI Aayog"


def test_state_texts_jk_growth_span(inp, monkeypatch):
    """J&K: the trend heading, lede and share sub compare with 2019-20 (the UT), never with the former state."""
    f = gsdp.state_facts(inp, "1")
    t, v = texts.texts_for("state", f, inp), f["values"]
    assert t["trend_h2"] == f"Jammu and Kashmir’s economy is {v['nominal_multiple']} times its 2019-20 size"
    assert t["trend_lede"].endswith(f"prices; {v['real_multiple']} times the 2019-20 level, average growth "
                                    f"{v['real_cagr']}% a year.")
    assert t["share"]["trend"]["sub"].endswith(f"inflation removed ({v['real_multiple']} times since 2019-20).")
    assert not gate.check_page({**f, "texts": t}, "state")
    monkeypatch.setattr(gsdp, "JK_SINCE", "2024-25")   # too few years for a span: headings without a multiple
    f = gsdp.state_facts(inp, "1")
    t = texts.texts_for("state", f, inp)
    assert t["trend_h2"] == "Jammu and Kashmir GSDP, 2011-12 to 2025-26"
    assert t["trend_lede"].endswith("Dashed line: 2011-12 prices.") and "times" not in t["share"]["trend"]["sub"]


def test_bar_headings_carry_the_unit_once(inp):
    """Owner review item 4: the unit appears once, in the bar heading; the share title keeps the leader's figure."""
    i = inp
    r = texts.texts_for("ranking", ranking.page_facts(i, "richest"), i)
    assert r["bars_h2"] == {"g": "Ten largest economies, 2024-25, ₹ lakh crore", "p": "Ten highest incomes per person, 2024-25, ₹"}
    assert r["share"]["map"]["title"]["g"] == "Maharashtra has the largest economy: ₹46.22 lakh crore, 2024-25"
    p = texts.texts_for("ranking", ranking.page_facts(i, "poorest"), i)
    assert p["bars_h2"] == {"p": "Ten lowest incomes per person, 2024-25, ₹", "m": "Ten highest poverty shares, 2019-21, %"}
