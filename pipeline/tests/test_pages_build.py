"""The facts command: one checked JSON per page, plus site.json, cpi.json and text-standard.json."""
import json
import subprocess
from datetime import date
from pathlib import Path

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.pages import build, calc, fmt, gsdp, ranking, slugs, text, texts
from indicharts_pipeline.pages import load as L

GEO = DATA / "geo" / "india-states.json"
PIPELINE = Path(__file__).resolve().parents[1]
RICH, POOR, CALC = f"/economy/{slugs.RICHEST}/", f"/economy/{slugs.POOREST}/", f"/tools/{slugs.CALC}/"
COMMON = ("schema", "kind", "page_id", "path", "title", "meta", "crumbs", "last_updated", "jsonld", "csv", "sources",
          "method", "citation", "captions", "notes", "card")
KIND_KEYS = {
    "state": ("answer", "stand", "trend", "rank_bars", "table", "summary", "map", "related", "neighbours", "texts"),
    "income": ("answer", "stand", "trend", "rank_bars", "table", "summary", "map", "related", "texts"),
    "ranking": ("answer", "measures", "two_measures", "bars", "table", "summary", "map", "links", "texts"),
    "statewise": ("answer", "stand", "bars", "table", "years", "summary", "map", "related", "texts"),
    "calc": ("default", "months", "chart", "table", "texts"),
}


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


@pytest.fixture(scope="module")
def written(tmp_path_factory):
    out = tmp_path_factory.mktemp("facts")
    return out, build.write_all(FROZEN, GEO, out)


def _read(out: Path, name: str):
    return json.loads((out / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def site(written):
    return _read(written[0], "site.json")


def _page(written, page_id: str) -> dict:
    return _read(written[0], f"{page_id}.json")


def _entry(site: dict, page_id: str) -> dict:
    return next(p for p in site["pages"] if p["page_id"] == page_id)


def test_writes_69_pages_and_site(written):
    out, ids = written
    assert {"gsdp-maharashtra", "richest-state", "poorest-state", "inflation-calculator"} <= set(ids)
    assert len(ids) == len(set(ids)) == 69
    names = {p.name for p in out.iterdir()}
    assert names == {f"{i}.json" for i in ids} | {"site.json", "cpi.json", "text-standard.json"}
    for i in ids:
        assert _page(written, i)["schema"] == 1


def test_page_keys_per_kind(written):
    ids = written[1]
    kinds = {}
    for i in ids:
        f = _page(written, i)
        kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
        missing = [k for k in (*COMMON, *KIND_KEYS[f["kind"]]) if k not in f]
        assert not missing, (i, missing)
        assert f["page_id"] == i
        assert "obs" not in f and "datasets" not in f
        assert all("obs" not in m for m in f.get("measures", []))
    assert kinds == {"state": 32, "income": 32, "ranking": 2, "statewise": 2, "calc": 1}


def test_site_json(written, site):
    out, ids = written
    assert site["schema"] == 1
    assert [p["page_id"] for p in site["pages"]] == ids
    for p in site["pages"]:
        f = _page(written, p["page_id"])
        assert set(p) == {"page_id", "kind", "path", "title", "last_updated", "links"}
        assert (p["kind"], p["path"], p["title"], p["last_updated"]) == (f["kind"], f["path"], f["title"],
                                                                          f["last_updated"])
    assert _read(out, "text-standard.json") == {"banned": text.BANNED}


def test_neighbour_links_at_ends(inp, site):
    paths = {p["path"] for p in site["pages"]}
    order = [g for g, _ in gsdp.ranking(inp, "gsdp_current", gsdp.rank_year(inp, "gsdp_current",
                                                                           gsdp.ranked_units(inp)))]
    for g in (order[0], order[-1], "18", "6"):   # rank 1, last, Assam, Haryana
        e = _entry(site, slugs.page_id_state(g))
        assert e["links"] and all(link and link in paths and link != e["path"] for link in e["links"])
    top, last = _entry(site, slugs.page_id_state(order[0])), _entry(site, slugs.page_id_state(order[-1]))
    nb = lambda g: f"/economy/gsdp/{slugs.slug(g)}/"
    assert top["links"] == [nb(order[1]), RICH, POOR, CALC]
    assert last["links"] == [nb(order[-2]), RICH, POOR, CALC]
    mid = order.index("18")
    assert _entry(site, "gsdp-assam")["links"] == [nb(order[mid - 1]), nb(order[mid + 1]), RICH, POOR, CALC]


def test_neighbours_carry_name_and_path(inp, written):
    f = _page(written, "gsdp-maharashtra")
    assert f["neighbours"]["above"] is None
    below = f["neighbours"]["below"]
    assert below == {"geo": below["geo"], "name": inp.names[below["geo"]],
                     "path": f"/economy/gsdp/{slugs.slug(below['geo'])}/"}


def test_links_per_kind(written, site):
    paths = [p["path"] for p in site["pages"]]
    rich = _page(written, slugs.RICHEST)
    assert _entry(site, slugs.RICHEST)["links"] == [x["href"] for x in rich["links"]]
    assert all(h.startswith("/economy/gsdp/") for h in _entry(site, slugs.POOREST)["links"])
    assert _entry(site, slugs.CALC)["links"] == [RICH, POOR]
    assert site["home"]["links"] == paths
    for p in site["pages"]:
        assert set(p["links"]) <= set(paths)


def test_home(inp, written, site):
    home = site["home"]
    states = home["states"]
    assert len(states) == 32 and [s["name"] for s in states] == sorted(s["name"] for s in states)
    assert {"name": "Maharashtra", "path": "/economy/gsdp/maharashtra/"} in states
    rich, poor = _page(written, slugs.RICHEST), _page(written, slugs.POOREST)
    a = {x["key"]: x for x in home["answers"]}
    assert [x["key"] for x in home["answers"]] == ["g", "p", "m"]
    assert a["g"] == {"key": "g", "label": rich["two_measures"][0]["label"], "name": "Maharashtra",
                      "figure": "₹46.22 lakh crore", "year": "2024-25", "path": RICH,
                      "caption": "Data: 2024-25. Source: MoSPI."}
    assert (a["p"]["figure"], a["p"]["year"], a["p"]["path"]) == (rich["two_measures"][1]["figure"], "2024-25", RICH)
    assert (a["m"]["name"], a["m"]["figure"], a["m"]["year"], a["m"]["path"]) == ("Bihar", "33.76%", "2019-21", POOR)
    assert poor["two_measures"][1]["figure"] == "33.76%"
    assert [x["caption"] for x in home["answers"]] == [
        "Data: 2024-25. Source: MoSPI.", "Data: 2024-25. Source: MoSPI.", "Data: 2019-21. Source: NITI Aayog."]
    assert home["state_count"] == len(states) == 32
    assert site["corrections"] == inp.corrections


def test_assam_page(inp, written):
    f = _page(written, "gsdp-assam")
    assert f["sources"][0].startswith("Source: RBI, Handbook of Statistics on Indian States 2025-26 (table")
    assert "published 30 November 2026; compiled from National Statistics Office, MoSPI." in f["sources"][0]
    assert f["notes"] == ["The source has no 2025-26 figure for Assam."]
    lu = f["last_updated"]
    assert f["citation"].endswith(f"(updated {fmt.date_long(date.fromisoformat(lu))}). Data: RBI; MoSPI.")
    assert f["csv"]["header"][-2:] == ["source", "page"]
    assert all(r[-1] == "https://indicharts.com/economy/gsdp/assam/" for r in f["csv"]["rows"])
    assert f["crumbs"] == [{"name": "Home", "path": "/"}, {"name": "GDP of Assam", "path": "/economy/gsdp/assam/"}]
    assert f["h1"] == "GDP of Assam"
    assert f["jsonld"]["@graph"][0]["dateModified"] == lu


def test_state_map(inp, written):
    """One layer, the page's own unit marked, one title per unit in the approved wording (common.py india_map)."""
    f = _page(written, "gsdp-maharashtra")
    m = f["map"]
    assert [x["key"] for x in m["layers"]] == ["g"]
    assert [u["geo"] for u in m["units"] if u["mine"]] == ["27"]
    assert len(m["units"]) == 36 and len(m["disputed"]) == 4
    titles = {u["geo"]: u["title"] for u in m["units"]}
    assert titles["27"] == "Maharashtra: ₹46.22 lakh crore, rank 1 (2024-25)"
    order = gsdp.ranking(inp, "gsdp_current", "2024-25")
    r, val = next((i, v) for i, (g, v) in enumerate(order, 1) if g == "18")
    assert titles["18"] == f"Assam: ₹{fmt.lakh_crore(val)} lakh crore, rank {r} (2024-25)"
    assert titles["37"] == "Ladakh: no figure for 2024-25"
    assert all("tips" not in u for u in m["units"]) and all("tips" not in x for x in m["layers"])
    labels = m["layers"][0]["labels"]
    assert labels["27"]["text"] == "46.2" and f["values"]["map:g:27:label"] == "46.2"
    assert _page(written, "gsdp-goa")["map"]["layers"] == m["layers"]


def test_ranking_maps(written):
    """One combined title per unit across the page's measures (common.py measure_map)."""
    rich, poor = _page(written, slugs.RICHEST)["map"], _page(written, slugs.POOREST)["map"]
    assert [x["key"] for x in rich["layers"]] == ["g", "p"]
    assert [x["key"] for x in poor["layers"]] == ["p", "m"]
    assert poor["layers"][0]["lead"] == "10" and rich["layers"][1]["lead"] == "11"   # Bihar lowest, Sikkim highest
    assert not any(u["mine"] for u in rich["units"])
    t = lambda mp, g: next(u["title"] for u in mp["units"] if u["geo"] == g)
    assert t(rich, "27") == "Maharashtra. Total GDP: ₹46.22 lakh crore (2024-25); Income per person: ₹" + t(
        rich, "27").split("Income per person: ₹")[1]
    assert t(rich, "11").endswith("; Income per person: ₹6,46,183 (2024-25)")
    assert t(rich, "37") == "Ladakh. Total GDP: no figure; Income per person: no figure"
    assert t(poor, "10") == ("Bihar. Income per person: ₹69,211 (2024-25); "
                             "Share of people in multidimensional poverty: 33.76% (2019-21)")
    assert t(poor, "37").startswith("Ladakh. Income per person: no figure; Share of people in multidimensional "
                                    "poverty: ")
    assert all("tips" not in u for u in rich["units"])


def test_home_map(written, site):
    """The home map: outlines only, each state linked to its page; units with no page have no link."""
    hm, pages = site["home"]["map"], {p["path"] for p in site["pages"]}
    state_map = _page(written, "gsdp-goa")["map"]
    assert (hm["w"], hm["h"]) == (state_map["w"], state_map["h"])
    assert len(hm["units"]) == 36 and hm["disputed"] == state_map["disputed"] and len(hm["disputed"]) == 4
    assert all(set(u) == {"geo", "name", "d", "marker", "path", "shade"} for u in hm["units"])
    linked = {u["geo"]: u["path"] for u in hm["units"] if u["path"]}
    assert len(linked) == 32 and set(linked.values()) <= pages
    assert linked["27"] == "/economy/gsdp/maharashtra/"
    assert "layers" not in hm


def test_home_map_is_shaded_as_the_state_maps(written, site):
    """Owner review item 1: the home map shades every unit by GSDP in the rank year (the state maps' g0-g4 classes),
    with the state maps' legend and caption; no unit is the page's own (no red)."""
    home, goa = site["home"], _page(written, "gsdp-goa")
    shade = {u["geo"]: u["shade"] for u in home["map"]["units"]}
    assert shade == {u["geo"]: u["classes"]["g"] for u in goa["map"]["units"]}
    assert len(set(shade.values())) == 6 and sum(v == "gnd" for v in shade.values()) == 4
    assert home["legend"] == goa["texts"]["legend"]
    assert home["map_caption"] == goa["captions"]["map"] == "Data: 2024-25. Source: MoSPI; RBI. Boundaries: Survey of India."
    assert all("mine" not in u for u in home["map"]["units"])
    for e in (p for p in site["pages"] if p["kind"] == "state"):   # one shading on every state map
        f = _page(written, e["page_id"])
        assert {u["geo"]: u["classes"]["g"] for u in f["map"]["units"]} == shade and f["texts"]["legend"] == home["legend"]


def test_calculator_and_cpi(inp, written):
    f = _page(written, slugs.CALC)
    assert f["map"] is None and "index_json" not in f
    assert _read(written[0], "cpi.json") == calc.page_facts(inp)["index_json"]


def test_writing_twice_gives_identical_bytes(written, tmp_path):
    out = written[0]
    build.write_all(FROZEN, GEO, tmp_path)
    for p in out.iterdir():
        assert (tmp_path / p.name).read_bytes() == p.read_bytes(), p.name


def test_gate_failure_writes_nothing(monkeypatch, tmp_path):
    monkeypatch.setattr(build.gate, "check_page", lambda f, kind: ["x"])
    with pytest.raises(build.GateError) as e:
        build.write_all(FROZEN, GEO, tmp_path / "out")
    assert e.value.problems == ["x"] * 69
    assert not (tmp_path / "out").exists()
    tmp_path.joinpath("kept").mkdir()
    with pytest.raises(build.GateError):
        build.write_all(FROZEN, GEO, tmp_path / "kept")
    assert list((tmp_path / "kept").iterdir()) == []


def test_cli_facts(tmp_path):
    out = tmp_path / "facts"
    r = subprocess.run(["uv", "run", "indicharts-pipeline", "facts", "--out", str(out)], cwd=PIPELINE,
                       capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == f"facts: wrote 69 pages to {out}"


def test_stale_page_file_is_removed(tmp_path):
    out = tmp_path / "facts"
    out.mkdir()
    (out / "old-page.json").write_text("{}", encoding="utf-8")
    build.write_all(FROZEN, GEO, out)
    assert not (out / "old-page.json").exists()
    assert len(list(out.glob("*.json"))) == 72
    assert [p.name for p in tmp_path.iterdir()] == ["facts"]   # no temporary folder left behind


def test_check_site_failure_writes_nothing(monkeypatch, tmp_path):
    monkeypatch.setattr(build.gate, "check_site", lambda pages: ["dup"])
    with pytest.raises(build.GateError) as e:
        build.write_all(FROZEN, GEO, tmp_path / "out")
    assert e.value.problems == ["dup"]
    assert list(tmp_path.iterdir()) == []


def test_bad_link_writes_nothing(monkeypatch, tmp_path):
    monkeypatch.setattr(build, "_links", lambda p: [p["path"]])
    with pytest.raises(build.GateError) as e:
        build.write_all(FROZEN, GEO, tmp_path / "out")
    assert len(e.value.problems) == 69 and all("is not a page" in p for p in e.value.problems)
    assert list(tmp_path.iterdir()) == []


def test_altered_map_label_is_caught(monkeypatch, tmp_path):
    """Label and legend values come from the data, so a drawn label that differs from it fails the gate."""
    real = build.geo_map.measure_layer

    def altered(*a, **k):
        layer = real(*a, **k)
        if layer["key"] == "g":
            layer["labels"]["27"] = {**layer["labels"]["27"], "text": "99.9"}
            layer["legend"][0] = {**layer["legend"][0], "lo": "0.05"}
        return layer
    monkeypatch.setattr(build.geo_map, "measure_layer", altered)
    with pytest.raises(build.GateError) as e:
        build.write_all(FROZEN, GEO, tmp_path / "out")
    assert any("99.9" in p for p in e.value.problems) and any("0.05" in p for p in e.value.problems)
    assert list(tmp_path.iterdir()) == []


def test_layer_cache_keys_on_values(inp):
    """Two pages with different values for one measure get two layers, not an error."""
    mp = build._Map(GEO, FROZEN / "geography.csv", inp)
    a = dict(gsdp.ranking(inp, "gsdp_current", "2024-25"))
    b = dict(gsdp.ranking(inp, "gsdp_current", "2023-24"))
    la, lb = mp._layer("g", "max", a), mp._layer("g", "max", b)
    assert la is mp._layer("g", "max", dict(a)) and la is not lb


def test_texts_written_per_page(inp, written, site):
    """Every content page carries its texts; sibling links and share links point at pages of this release."""
    paths = {p["path"] for p in site["pages"]}
    mh = _page(written, "gsdp-maharashtra")
    assert mh["texts"] == json.loads(json.dumps(texts.texts_for("state", gsdp.state_facts(inp, "27"), inp)))
    legend = mh["map"]["layers"][0]["legend"]   # the drawn shades and the legend text agree (to one decimal) ...
    items = [i.removeprefix("₹").split("–") for i in mh["texts"]["legend"]["items"]]
    assert [[f"{float(x):.1f}" for x in i] for i in items] == [[b["lo"], b["hi"]] for b in legend]
    bounds = [x for i in items for x in i]      # ... and no two shades share a printed bound (2 dp where they would)
    assert all(bounds[k] != bounds[k + 1] for k in range(1, len(bounds) - 1, 2)), bounds
    assert mh["texts"]["updated_long"] == fmt.date_long(date.fromisoformat(mh["last_updated"]))
    for i in written[1]:
        t = _page(written, i)["texts"]
        assert t["siblings"] and all(x["path"] in paths for x in t["siblings"]), i
        for fig in t["share"].values():
            assert fig["link"].startswith("https://indicharts.com/")
            assert fig["link"].removeprefix("https://indicharts.com").split("#")[0] in paths, i


def test_ranking_legends_match_the_map_shades(written):
    """Each ranking legend range is the lowest and highest value of one drawn shade (map.layers[k].bins)."""
    for pid in (slugs.RICHEST, slugs.POOREST):
        p = _page(written, pid)
        measures = {m["key"]: m for m in p["measures"]}
        for layer in p["map"]["layers"]:
            m = measures[layer["key"]]
            shades: dict[int, list[float]] = {}
            for g, b in layer["bins"].items():
                shades.setdefault(b, []).append(m["values"][g])
            want = []
            for b in sorted(shades):
                lo, hi = ranking.bare(m, min(shades[b])), ranking.bare(m, max(shades[b]))
                want.append(lo if lo == hi else f"{lo}–{hi}")
            assert p["texts"]["legend"][layer["key"]]["items"] == want, (pid, layer["key"])


# --- internal links between pages (Task 19, owner decision 2026-12-23) -------------------------------------------

def _state_paths(site) -> dict[str, str]:
    return {p["path"]: p["page_id"] for p in site["pages"] if p["kind"] == "state"}


def test_unit_page_path(inp):
    assert gsdp.page_path(inp, "27") == "/economy/gsdp/maharashtra/"
    assert gsdp.page_path(inp, "37") is None   # Ladakh: no GSDP figure, no page


def test_bars_and_tables_link_each_state_with_a_page(inp, written, site):
    """Bar names (state and ranking pages) and ranking-table names carry the unit's GDP page; the page's own state and
    units without a page carry none."""
    paths = _state_paths(site)
    mh = _page(written, "gsdp-maharashtra")
    for b in mh["rank_bars"]:
        assert b["path"] == (None if b["is_self"] else gsdp.page_path(inp, b["geo"])), b
    assert [b["path"] for b in mh["rank_bars"] if not b["is_self"]] and all(
        b["path"] in paths for b in mh["rank_bars"] if b["path"])
    for pid in (slugs.RICHEST, slugs.POOREST):
        p = _page(written, pid)
        for rows in [*p["bars"].values(), p["table"]]:
            for r in rows:
                assert r["path"] == gsdp.page_path(inp, r["geo"]), (pid, r["geo"])
        assert {r["geo"] for r in p["table"] if r["path"] is None} == {"13", "31", "37", "38"}, pid
    assert _page(written, slugs.RICHEST)["csv"]["rows"][0][0] == "Maharashtra"   # CSV names stay plain


def test_maps_link_each_unit_with_a_page(inp, written):
    """Map units carry their GDP page; the own state on its own page and the 4 units without a page carry none."""
    for pid in ("gsdp-maharashtra", "gsdp-assam", slugs.RICHEST, slugs.POOREST):
        m = _page(written, pid)["map"]
        for u in m["units"]:
            assert u["path"] == (None if u["mine"] else gsdp.page_path(inp, u["geo"])), (pid, u["geo"])
        own = 0 if pid in (slugs.RICHEST, slugs.POOREST) else 1
        assert sum(u["path"] is not None for u in m["units"]) == 32 - own, pid


def test_all_states_block_on_every_content_page(inp, written, site):
    """Every content page lists the 32 state pages alphabetically; the page's own state has no address."""
    states = site["home"]["states"]
    for e in site["pages"]:
        p = _page(written, e["page_id"])
        a = p["texts"]["all_states"]
        inc = e["kind"] == "income" or p.get("measure") == "p"
        assert a["h2"] == f"{'Per capita income' if inc else 'GDP'} of {len(states)} states and union territories"
        assert p["values"]["all_states_n"] == str(len(states))
        assert [x["name"] for x in a["items"]] == [s["name"] for s in states]
        want = [s["path"].replace("/gsdp/", "/per-capita-income/") if inc else s["path"] for s in states]
        assert [x["path"] for x in a["items"]] == [None if w == p["path"] else w for w in want]
        assert ("map_hint" in p["texts"]) == (e["kind"] != "calc")
    assert _page(written, "gsdp-goa")["texts"]["map_hint"] == "Select a state to open its page."
    assert site["home"]["map_hint"] == "Select a state to open its page."


def test_every_new_link_must_be_a_page(monkeypatch, tmp_path):
    real = gsdp.page_path
    monkeypatch.setattr(gsdp, "page_path", lambda inp, g: real(inp, g) and real(inp, g).replace("gsdp", "gdp"))
    with pytest.raises(build.GateError) as e:
        build.write_all(FROZEN, GEO, tmp_path / "out")
    assert any("/economy/gdp/maharashtra/" in p and "is not a page" in p for p in e.value.problems)
    assert list(tmp_path.iterdir()) == []
