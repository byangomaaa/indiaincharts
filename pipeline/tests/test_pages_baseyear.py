""""GDP base year of India": the status of every state, and the same year on both bases."""
import dataclasses
import json

import pytest
from conftest import DATA

from indicharts_pipeline.pages import baseyear, build, gate, gsdp, text
from indicharts_pipeline.pages import load as L


@pytest.fixture(scope="module")
def inp():
    return L.load(DATA)


@pytest.fixture(scope="module")
def f(inp):
    return baseyear.page_facts(inp)


@pytest.fixture(scope="module")
def written(tmp_path_factory):
    out = tmp_path_factory.mktemp("facts")
    build.write_all(DATA, DATA / "geo" / "india-states.json", out)
    return out


def test_answer_and_status_of_all_36(f):
    assert f["answer"]["text"].startswith("The base year of India's GDP is **2022-23**. It replaced 2011-12 on 27 February 2026.")
    assert len(f["status"]) == 36 and [r["name"] for r in f["status"][:3]] == ["Maharashtra", "Tripura", "Andhra Pradesh"]
    assert f["status"][0]["note"] == "Press note, 30 November 2026" and f["status"][1]["note"] == "Letter, 16 October 2026"


def test_change_is_the_same_year_on_two_bases(f):
    got = {b["name"]: b["value_str"] for b in f["bars"]["change"]}
    assert got == {"Maharashtra 2022-23": "+5.6%", "Maharashtra 2023-24": "+3.2%", "Maharashtra 2024-25": "+1.1%",
                   "Maharashtra 2025-26": "−0.7%", "Tripura 2022-23": "−7.2%", "Tripura 2023-24": "−5.1%",
                   "Tripura 2024-25": "−6.9%"}   # Maharashtra's four as its own press note prints them (PDF page 16)
    assert f["table"][3] == {"label": "Maharashtra 2025-26", "cells": ["50,64,408", "51,00,597", "−0.7%"]}
    assert f["table"][-1] == {"label": "Tripura 2025-26", "cells": ["90,672", "—", "—"]}
    assert f["finding"] == "The new base raised Maharashtra’s GDP in 3 of 4 years and lowered Tripura’s GDP"


def test_published_must_match_the_loaded_documents(inp):
    rows = {**inp.base_status, "28": {**inp.base_status["28"], "status": "published"}}
    with pytest.raises(ValueError, match="published"):
        baseyear.page_facts(dataclasses.replace(inp, base_status=rows))


def test_a_missing_state_or_unknown_status_fails(inp):
    rows = dict(inp.base_status)
    rows.pop("10")
    with pytest.raises(ValueError, match="units differ"):
        baseyear.page_facts(dataclasses.replace(inp, base_status=rows))
    rows = {**inp.base_status, "10": {**inp.base_status["10"], "status": "maybe"}}
    with pytest.raises(ValueError, match="unknown status"):
        baseyear.page_facts(dataclasses.replace(inp, base_status=rows))


def test_more_than_two_states_give_a_range(inp):
    v = {}
    c = {"27": {"2024-25": 1.0}, "16": {"2024-25": -6.9}, "28": {"2024-25": 2.0}}
    assert baseyear._finding(c, inp, v) == "The new base changes state GDP by −6.9% to +2.0%"


def test_written_page(written):
    p = json.loads((written / "gdp-base-year.json").read_text(encoding="utf-8"))
    assert p["path"] == "/economy/gdp-base-year/" and p["h1"] == "GDP base year of India"
    assert len(p["title"].removesuffix(text.SUFFIX)) <= 60
    shades = {u["name"]: u["classes"]["g"] for u in p["map"]["units"]}
    assert shades["Maharashtra"] == shades["Tripura"] == "g4" and shades["Bihar"] == "gnd" and shades["Kerala"] == "g1"
    assert [s for s in p["sources"] if "Tripura" in s] == [
        "Source: Directorate of Economics and Statistics, Government of Tripura, letter, 16 October 2026 (2022-23 base)."]
    rows = p["csv"]["rows"]
    assert len(rows) == 8 + 34 and rows[0][:6] == ["Maharashtra", "Published on 2022-23", "2022-23", "3871715", "3665412", "5.6"]


def test_every_state_page_leads_here(written, inp):
    for g in gsdp.ranked_units(inp):
        p = json.loads((written / f"gsdp-{gsdp.slugs.slug(g)}.json").read_text(encoding="utf-8"))
        assert p["related"][-1]["href"] == "/economy/gdp-base-year/"


def test_a_related_link_to_a_page_that_is_not_built_is_found(written):
    p = json.loads((written / "gdp-base-year.json").read_text(encoding="utf-8"))
    p["related"][0]["href"] = "/economy/none/#x"
    assert "/economy/none/" in build._page_links(p)


def test_the_gate_reads_the_status_and_the_finding(written):
    p = json.loads((written / "gdp-base-year.json").read_text(encoding="utf-8"))
    p |= {"obs": [], "datasets": set()}
    assert gate.check_page(p, "baseyear") == []
    p["status"][5]["note"] = "about 77 pages"
    p["finding"] += " 88"
    assert sum("77" in x or "88" in x for x in gate.check_page(p, "baseyear")) == 2
