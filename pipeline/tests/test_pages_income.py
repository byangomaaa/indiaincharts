"""Income pages: neighbours against the map, facts for all 32 units, and the release switch."""
import json
import math
import re
from itertools import combinations

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.pages import build, gate, gsdp, income, neighbours, slugs
from indicharts_pipeline.pages import load as L

GEO = DATA / "geo" / "india-states.json"


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


@pytest.fixture(scope="module")
def pages(inp):
    """All 32 pages, built and checked as if released."""
    mp = build._Map(GEO, FROZEN / "geography.csv", inp)
    return {g: build._page("income", income.state_facts(inp, g), inp, mp) for g in sorted(gsdp.ranked_units(inp))}


def _points(d: str) -> list[tuple[float, float]]:
    out, x, y, start = [], 0.0, 0.0, (0.0, 0.0)
    for c, args in re.findall(r"([MmLlZz])([^MmLlZz]*)", d):
        if c in "Zz":
            x, y = start
            continue
        n = [float(t) for t in re.findall(r"-?\d*\.?\d+", args)]
        for i in range(0, len(n) - 1, 2):
            x, y = (x + n[i], y + n[i + 1]) if c.islower() else (n[i], n[i + 1])
            if c in "Mm" and i == 0:
                start = (x, y)
            out.append((x, y))
    return out


def test_neighbours_match_the_map(pages):
    pts = {u["geo"]: _points(u["d"]) for u in pages["10"]["map"]["units"]}
    touch = {frozenset((a, b)) for (a, pa), (b, pb) in combinations(pts.items(), 2)
             if any(math.dist(p, q) < 2 for p in pa for q in pb)}
    # Haryana and Uttarakhand come within the map's tolerance at the corner of Uttar Pradesh and Himachal Pradesh
    assert touch - neighbours.PAIRS == {frozenset(("5", "6"))}
    assert neighbours.PAIRS - touch == neighbours.BY_HAND


def test_bihar(inp, pages):
    f, s = pages["10"], inp.nas["pcnsdp_current"]
    assert f["page_id"] == "per-capita-income-bihar" and f["path"] == "/economy/per-capita-income/bihar/"
    assert f["h1"] == "Per capita income of Bihar"
    assert f["title"] == "Per capita income of Bihar 2025-26: ₹76,300 | IndiCharts"
    assert f["answer"]["text"] == ("Bihar's per capita income was **₹76,300** in 2025-26 at current prices. "
                                   "In 2024-25 it ranked 32nd of 32 states and UTs.")
    assert f["stand"][1]["figure"] == "₹6,358"                                    # 76,300 / 12
    assert {b["name"] for b in f["rank_bars"]} == {"Sikkim (highest)", "West Bengal", "Uttar Pradesh", "Jharkhand",
                                                    "Bihar"}
    assert [b["value"] for b in f["rank_bars"]] == sorted((b["value"] for b in f["rank_bars"]), reverse=True)
    assert f["rank_bars"][0]["value"] == max(o["2024-25"].value for o in s.values() if "2024-25" in o)
    assert f["texts"]["rank_h2"] == "Bihar has a lower income per person than all its neighbours"
    assert f["stand"][3]["link"] == {"text": "GDP of Bihar", "path": "/economy/gsdp/bihar/"}
    assert f["table"][0]["year"] == "2025-26" and f["table"][0]["rank"] == "—"     # 15 of 32 have the year
    assert f["table"][1]["rank"] == "32"


def test_all_32_pass_the_gate_with_summaries_of_their_own(pages, inp):
    assert len(pages) == 32
    problems = [x for p in pages.values() for x in gate.check_page(p, "income")]
    gdp = [{**gsdp.state_facts(inp, g), "kind": "state"} for g in pages]
    assert problems + gate.check_site([*pages.values(), *gdp]) == []


def test_ranks_and_growth_recomputed(inp, pages):
    cur, con = inp.nas["pcnsdp_current"], inp.nas["pcnsdp_constant"]
    for g, f in pages.items():
        years = sorted(cur[g])
        for r in f["table"]:
            y = r["year"]
            if all(y in s for s in cur.values() if s):
                want = str(1 + sum(1 for s in cur.values() if s and s[y].value > cur[g][y].value))
                assert r["rank"] == want, (f["name"], y)
            else:
                assert r["rank"] == "—"
            if y != years[0]:
                before = years[years.index(y) - 1]
                growth = (con[g][y].value / con[g][before].value - 1) * 100
                assert abs(float(r["growth"].replace("\u2212", "-").rstrip("%")) - growth) < 0.051


def test_compared_with(pages, inp):
    for g, f in pages.items():
        geos = {b["geo"] for b in f["rank_bars"]}
        top = f["rank_bars"][0]["geo"]
        assert f["rank_bars"][0]["rank"] == 1 and g in geos and sum(b["is_self"] for b in f["rank_bars"]) == 1
        have = {n for n in neighbours.of(g) if inp.nas["pcnsdp_current"].get(n)}
        assert geos - {g, top} == have - {top} if have else len(geos) >= 4, f["name"]
        assert 2 <= len(f["card"]["bars"]) <= 3
        cur = {u: s["2024-25"].value for u, s in inp.nas["pcnsdp_current"].items() if s}
        lower, h2 = sum(cur[u] < cur[g] for u in have), f["texts"]["rank_h2"]
        if len(have) > 1 and 0 < lower < len(have):
            assert f"higher income per person than {lower} of its {len(have)} neighbours" in h2
        elif have:
            assert f"has a {'higher' if lower else 'lower'} income per person than" in h2
    assert "no figure" in pages["18"]["texts"]["rank_lede"]   # Assam: Nagaland
    assert "next to it in rank" in pages["35"]["texts"]["rank_lede"]


def test_words(pages):
    assert "was 1.01 times Goa's" in pages["30"]["summary"][-1]
    for f in pages.values():
        body = json.dumps({k: f[k] for k in ("answer", "summary", "stand", "texts", "card", "related")}, ensure_ascii=False)
        assert not re.search(r"\bnan\b|None|grew −|rose −|\bofficial\b|[Mm]edian", body), f["name"]
        assert "not a salary" in f["stand"][1]["sub"]


def test_only_released_pages_are_written(tmp_path):
    ids = build.write_all(FROZEN, GEO, tmp_path / "f")
    assert [i for i in ids if i.startswith("per-capita-income-")] == \
        [f"per-capita-income-{slugs.slug(g)}" for g in income.RELEASED]


def test_the_two_bihar_pages_link_to_each_other(tmp_path):
    out = tmp_path / "f"
    build.write_all(FROZEN, GEO, out)
    read = lambda i: json.loads((out / f"{i}.json").read_text(encoding="utf-8"))
    gdp, inc = read("gsdp-bihar"), read("per-capita-income-bihar")
    assert gdp["stand"][2]["link"] == {"text": "Per capita income of Bihar", "path": inc["path"]}
    assert inc["stand"][3]["link"]["path"] == gdp["path"]
    # the map, the bars and the list of states lead to income pages only, never to GDP pages
    for rows, n in ((inc["map"]["units"], 31), (inc["rank_bars"], 4), (inc["texts"]["all_states"]["items"], 31)):
        paths = [r["path"] for r in rows if r.get("path")]
        assert len(paths) == n and all(p.startswith("/economy/per-capita-income/") for p in paths)
    assert inc["texts"]["all_states"]["h2"] == "Per capita income of 32 states and union territories"
    assert inc["texts"]["map_hint"] == "Select a state to open its page."
    assert inc["path"] in [s["path"] for s in gdp["texts"]["siblings"]]
    assert gdp["path"] in [s["path"] for s in inc["texts"]["siblings"]]


def test_a_state_not_released_has_no_link(inp, monkeypatch):
    monkeypatch.setattr(income, "RELEASED", income.BATCH_1)
    p = build._page("income", income.state_facts(inp, "10"), inp, build._Map(GEO, FROZEN / "geography.csv", inp))
    assert {u["path"] for u in p["map"]["units"] if u["path"]} == {income.page_path(inp, g) for g in income.BATCH_1[1:]}
    assert next(b for b in p["rank_bars"] if b["name"] == "Jharkhand")["path"] is None
    assert p["texts"]["map_hint"] == "Select a state to see its figure."
    assert p["texts"]["all_states"]["h2"].startswith("GDP of ")
    goa = build._page("state", gsdp.state_facts(inp, "30"), inp, build._Map(GEO, FROZEN / "geography.csv", inp))
    assert "/economy/per-capita-income/" not in json.dumps([goa["stand"], goa["texts"]])


def test_batches_cover_every_ranked_state_once(inp):
    assert len(income.BATCH_1) == len(income.BATCH_2) == 16
    assert sorted(income.RELEASED) == sorted(gsdp.ranked_units(inp))
