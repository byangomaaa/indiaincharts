"""The facts command: one checked JSON per page, plus site.json, cpi.json and text-standard.json."""
import json
import subprocess
from datetime import date
from pathlib import Path

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.pages import build, calc, fmt, gsdp, slugs, text
from indicharts_pipeline.pages import load as L

GEO = DATA / "geo" / "india-states.json"
PIPELINE = Path(__file__).resolve().parents[1]
RICH, POOR, CALC = f"/economy/{slugs.RICHEST}/", f"/economy/{slugs.POOREST}/", f"/tools/{slugs.CALC}/"
COMMON = ("schema", "kind", "page_id", "path", "title", "meta", "crumbs", "last_updated", "jsonld", "csv", "sources",
          "method", "citation", "captions", "notes", "card")
KIND_KEYS = {
    "state": ("answer", "stand", "trend", "rank_bars", "table", "summary", "map", "related", "neighbours"),
    "ranking": ("answer", "measures", "two_measures", "bars", "table", "summary", "map", "links"),
    "calc": ("default", "months", "chart", "table"),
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


def test_writes_35_pages_and_site(written):
    out, ids = written
    assert {"gsdp-maharashtra", "richest-state", "poorest-state", "inflation-calculator"} <= set(ids)
    assert len(ids) == len(set(ids)) == 35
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
    assert kinds == {"state": 32, "ranking": 2, "calc": 1}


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
                      "figure": "₹46.22 lakh crore", "year": "2024-25", "path": RICH}
    assert (a["p"]["figure"], a["p"]["year"], a["p"]["path"]) == (rich["two_measures"][1]["figure"], "2024-25", RICH)
    assert (a["m"]["name"], a["m"]["figure"], a["m"]["year"], a["m"]["path"]) == ("Bihar", "33.76%", "2019-21", POOR)
    assert poor["two_measures"][1]["figure"] == "33.76%"
    assert site["corrections"] == inp.corrections


def test_assam_page(inp, written):
    f = _page(written, "gsdp-assam")
    assert f["sources"][0].startswith("Source: RBI, Handbook of Statistics on Indian States 2025-26 (table")
    assert "published 30 November 2026; compiled from National Statistics Office, MoSPI." in f["sources"][0]
    assert f["notes"] == ["The source has no 2025-26 figure for Assam."]
    lu = f["last_updated"]
    assert f["citation"].endswith(f"(accessed {fmt.date_long(date.fromisoformat(lu))}). Data: RBI; MoSPI.")
    assert f["csv"]["header"][-2:] == ["source", "page"]
    assert all(r[-1] == "https://indicharts.com/economy/gsdp/assam/" for r in f["csv"]["rows"])
    assert f["crumbs"] == [{"name": "Home", "path": "/"}, {"name": "GDP of Assam", "path": "/economy/gsdp/assam/"}]
    assert f["h1"] == "GDP of Assam"
    assert f["jsonld"]["@graph"][0]["dateModified"] == lu


def test_state_map(inp, written):
    f = _page(written, "gsdp-maharashtra")
    m = f["map"]
    assert [x["key"] for x in m["layers"]] == ["g"]
    assert [u["geo"] for u in m["units"] if u["mine"]] == ["27"]
    assert len(m["units"]) == 36 and len(m["disputed"]) == 4
    tips = {u["geo"]: u["tips"]["g"] for u in m["units"]}
    assert tips["27"] == "Maharashtra: ₹46.22 lakh crore (2024-25), rank 1"
    order = gsdp.ranking(inp, "gsdp_current", "2024-25")
    r, val = next((i, v) for i, (g, v) in enumerate(order, 1) if g == "18")
    assert tips["18"] == f"Assam: ₹{fmt.lakh_crore(val)} lakh crore (2024-25), rank {r}"
    assert tips["37"] == "Ladakh: no figure for 2024-25"
    labels = m["layers"][0]["labels"]
    assert labels["27"]["text"] == "46.2" and f["values"]["map:g:27:label"] == "46.2"
    assert all("tips" not in x for x in m["layers"])
    assert _page(written, "gsdp-goa")["map"]["layers"] == m["layers"]


def test_ranking_maps(written):
    rich, poor = _page(written, slugs.RICHEST)["map"], _page(written, slugs.POOREST)["map"]
    assert [x["key"] for x in rich["layers"]] == ["g", "p"]
    assert [x["key"] for x in poor["layers"]] == ["p", "m"]
    assert poor["layers"][0]["lead"] == "10" and rich["layers"][1]["lead"] == "11"   # Bihar lowest, Sikkim highest
    assert not any(u["mine"] for u in rich["units"])
    sikkim = next(u for u in rich["units"] if u["geo"] == "11")
    assert sikkim["tips"]["p"] == "Sikkim: ₹6,46,183 (2024-25), rank 1 of 32"
    bihar = next(u for u in poor["units"] if u["geo"] == "10")
    assert bihar["tips"] == {"p": "Bihar: ₹69,211 (2024-25), rank 32 of 32",
                             "m": "Bihar: 33.76% (2019-21), rank 1 of 36"}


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
    assert e.value.problems == ["x"] * 35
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
    assert r.stdout.strip() == f"facts: wrote 35 pages to {out}"
