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
        assert ds["@type"] == "Dataset"
        # Our terms, never a bare CC BY address: CC BY 4.0 covers the charts and text, not the source's figures.
        assert ds["license"] == {
            "@type": "CreativeWork", "url": "https://indicharts.com/terms/",
            "name": "IndiCharts terms: charts and text CC BY 4.0; data under the terms of its source"}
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
    assert list(rows) == ["Coverage", "Base year", "Prices", "Growth", "Ranks", "Sources", "Next update"]
    assert f"Base year: {rows['Base year']}" == "Base year: 2011-12."
    assert f"Growth: {rows['Growth']}" == "Growth: Computed from GSDP at 2011-12 prices."
    assert f"Ranks: {rows['Ranks']}" == "Ranks: 2024-25, the latest year with a figure for every state and UT ranked."
    assert rows["Sources"] == "MoSPI; RBI (Assam and Haryana)."
    assert dict(text.method_rows("state", pages["18"][1], inp))["Sources"] == (
        "RBI; MoSPI (other states and UTs).")
    for kind, f in pages.values():
        for label, value in text.method_rows(kind, f, inp):
            assert label and value.endswith(".") and not text.banned_phrases(value)
            assert value[0].isupper() or value[0].isdigit(), (kind, label, value)


def test_citation_and_captions(inp, pages):
    assert text.citation("GDP of Goa", "/economy/gsdp/goa/", 2026, date(2026, 12, 21), "MoSPI; RBI") == (
        "IndiCharts (2026). GDP of Goa. https://indicharts.com/economy/gsdp/goa/ (updated 21 December 2026). "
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
    assert text.STATEWISE == {"g": "/economy/gsdp/ranking/", "p": "/economy/per-capita-income/ranking/"}


def test_banned_phrases():
    assert text.banned_phrases("This is just a test.") == ["just"]
    assert text.banned_phrases("We found it. Your call?") == ["we", "?"]
    assert text.banned_phrases("Justice and ours.") == []



def test_next_update_row(inp, pages):
    """Owner review item 12: the waiting row of release_calendar.csv for the page's source dataset; "(expected)" when
    the date is estimated; no row or no date gives "No fixed date." (never an inferred date)."""
    nxt = lambda k: dict(text.method_rows(*pages[k], inp))["Next update"]
    assert nxt("27") == "No fixed date."                       # MoSPI state series: no calendar row
    assert nxt("18") == "30 November 2027 (expected)."         # Assam's own series is RBI
    assert nxt("calc") == "12 January 2027 (expected)."        # the linked CPI follows each 2024=100 month
    assert nxt("richest") == "MoSPI: no fixed date; RBI: 30 November 2027 (expected)."
    assert nxt("poorest") == "MoSPI: no fixed date; RBI: 30 November 2027 (expected); NITI Aayog: no fixed date."
    for kind, f in pages.values():
        assert list(dict(text.method_rows(kind, f, inp)))[-1] == "Next update"


def test_next_update_without_estimate(tmp_path):
    shutil.copytree(FROZEN, tmp_path / "data", ignore=shutil.ignore_patterns("raw"))
    p = tmp_path / "data" / "release_calendar.csv"
    p.write_text(p.read_text().replace("2027-11-30,estimated", "2027-11-30,announced"))
    i = L.load(tmp_path / "data")
    assert dict(text.method_rows("state", gsdp.state_facts(i, "18"), i))["Next update"] == "30 November 2027."


def test_calc_card_caption_is_the_chart_period(inp, pages):
    """The card's claim, figure and chart all run from the first year to the last full year: one caption period."""
    c = text.captions("calc", pages["calc"][1], inp)
    assert c["card"] == c["chart"] == "Data: 2013 to 2025. Source: MoSPI."
