import copy

import pytest
from conftest import DATA, FROZEN

from indicharts_pipeline.pages import calc, gate, gsdp, ranking, text, texts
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
        out[-1]["texts"] = texts.texts_for(kind, f, inp)
    return out


def with_texts(kind: str, f: dict, inp) -> dict:
    """A page's facts plus its texts (the facts command adds them)."""
    return {**f, "texts": texts.texts_for(kind, f, inp)}


@pytest.fixture(scope="module")
def inp():
    return L.load(FROZEN)


@pytest.fixture(scope="module")
def mh(inp):
    return with_texts("state", gsdp.state_facts(inp, "27"), inp)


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
    build = {"state": lambda: mh, "ranking": lambda: with_texts("ranking", ranking.page_facts(inp, "richest"), inp),
             "calc": lambda: with_texts("calc", calc.page_facts(inp), inp)}
    f = build[kind]()
    assert gate.check_page(f, kind) == []
    bad = copy.deepcopy(f)
    target = holder(bad)
    target[key] = target[key] + " 777.77 just"
    problems = gate.check_page(bad, kind)
    assert any("777.77" in p for p in problems) and any("'just'" in p for p in problems)


def test_gate_reads_the_calculator_lead(inp):
    c = copy.deepcopy(with_texts("calc", calc.page_facts(inp), inp))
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
    r = copy.deepcopy(with_texts("ranking", ranking.page_facts(inp, "richest"), inp))
    assert gate.check_page(r, "ranking") == []
    r["measures"][0]["ranked"] = r["measures"][0]["ranked"][:4]
    assert any("ranked units" in p for p in gate.check_page(r, "ranking"))
    missing = {k: v for k, v in mh.items() if k != "stand"}
    assert any("missing" in p and "stand" in p for p in gate.check_page(missing, "state"))
    few = copy.deepcopy(mh)
    few["summary"] = ["Maharashtra ranked **1st** in 2024-25."]
    assert any("page-specific" in p for p in gate.check_page(few, "state"))
    c = with_texts("calc", calc.page_facts(inp), inp)
    assert c["summary"] == [] and gate.check_page(c, "calc") == []
    assert any("missing 'texts'" in p for p in gate.check_page(calc.page_facts(inp), "calc"))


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
    b = copy.deepcopy({**with_texts("state", gsdp.state_facts(inp, "24"), inp), "kind": "state"})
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
    assert gate.check_page({**with_texts("calc", calc.page_facts(inp), inp), "map": None}, "calc") == []


TEXT_CASES = [  # (kind, the dict that holds a texts string, its key)
    ("state", lambda t: t, "trend_h2"),
    ("state", lambda t: t, "rank_lede"),
    ("state", lambda t: t["legend"], "h"),
    ("state", lambda t: t["share"]["map"], "title"),
    ("state", lambda t: t["toc"][3], "label"),
    ("ranking", lambda t: t["bars_h2"], "g"),
    ("ranking", lambda t: t["share"]["rank"]["title"], "p"),
    ("ranking", lambda t: t["legend"]["p"]["items"], 0),
    ("calc", lambda t: t, "chart_desc"),
    ("calc", lambda t: t["share"]["chart"], "title"),
]


@pytest.mark.parametrize(("kind", "holder", "key"), TEXT_CASES, ids=[f"{k}-{i}" for i, (k, *_) in enumerate(TEXT_CASES)])
def test_gate_reads_texts(inp, mh, kind, holder, key):
    """A changed number in a texts string fails the number match."""
    f = {"state": lambda: mh, "ranking": lambda: with_texts("ranking", ranking.page_facts(inp, "richest"), inp),
         "calc": lambda: with_texts("calc", calc.page_facts(inp), inp)}[kind]()
    assert gate.check_page(f, kind) == []
    bad = copy.deepcopy(f)
    target = holder(bad["texts"])
    target[key] = target[key] + " 777.77"
    assert any("777.77" in p and "texts" in p for p in gate.check_page(bad, kind))


def test_gate_changed_heading_number_and_banned_share_sub(mh):
    v = mh["values"]["nominal_multiple"]
    bad = copy.deepcopy(mh)
    assert v in bad["texts"]["trend_h2"]
    bad["texts"]["trend_h2"] = bad["texts"]["trend_h2"].replace(v, "9.9")
    assert any("texts.trend_h2" in p and "9.9" in p for p in gate.check_page(bad, "state"))
    sub = copy.deepcopy(mh)
    sub["texts"]["share"]["map"]["sub"] += " Simply the largest."
    assert any("texts.share.map.sub" in p and "'simply'" in p for p in gate.check_page(sub, "state"))


def test_gate_texts_source_lines_are_fixed_wording(inp, mh):
    """Source and credit lines in texts carry dates and table numbers: banned phrases only, no number match."""
    assert any(ch.isdigit() for ch in mh["texts"]["share"]["map"]["source"])
    assert gate.check_page(mh, "state") == []
    bad = copy.deepcopy(mh)
    bad["texts"]["share"]["map"]["source"] += " Our note."
    bad["texts"]["credit"] += " Just so."
    problems = gate.check_page(bad, "state")
    assert any("share.map.source" in p and "'our'" in p for p in problems)
    assert any("texts.credit" in p and "'just'" in p for p in problems)
    r = copy.deepcopy(with_texts("ranking", ranking.page_facts(inp, "poorest"), inp))
    r["texts"]["share"]["map"]["source"]["m"] += " We say."
    assert any("source.m" in p and "'we'" in p for p in gate.check_page(r, "ranking"))


def test_named_survey_rounds(inp):
    """A survey round name ("NFHS-5") is one token, accepted only when it is a named survey (text.NAMED); its digit is
    never read as a bare number, so a stray "5" still has to be in the page's values."""
    assert gate.numbers_in("These are survey estimates (NFHS-5).") == ["NFHS-5"]
    p = with_texts("ranking", ranking.page_facts(inp, "poorest"), inp)
    assert "survey_round" not in p["values"]
    assert any("NFHS-5" in n for n in p["notes"]) and gate.check_page(p, "ranking") == []
    c = with_texts("calc", calc.page_facts(inp), inp)   # a page with no 5 among its values
    assert "5" not in c["values"].values()
    named, six, stray = (copy.deepcopy(c) for _ in range(3))
    named["notes"].append("These are survey estimates (NFHS-5).")
    six["notes"].append("These are survey estimates (NFHS-6).")
    stray["notes"].append("These are 5 survey estimates.")
    assert gate.check_page(named, "calc") == []
    assert any("number NFHS-6 is not in values" in x for x in gate.check_page(six, "calc"))
    assert any("number 5 is not in values" in x for x in gate.check_page(stray, "calc"))
