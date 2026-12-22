import shutil
from datetime import date

import pytest
from conftest import FROZEN

from indicharts_pipeline.pages import calc, gsdp, ranking, text
from indicharts_pipeline.pages import load as L

MOSPI = "Source: MoSPI, National Accounts Statistics, state series (2011-12 base)."
NITI = ("Source: NITI Aayog, National Multidimensional Poverty Index: A Progress Review 2023 (NFHS-5, 2019-21), "
        "published 17 July 2023.")
CPI = ("Source: MoSPI, Consumer Price Index, All India, Combined, General (2012=100 to December 2025; "
       "2024=100 from January 2025, linked with factor 0.5267).")
RBI_21 = ("Source: RBI, Handbook of Statistics on Indian States 2025-26 (table 21), published 30 November 2026; "
          "compiled from National Statistics Office, MoSPI.")
RBI_AH = ("Source (Assam and Haryana): RBI, Handbook of Statistics on Indian States 2025-26 (table 21), "
          "published 30 November 2026; compiled from National Statistics Office, MoSPI.")
JK = ("Figures for 2011-12 to 2018-19 relate to the former State of Jammu and Kashmir, including present-day Ladakh "
      "(RBI, Handbook of Statistics on Indian States 2025-26).")


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


@pytest.fixture(scope="module")
def pages(inp):
    out = {g: ("state", gsdp.state_facts(inp, g)) for g in ("27", "18", "6", "1")}
    out["richest"] = ("ranking", ranking.page_facts(inp, "richest"))
    out["poorest"] = ("ranking", ranking.page_facts(inp, "poorest"))
    out["calc"] = ("calc", calc.page_facts(inp))
    return out


def test_source_lines_exact(inp):
    rbi_date = inp.published["rbi-handbook-states"]
    assert rbi_date == date(2026, 11, 30) and inp.published["niti-mpi"] == date(2023, 7, 17)
    assert text.source_line("MoSPI", "National Accounts Statistics, state series", "2011-12 base", None) == MOSPI
    assert text.source_line("NITI Aayog", "National Multidimensional Poverty Index: A Progress Review 2023",
                            "NFHS-5, 2019-21", inp.published["niti-mpi"]) == NITI
    assert text.source_line("MoSPI", "Consumer Price Index, All India, Combined, General",
                            "2012=100 to December 2025; 2024=100 from January 2025, linked with factor 0.5267",
                            None) == CPI
    assert text.rbi_line(21, rbi_date, "2025-26") == RBI_21
    assert text.rbi_line(21, rbi_date, "2025-26", scope="Assam and Haryana") == RBI_AH
    assert text.rbi_line([22, 19, 21], rbi_date, "2025-26").startswith(
        "Source: RBI, Handbook of Statistics on Indian States 2025-26 (tables 19, 21 and 22), published")


def test_page_sources(inp, pages):
    """Every dataset behind a shown value is credited; the page's own state's source comes first (Ruling P7)."""
    rbi, ed = inp.published["rbi-handbook-states"], "2025-26"
    assert inp.reference["rbi-handbook-states"] == "2025-26 edition"
    assert inp.reference["niti-mpi"] == "2023 report"
    ah = "Assam and Haryana"
    assert text.sources(pages["27"][1], inp) == [MOSPI, text.rbi_line([19, 21], rbi, ed, scope=ah)]
    assert text.sources(pages["18"][1], inp) == [
        text.rbi_line([19, 21, 22], rbi, ed), MOSPI.replace("Source:", "Source (other states and UTs):")]
    assert text.sources(pages["richest"][1], inp) == [MOSPI, text.rbi_line([19, 21], rbi, ed, scope=ah)]
    assert text.sources(pages["poorest"][1], inp) == [MOSPI, text.rbi_line(19, rbi, ed, scope=ah), NITI]
    assert text.sources(pages["calc"][1], inp) == [CPI]
    assert all("http" not in s for _, f in pages.values() for s in text.sources(f, inp))  # RBI address never a link


def test_notes(inp, pages):
    assert text.notes_for("18", pages["18"][1], inp) == ["The source has no 2025-26 figure for Assam."]
    assert text.notes_for("6", pages["6"][1], inp) == ["The source has no 2025-26 figure for Haryana."]
    assert text.notes_for("1", pages["1"][1], inp) == [JK]
    assert text.notes_for("27", pages["27"][1], inp) == []
    for g in ("27", "18", "6", "1"):  # the facts carry the final notes
        assert pages[g][1]["notes"] == text.notes_for(g, pages[g][1], inp)
    assert pages["richest"][1]["notes"][0] == "Ranks use 2024-25, the latest year with figures for every reporting state."
    for g in sorted(gsdp.ranked_units(inp)):
        notes = gsdp.state_facts(inp, g)["notes"]
        assert len(notes) <= 3 and all(n.endswith(".") and not n.startswith("Note") for n in notes)
    for _, f in pages.values():
        assert len(f["notes"]) <= 3 and all(n.endswith(".") for n in f["notes"])


def test_editions_come_from_release_data(tmp_path):
    """The RBI edition and the NITI report year come from releases.csv `reference`, never from code (P18)."""
    d = tmp_path / "data"
    shutil.copytree(FROZEN, d)
    rel = d / "releases.csv"
    body = rel.read_text()
    assert body.count("2025-26 edition") == 1 and body.count("2023 report") == 1
    rel.write_text(body.replace("2025-26 edition", "2026-27 edition").replace("2023 report", "2025 report"))
    inp = L.load(d)
    jk = gsdp.state_facts(inp, "1")
    rbi = [s for s in text.sources(jk, inp) if "RBI" in s]
    assert len(rbi) == 1 and "Handbook of Statistics on Indian States 2026-27 (tables" in rbi[0]
    assert jk["notes"] == [JK.replace("2025-26", "2026-27")]
    niti = text.sources(ranking.page_facts(inp, "poorest"), inp)[-1]
    assert "National Multidimensional Poverty Index: A Progress Review 2025 (NFHS-5" in niti
    assert "2025-26" not in " ".join(text.sources(jk, inp))


def test_notes_limit(inp):
    with pytest.raises(ValueError, match="at most three"):
        text.notes_for(None, {"notes": ["A.", "B.", "C.", "D."]}, inp)
    with pytest.raises(ValueError, match="full stop"):
        text.notes_for(None, {"notes": ["No stop"]}, inp)


def test_meta_description_cut():
    answer = "Maharashtra's GDP was **₹51.01 lakh crore** in 2025-26, " + "and more words follow here " * 6
    assert len(answer) > 200
    m = text.meta_description(answer)
    assert len(m) <= 155 and m.endswith("…") and "**" not in m
    body = m[:-1]
    assert answer.replace("**", "").startswith(body) and not answer.replace("**", "")[len(body)].isalnum()
    words = ("abcd " * 40)[:154] + " tail"   # the 154-character room ends exactly before a space
    assert words[154] == " " and text.meta_description(words) == words[:154] + "…"
    assert len(text.meta_description(words)) == 155
    assert text.meta_description("x" * 200) == "x" * 154 + "…"  # no space: a clean cut at the limit
    short = "Goa's GDP was **₹1.2 lakh crore** in 2024-25."
    assert text.meta_description(short) == "Goa's GDP was ₹1.2 lakh crore in 2024-25."


def test_csv_columns(inp, pages):
    f = pages["27"][1]
    header, rows = text.csv_rows("state", f, inp)
    assert header[-2:] == ["source", "page"] and len(rows) == len(f["table"])
    assert all(r[-1] == "https://indicharts.com/economy/gsdp/maharashtra/" for r in rows)
    assert all(len(r) == len(header) for r in rows)
    assert rows[0][0] == "2025-26" and rows[0][1] == "51.01" and rows[0][-2] == MOSPI[len("Source: "):-1]
    cells = [c for r in rows for c in r[:-2]]
    assert not any(ch in c for c in cells for ch in ",₹%+−—")  # no separators, signs or dashes
    for kind, f in pages.values():
        header, rows = text.csv_rows(kind, f, inp)
        assert header[-2:] == ["source", "page"] and rows
        assert all(r[-1] == "https://indicharts.com" + f["path"] and r[-2] for r in rows if any(r[1:-2]))
    a_rows = text.csv_rows("state", pages["18"][1], inp)[1]
    assert all(r[-2].startswith("RBI, Handbook of Statistics on Indian States 2025-26") for r in a_rows)
    header, rows = text.csv_rows("ranking", pages["richest"][1], inp)
    assert len(rows) == 36 and header[0] == "state_or_ut"


def test_titles(pages):
    assert text.title("state", pages["27"][1]) == "GDP of Maharashtra 2025-26: ₹51.01 lakh crore | IndiCharts"
    assert text.title("ranking", pages["richest"][1]) == (
        "Richest state in India by GDP and income per person, 2024-25 | IndiCharts")
    assert text.title("ranking", pages["poorest"][1]) == (
        "Poorest state in India by income per person and poverty, 2024-25 | IndiCharts")
    assert text.title("calc", pages["calc"][1]) == (
        "Inflation calculator India: value of the rupee, 2013 to Nov 2026 | IndiCharts")
    assert text.h1("state", pages["27"][1]) == "GDP of Maharashtra"


def test_breadcrumbs_and_jsonld(inp, pages):
    assert text.breadcrumbs("GDP of Goa", "/economy/gsdp/goa/") == [
        {"name": "Home", "path": "/"}, {"name": "GDP of Goa", "path": "/economy/gsdp/goa/"}]
    for kind, f in pages.values():
        j = text.jsonld(kind, f, "https://media.indicharts.com/csv/x.12345678.csv",
                        "https://media.indicharts.com/cards/x.12345678.png", inp)
        ds, bc = j["@graph"]
        assert ds["@type"] == "Dataset" and "license" not in ds
        for k in ("name", "description", "creator", "temporalCoverage", "spatialCoverage", "isAccessibleForFree",
                  "creditText", "dateModified", "url"):
            assert ds[k], k
        assert ds["distribution"] == {"@type": "DataDownload", "encodingFormat": "text/csv",
                                      "contentUrl": "https://media.indicharts.com/csv/x.12345678.csv"}
        assert ds["url"] == "https://indicharts.com" + f["path"]
        assert ds["dateModified"] == L.last_updated(inp, f["obs"]).isoformat()
        assert bc["@type"] == "BreadcrumbList" and len(bc["itemListElement"]) == 2
        assert bc["itemListElement"][1]["item"] == ds["url"]
        assert "FAQPage" not in str(j)
    j = text.jsonld("state", pages["27"][1], "c", "i", inp)["@graph"][0]
    assert j["temporalCoverage"] == "2011-04/2026-03" and j["spatialCoverage"]["name"] == "Maharashtra, India"
    assert [c["name"] for c in j["creator"]] == ["Ministry of Statistics and Programme Implementation (MoSPI)",
                                                 "Reserve Bank of India"]
    assert text.jsonld("calc", pages["calc"][1], "c", "i", inp)["@graph"][0]["temporalCoverage"] == "2013-01/2026-11"
    assert text.jsonld("ranking", pages["poorest"][1], "c", "i", inp)["@graph"][0]["temporalCoverage"] == "2019/2025-03"


def test_method_rows(inp, pages):
    rows = dict(text.method_rows("state", pages["27"][1], inp))
    assert list(rows) == ["Coverage", "Base year", "Prices", "Growth", "Ranks", "Sources"]
    assert f"Base year: {rows['Base year']}" == "Base year: 2011-12."
    assert f"Growth: {rows['Growth']}" == "Growth: computed from GSDP at 2011-12 prices."
    assert f"Ranks: {rows['Ranks']}" == "Ranks: 2024-25, the latest year with a figure for every state and UT ranked."
    assert rows["Sources"] == "MoSPI; RBI (Assam and Haryana)."
    assert dict(text.method_rows("state", pages["18"][1], inp))["Sources"] == (
        "RBI; MoSPI (other states and UTs).")
    for kind, f in pages.values():
        for label, value in text.method_rows(kind, f, inp):
            assert label and value.endswith(".") and not text.banned_phrases(value)


def test_citation_and_captions(inp, pages):
    assert text.citation("GDP of Goa", "/economy/gsdp/goa/", 2026, date(2026, 12, 21), "MoSPI; RBI") == (
        "IndiCharts (2026). GDP of Goa. https://indicharts.com/economy/gsdp/goa/ (accessed 21 December 2026). "
        "Data: MoSPI; RBI.")
    assert text.caption("2024-25", "MoSPI") == "Data: 2024-25. Source: MoSPI."
    assert text.caption("2024-25", "MoSPI; RBI", boundaries=True) == (
        "Data: 2024-25. Source: MoSPI; RBI. Boundaries: Survey of India.")
    assert text.publishers(pages["poorest"][1], inp) == "MoSPI; RBI; NITI Aayog"
    c = text.captions("state", pages["27"][1], inp)
    assert c["trend"] == "Data: 2011-12 to 2025-26. Source: MoSPI."
    assert c["map"] == "Data: 2024-25. Source: MoSPI; RBI. Boundaries: Survey of India."
    assert text.captions("state", pages["18"][1], inp)["trend"] == "Data: 2011-12 to 2024-25. Source: RBI."
    cr = text.captions("ranking", pages["poorest"][1], inp)
    assert cr["bars:m"] == "Data: 2019-21. Source: NITI Aayog." and set(cr) >= {"map:p", "map:m", "bars:p", "table"}
    assert text.captions("calc", pages["calc"][1], inp)["chart"] == "Data: 2013 to 2025. Source: MoSPI."
    assert text.MAP_SHARE_TARGET == "/economy/richest-state/"


def test_banned_phrases():
    assert text.banned_phrases("This is just a test.") == ["just"]
    assert text.banned_phrases("We found it. Your call?") == ["we", "?"]
    assert text.banned_phrases("Justice and ours.") == []


# --- page texts (Ruling P26): headings, ledes, captions and share titles, in the prototype's wording --------------

def _texts(inp, pages, key):
    kind, f = pages[key]
    return text.texts_for(kind, f, inp)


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
    assert t["rank_all"] == {"text": "All 32 ranked", "href": "/economy/richest-state/"}
    assert t["bars_aria"] == "Top 10 states and UTs by GSDP, 2024-25, ₹ lakh crore"
    assert t["map_aria"] == ("Map of India by state and UT, shaded by GSDP in 2024-25, darker is larger. "
                             "Maharashtra is shown in red. Hatched: no figure.")
    assert t["legend"]["h"] == "GSDP, 2024-25, ₹ lakh crore" and t["legend"]["nd"] == "No data"
    # 32 ranked units now (Assam and Haryana from RBI), so the shades differ from the 30-unit prototype
    assert t["legend"]["items"] == ["₹0.1–0.6", "₹0.7–3.5", "₹5.2–12.1", "₹12.1–17.0", "₹18.1–46.2"]
    assert t["table_h2"] == "Maharashtra GSDP by year"
    assert t["table_caption"] == (
        "Maharashtra GSDP by year. Small figure under the 2011-12 prices value: real growth on the previous year. "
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
    assert s["map"]["link"] == s["rank"]["link"] == "https://indicharts.com/economy/richest-state/"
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
        {"name": inp.names[below], "path": f"/economy/gsdp/{text.slugs.slug(below)}/",
         "label": f"GDP of {inp.names[below]}"},
        {"name": "Richest state in India", "path": "/economy/richest-state/", "label": "Richest state in India"},
        {"name": "Poorest state in India", "path": "/economy/poorest-state/", "label": "Poorest state in India"},
        {"name": "Inflation calculator", "path": "/tools/inflation-calculator/", "label": "Inflation calculator"}]


def test_state_texts_outside_top_ten(inp):
    """A state below 10th: the rank heading names its place, and no line claims the bars are the ten largest."""
    f = gsdp.state_facts(inp, "30")   # Goa
    t = text.texts_for("state", f, inp)
    v = f["values"]
    assert t["rank_h2"] == f"Goa ranks {v['rank']} of 32 by GSDP"
    assert t["rank_lede"] == "GSDP at current prices, ₹ lakh crore, 2024-25."
    assert t["bars_aria"] == "States and UTs by GSDP, 2024-25, ₹ lakh crore"
    assert t["share"]["rank"]["sub"] == "GSDP at current prices, ₹ lakh crore."
    assert [x["label"] for x in t["siblings"][:2]] == [f"GDP of {inp.names[g]}" for g in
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
    assert t["bars_h2"] == {"g": "Ten largest economies, 2024-25", "p": "Ten highest incomes per person, 2024-25"}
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
    assert t["siblings"][0] == {"name": "Maharashtra", "path": "/economy/gsdp/maharashtra/",
                                "label": "GDP of Maharashtra"}

    p = _texts(inp, pages, "poorest")
    assert p["bars_h2"] == {"p": "Ten lowest incomes per person, 2024-25", "m": "Ten highest poverty shares, 2019-21"}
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
    assert [x["path"] for x in t["siblings"]] == ["/economy/richest-state/", "/economy/poorest-state/"]


def test_texts_are_deterministic_and_clean(inp, pages):
    for key, (kind, f) in pages.items():
        a, b = text.texts_for(kind, f, inp), text.texts_for(kind, f, inp)
        assert a == b, key
        flat = repr(a)
        assert "provisional" not in flat.lower() and "advance estimate" not in flat.lower()
