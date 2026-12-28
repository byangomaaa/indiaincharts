"""State governments' own GSDP on the 2022-23 base: loaded apart from the 2011-12 series, shown apart from the ranks."""
import hashlib
import shutil
from datetime import UTC, datetime

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.geo import Geo
from indicharts_pipeline.manual import load, states
from indicharts_pipeline.manual.common import ManualError
from indicharts_pipeline.pages import gate, gsdp, text, texts
from indicharts_pipeline.pages import load as L
from indicharts_pipeline.store import Store

HEAD = "state_as_printed,year,status,gsdp_current,gsdp_constant,per_capita_income,growth_constant_printed,pdf_page\n"
ROWS = ("Tripura,2022-23,,65573.48,65573.48,141917,,2\n"
        "Tripura,2023-24,second-revised,74217.22,69109.28,159100,5.39,2\n")
NOW = datetime(2026, 12, 28, 12, tzinfo=UTC)


def folder(tmp_path, rows=ROWS):
    d = tmp_path / "states"
    d.mkdir()
    (d / "x.csv").write_text(HEAD + rows, encoding="utf-8")
    sha = hashlib.sha256((d / "x.csv").read_bytes()).hexdigest()
    (d / "x.csv.meta.yml").write_text(
        f"dataset: state-accounts-tripura\npublished_or_updated: 2026-10-16\nsha256: {sha}\npdf_sha256: abc\n")
    return d


def geo():
    return Geo(Store(DATA).table("geography.csv"))


def test_values_keep_their_status_and_page(tmp_path):
    (one,) = states.load_all(folder(tmp_path), geo())
    ds, values, info = one
    assert ds == "state-accounts-tripura" and info["published"] == "2026-10-16"
    v = values[("gsdp_current_2022_23", "16", "2023-24")]
    assert (v.value, v.flags, v.ref) == ("74217.22", "second-revised", "p2")


def test_growth_must_match_the_growth_printed_in_the_document(tmp_path):
    with pytest.raises(ManualError, match="growth"):
        states.load_all(folder(tmp_path, ROWS.replace("69109.28", "69901.28")), geo())


def test_unknown_status_fails(tmp_path):
    with pytest.raises(ManualError, match="status"):
        states.load_all(folder(tmp_path, ROWS.replace("second-revised", "guess")), geo())


def test_load_writes_one_release_per_state_and_nothing_the_second_time(tmp_path):
    root = tmp_path / "data"
    shutil.copytree(FROZEN, root)
    store, d = Store(root), folder(tmp_path)
    before = (root / "release_calendar.csv").read_bytes()
    assert "6 change(s)" in load.run("states", store, geo(), d, NOW)
    assert store.releases()[-1]["dataset_id"] == "state-accounts-tripura"
    assert load.run("states", store, geo(), d, NOW) == "state-accounts-tripura: no change"
    assert (root / "release_calendar.csv").read_bytes() == before


@pytest.fixture(scope="module")
def inp():
    return L.load(DATA)


def test_new_base_values_never_enter_the_2011_12_series(inp):
    assert set(inp.nas) == set(L.NAS_INDICATORS)
    used = {o.dataset for ind in inp.nas.values() for s in ind.values() for o in s.values()}
    assert used <= set(L.NAS_DATASETS)


def section(inp, g):
    f = gsdp.state_facts(inp, g)
    return f, texts.new_base_texts(f, inp)


def test_maharashtra_section_shows_both_bases_and_its_source(inp):
    f, s = section(inp, "27")
    assert s["h2"] == "Maharashtra GDP on the new base year, 2022-23"
    assert s["rows"][0] == {"year": "2025-26", "status": "provisional", "cells": ["50.64", "51.01", "3,41,314"]}
    assert "7.2%" in s["lede"] and "30 November 2026" in s["source"]
    assert f["datasets"] == {"mospi-nas-state", "rbi-handbook-states"}   # the ranks' sources are unchanged


def test_tripura_section_has_a_dash_where_the_old_series_stops(inp):
    _, s = section(inp, "16")
    assert s["rows"][0] == {"year": "2025-26", "status": "advance", "cells": ["0.91", "—", "1,98,668"]}
    assert "2024-25" in s["lede"]


def test_other_states_have_no_section(inp):
    f = gsdp.state_facts(inp, "28")
    assert texts.new_base_texts(f, inp) is None
    assert [r["href"] for r in f["related"]][-1] == text.BASE_YEAR


def test_ranks_answer_and_trend_do_not_change(inp):
    import dataclasses
    without = dataclasses.replace(inp, new_base={})
    for g in ("27", "16"):
        a, b = gsdp.state_facts(inp, g), gsdp.state_facts(without, g)
        for k in ("answer", "stand", "trend", "rank_bars", "table", "summary", "card"):
            assert a[k] == b[k]


def test_the_gate_reads_the_section(inp):
    f, s = section(inp, "27")
    f["texts"] = {"new_base": {**s, "lede": s["lede"] + " 99.99"}}
    f["notes"] = text.notes_for(None, {"notes": f["notes"]}, inp)
    assert any("99.99" in p for p in gate.check_page(f, "state"))
