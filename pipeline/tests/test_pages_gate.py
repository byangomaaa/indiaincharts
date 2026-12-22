import copy

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.pages import calc, gate, gsdp, ranking, text
from indicharts_pipeline.pages import load as L


def build_pages(inp) -> list[dict]:
    """Every content page as the facts step will write it: facts plus kind and the fixed text."""
    pages = [("state", gsdp.state_facts(inp, g)) for g in sorted(gsdp.ranked_units(inp))]
    pages += [("ranking", ranking.page_facts(inp, k)) for k in ("richest", "poorest")]
    pages.append(("calc", calc.page_facts(inp)))
    out = []
    for kind, f in pages:
        out.append({**f, "kind": kind, "title": text.title(kind, f), "meta": text.meta_description(f["answer"]["text"]),
                    "sources": text.sources(f, inp), "method": text.method_rows(kind, f, inp),
                    "captions": text.captions(kind, f, inp),
                    "citation": text.citation(text.h1(kind, f), f["path"], 2026, L.last_updated(inp, f["obs"]),
                                              text.publishers(f, inp))})
    return out


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


@pytest.fixture(scope="module")
def mh(inp):
    return gsdp.state_facts(inp, "27")


def test_token_and_numbers_in():
    assert gate.numbers_in("**₹51.01 lakh crore** in 2025-26, 1st of 32, ₹2,45,000, −9.5%") == [
        "51.01", "2025-26", "1st", "32", "2,45,000", "9.5"]


def test_gate_catches_changed_number(mh):
    assert gate.check_page(mh, "state") == []
    bad = copy.deepcopy(mh)
    assert "51.01" in bad["summary"][0]
    bad["summary"][0] = bad["summary"][0].replace("51.01", "51.02")
    problems = gate.check_page(bad, "state")
    assert problems and all("51.02" in p for p in problems)


VISIBLE_CASES = [  # (kind, part, the dict that holds the string, its key)
    ("state", "table", lambda f: f["table"][0], "cur"),
    ("state", "stand", lambda f: f["stand"][0], "figure"),
    ("state", "rank_bars", lambda f: f["rank_bars"][0], "value_str"),
    ("state", "trend", lambda f: f["trend"]["labels"], "real"),
    ("state", "card", lambda f: f["card"], "figure"),
    ("state", "related", lambda f: f["related"][0], "q"),
    ("ranking", "bars", lambda f: f["bars"]["g"][0], "value_str"),
    ("ranking", "two_measures", lambda f: f["two_measures"][0], "figure"),
    ("ranking", "measures", lambda f: f["measures"][0], "label"),
    ("ranking", "table", lambda f: f["table"][0], "value_g"),
    ("ranking", "card", lambda f: f["card"]["bars"][1], "value_str"),
    ("calc", "default", lambda f: f["default"], "lead"),
    ("calc", "months", lambda f: f["months"][0], "label"),
    ("calc", "table", lambda f: f["table"][0], "value_str"),
    ("calc", "card", lambda f: f["card"], "title"),
]


@pytest.mark.parametrize(("kind", "where", "holder", "key"), VISIBLE_CASES,
                         ids=[f"{k}-{w}" for k, w, *_ in VISIBLE_CASES])
def test_gate_reads_every_visible_part(inp, mh, kind, where, holder, key):
    build = {"state": lambda: mh, "ranking": lambda: ranking.page_facts(inp, "richest"),
             "calc": lambda: calc.page_facts(inp)}
    f = build[kind]()
    assert gate.check_page(f, kind) == []
    bad = copy.deepcopy(f)
    target = holder(bad)
    target[key] = target[key] + " 777.77 just"
    problems = gate.check_page(bad, kind)
    assert any("777.77" in p for p in problems) and any("'just'" in p for p in problems)


def test_gate_reads_the_calculator_lead(inp):
    c = copy.deepcopy(calc.page_facts(inp))
    c["default"]["lead"] = "₹777 in 2013 just ="
    problems = gate.check_page(c, "calc")
    assert any("777" in p for p in problems) and any("'just'" in p for p in problems)


def test_gate_reads_map_tooltips(mh):
    f = {**copy.deepcopy(mh), "map": {"units": [{"geo": "27", "d": "M1 2L3 4Z", "tips": {"g": "Maharashtra: ₹9.99"}}]}}
    assert any("9.99" in p for p in gate.check_page(f, "state"))
    f["map"]["units"][0]["tips"]["g"] = f"Maharashtra: ₹{mh['values']['bar:27:lc']} lakh crore"
    assert gate.check_page(f, "state") == []


def test_gate_catches_banned_word(mh):
    bad = copy.deepcopy(mh)
    bad["summary"][1] = bad["summary"][1].rstrip(".") + " and it is just large."
    assert any("just" in p for p in gate.check_page(bad, "state"))
    q = copy.deepcopy(mh)
    q["summary"][1] += " Why?"
    assert any("?" in p for p in gate.check_page(q, "state"))
    assert "?" in mh["related"][0]["q"]  # questions in <summary> elements are allowed
    src = {**copy.deepcopy(mh), "sources": ["Source: we said so."]}
    assert any("'we'" in p for p in gate.check_page(src, "state"))


def test_gate_thresholds_and_keys(inp, mh):
    short = copy.deepcopy(mh)
    short["trend"]["points"] = short["trend"]["points"][:2]
    assert any("trend" in p for p in gate.check_page(short, "state"))
    r = copy.deepcopy(ranking.page_facts(inp, "richest"))
    assert gate.check_page(r, "ranking") == []
    r["measures"][0]["ranked"] = r["measures"][0]["ranked"][:4]
    assert any("ranked units" in p for p in gate.check_page(r, "ranking"))
    missing = {k: v for k, v in mh.items() if k != "stand"}
    assert any("missing" in p and "stand" in p for p in gate.check_page(missing, "state"))
    few = copy.deepcopy(mh)
    few["summary"] = ["Maharashtra ranked **1st** in 2024-25."]
    assert any("page-specific" in p for p in gate.check_page(few, "state"))
    c = calc.page_facts(inp)
    assert c["summary"] == [] and gate.check_page(c, "calc") == []


def test_gate_reports_malformed_parts(inp, mh):
    """A malformed part is a problem in the list, never a KeyError."""
    assert any("answer" in p for p in gate.check_page({**mh, "answer": {}}, "state"))
    r = copy.deepcopy(ranking.page_facts(inp, "richest"))
    del r["measures"][0]["ranked"]
    assert any("ranked" in p for p in gate.check_page(r, "ranking"))


def test_duplicate_sentence_across_pages(inp):
    a = {**gsdp.state_facts(inp, "27"), "kind": "state"}
    b = {**gsdp.state_facts(inp, "24"), "kind": "state"}
    assert gate.check_site([a, b]) == []
    b = copy.deepcopy(b)
    shared = a["summary"][1].split(". ")[0] + "."
    b["summary"][1] = shared + " " + b["summary"][1]
    problems = gate.check_site([a, b])
    assert len(problems) == 1 and "gsdp-maharashtra" in problems[0] and "gsdp-gujarat" in problems[0]


def test_boilerplate_numbers_do_not_count(inp):
    """A number every page of a kind prints (e.g. the count of ranked units) is not page-specific."""
    a = {**gsdp.state_facts(inp, "27"), "kind": "state"}
    b = copy.deepcopy({**gsdp.state_facts(inp, "24"), "kind": "state"})
    b["summary"] = [(f"Of the {b['n_rank']} states and UTs ranked in 2024-25, Gujarat ranked {b['values']['rank']}, "
                    f"at ₹{b['values']['gsdp_latest_lc']} lakh crore.")]
    assert gate.check_page(b, "state") == []  # three numbers on the page alone
    assert any("gsdp-gujarat" in p and "page-specific" in p for p in gate.check_site([a, b]))


@pytest.mark.parametrize("data_dir", [FROZEN, DATA], ids=["frozen", "live"])
def test_all_real_pages_pass(data_dir):
    pages = build_pages(L.load(data_dir))
    assert len(pages) == 35
    for p in pages:
        assert gate.check_page(p, p["kind"]) == [], p["page_id"]
    assert gate.check_site(pages) == []


def test_gate_reads_map_labels_legend_and_disputed(inp, mh):
    """Map label texts and legend bounds are number-matched; disputed-area titles are read for banned phrases."""
    v = mh["values"]["bar:27"]
    good = {"units": [{"geo": "27", "title": f"Maharashtra: ₹{v} lakh crore, rank 1 (2024-25)"}], "layers": [{"key": "g", "labels": {"27": {"x": 1, "y": 2, "text": v, "size": 21.0}},
                                     "legend": [{"lo": v, "hi": v}]}],
            "disputed": [{"d": "M0 0z", "title": "Area under inter-state boundary dispute (A And B), as shown by "
                                                 "Survey of India"}]}
    assert gate.check_page({**mh, "map": good}, "state") == []
    for edit, needle in ((lambda m: m["layers"][0]["labels"]["27"].update(text="9.99"), "9.99"),
                         (lambda m: m["layers"][0]["legend"][0].update(hi="8.88L"), "8.88"),
                         (lambda m: m["disputed"][0].update(title="Just an area"), "'just'"),
                         (lambda m: m["units"][0].update(title="Maharashtra: ₹7.77 lakh crore"), "7.77")):
        bad = copy.deepcopy(good)
        edit(bad)
        assert any(needle in p for p in gate.check_page({**mh, "map": bad}, "state")), needle
    assert gate.check_page({**calc.page_facts(inp), "map": None}, "calc") == []
