"""Quality gate and number match: a page is built only if every check passes (CLAUDE.md 6.3, 6.4).

check_page reads every data-bearing visible string of a page, per kind, and requires each number in it to be one of
the page's `values` (or a year or period). Fixed-wording lines (sources, method, citation, captions, breadcrumbs, and
the source, credit and date lines inside `texts`) are read for banned phrases only. check_site looks across pages: no
summary sentence twice, and at least 3 summary numbers that are not printed by every page of the kind.
"""
import re
from collections.abc import Iterator

from . import text

# As site/prototype/tests/test_number_match.py (the frozen prototype check), plus a first branch for a survey round
# name ("NFHS-5"): one token, accepted only when it is in text.NAMED, so its digit is never read as a bare number.
NAMED_TOKEN = r"\b[A-Z]{2,}-\d+\b"
TOKEN = re.compile(NAMED_TOKEN + r"|\d{4}-\d{2}|\d+(?:st|nd|rd|th)\b|\d+(?:,\d+)*(?:\.\d+)?")
PERIOD = re.compile(r"\d{4}-\d{2}|(?:19|20)\d{2}")  # 2024-25, 2019-21, 2013, Nov 2026: exempt from the match

MIN_TREND_YEARS = 3
MIN_RANKED_UNITS = 5
MIN_SUMMARY_NUMBERS = 3

COMMON = ("answer", "summary", "notes", "card")
VISIBLE = {  # data-bearing visible parts per kind (number match and banned phrases)
    "state": (*COMMON, "stand", "trend", "rank_bars", "table", "related", "texts"),
    "income": (*COMMON, "stand", "trend", "rank_bars", "table", "related", "texts"),
    "ranking": (*COMMON, "measures", "two_measures", "bars", "table", "related", "links", "texts"),
    "statewise": (*COMMON, "stand", "bars", "table", "related", "texts"),
    "baseyear": (*COMMON, "stand", "finding", "bars", "table", "status", "related", "texts"),
    "calc": (*COMMON, "default", "months", "chart", "table", "table_heading", "texts"),
}
OPTIONAL = ("title", "meta")  # added by the facts command; matched when present
FIXED = ("sources", "method", "citation", "captions", "crumbs")  # fixed wording: banned phrases only
# Keys inside `texts` with fixed wording and no data figures, read for banned phrases only: source and credit lines and
# the date (they carry release dates and RBI table numbers), table captions ("1 lakh crore = ₹1 trillion", "rank,
# 1 = highest value") and the table share sub-title. A dotted entry names a path under `texts`.
TEXTS_FIXED = ("source", "credit", "updated_long", "table_caption", "share.table.sub")
SKIP = {  # keys whose values are ids, addresses, raw numbers or form values, never printed as text
    "geo", "href", "path", "slug", "page_id", "key", "fmt", "value", "values", "ranked", "obs", "datasets",
    "index_json", "d", "marker", "classes", "from", "to", "amount", "link", "id",
}
REQUIRED = {
    "state": ("page_id", "path", "values", "answer", "summary", "notes", "card", "stand", "trend", "rank_bars",
              "table", "related", "neighbours", "texts", "obs", "datasets"),
    "income": ("page_id", "path", "values", "answer", "summary", "notes", "card", "stand", "trend", "rank_bars",
               "table", "related", "texts", "obs", "datasets"),
    "ranking": ("page_id", "path", "values", "answer", "summary", "notes", "card", "measures", "two_measures", "bars",
                "table", "related", "links", "texts", "obs", "datasets"),
    "statewise": ("page_id", "path", "values", "answer", "summary", "notes", "card", "measure", "stand", "bars", "table",
                  "years", "related", "texts", "obs", "datasets"),
    "baseyear": ("page_id", "path", "values", "answer", "summary", "notes", "card", "stand", "finding", "bars", "table",
                 "status", "related", "texts", "obs", "datasets"),
    "calc": ("page_id", "path", "values", "answer", "notes", "card", "default", "months", "chart", "table",
             "table_heading", "index_json", "texts", "obs", "datasets"),
}
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z₹])")


def numbers_in(s: str) -> list[str]:
    return TOKEN.findall(s.replace("**", ""))


def _strings(x, where: str) -> Iterator[tuple[str, str]]:
    if isinstance(x, str):
        yield where, x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in SKIP:
                yield from _strings(v, f"{where}.{k}")
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            yield from _strings(v, f"{where}[{i}]")


def _texts_fixed(where: str) -> bool:
    segs = [seg.split("[")[0] for seg in where.split(".")[1:]]
    path = ".".join(segs)
    return any(path == k or path.startswith(k + ".") if "." in k else k in segs for k in TEXTS_FIXED)


def _visible(f: dict, kind: str) -> Iterator[tuple[str, str]]:
    for k in (*VISIBLE[kind], *OPTIONAL):
        if k in f:
            yield from ((w, s) for w, s in _strings(f[k], k) if not (k == "texts" and _texts_fixed(w)))
    if isinstance(f.get("answer"), dict) and isinstance(f["answer"].get("text"), str):
        yield "meta description", text.meta_description(f["answer"]["text"])
    m = f.get("map") or {}  # added by the facts command; the calculator has none
    for i, u in enumerate(m.get("units", [])):
        if "title" in u:
            yield f"map.units[{i}].title", u["title"]
        for k, tip in u.get("tips", {}).items():
            yield f"map.units[{i}].tips.{k}", tip
    for L in m.get("layers", []):
        for g, lab in L.get("labels", {}).items():
            yield f"map.layers.{L.get('key')}.labels.{g}", lab["text"]
        for i, b in enumerate(L.get("legend", [])):
            yield f"map.layers.{L.get('key')}.legend[{i}]", f"{b['lo']} {b['hi']}"
    for i, d in enumerate(m.get("disputed", [])):
        yield f"map.disputed[{i}].title", d["title"]


def _named(t: str) -> bool:
    return t in text.NAMED


def _specific(summary: list[str]) -> set[str]:
    return {t for s in summary for t in numbers_in(s) if not PERIOD.fullmatch(t) and not _named(t)}


def check_page(f: dict, kind: str) -> list[str]:
    """Problems with one page; an empty list means it passes."""
    if kind not in VISIBLE:
        return [f"unknown page kind {kind!r}"]
    pid = f.get("page_id", "?")
    problems = [f"{pid}: missing {k!r}" for k in REQUIRED[kind] if k not in f]
    allowed = set(f.get("values", {}).values())

    visible = list(_visible(f, kind))
    for where, s in visible:
        for t in numbers_in(s):
            if t not in allowed and not PERIOD.fullmatch(t) and not _named(t):
                problems.append(f"{pid}: {where}: number {t} is not in values ({s!r})")
    fixed = [x for k in FIXED if k in f for x in _strings(f[k], k)]
    fixed += [(w, s) for w, s in _strings(f.get("texts", {}), "texts") if _texts_fixed(w)]
    for where, s in visible + fixed:
        for p in text.banned_phrases(s):
            if p == "?" and where.endswith(".q"):  # related questions render in <summary>, where "?" belongs
                continue
            problems.append(f"{pid}: {where}: banned phrase {p!r} ({s!r})")

    if "answer" in f and not (isinstance(f["answer"], dict) and f["answer"].get("text")):
        problems.append(f"{pid}: answer has no text")
    if "table" in f and not f["table"]:
        problems.append(f"{pid}: empty table")
    notes = f.get("notes", [])
    if len(notes) > 3 or not all(n.endswith(".") for n in notes):
        problems.append(f"{pid}: notes must be at most 3 sentences ending with '.' ({notes!r})")
    if kind in ("state", "income") and "trend" in f and len(f["trend"]["points"]) < MIN_TREND_YEARS:
        problems.append(f"{pid}: trend has {len(f['trend']['points'])} years, needs at least {MIN_TREND_YEARS}")
    if kind == "ranking":
        for i, m in enumerate(f.get("measures", [])):
            n = len(m.get("ranked", []))
            if n < MIN_RANKED_UNITS:
                problems.append(f"{pid}: measure {m.get('key', i)} has {n} ranked units, "
                                f"needs at least {MIN_RANKED_UNITS}")
    if kind == "statewise" and len(f.get("table", [])) < MIN_RANKED_UNITS:
        problems.append(f"{pid}: {len(f['table'])} units, needs at least {MIN_RANKED_UNITS}")
    if kind in ("state", "income", "ranking", "statewise", "baseyear") and "summary" in f:
        n = len(_specific(f["summary"]))
        if n < MIN_SUMMARY_NUMBERS:
            problems.append(f"{pid}: summary has {n} page-specific numbers, needs at least {MIN_SUMMARY_NUMBERS}")
    return problems


def check_site(pages: list[dict]) -> list[str]:
    """Problems across pages (each dict carries "kind" and "page_id"): repeated summary sentences, and summaries with
    fewer than 3 numbers that are not printed by every other page of the same kind."""
    problems = []
    seen: dict[str, list[str]] = {}
    for f in pages:
        for s in dict.fromkeys(x for item in f.get("summary", []) for x in SENTENCE.split(item.replace("**", ""))):
            seen.setdefault(s, []).append(f["page_id"])
    for s, ids in seen.items():
        if len(ids) > 1:
            problems.append(f"summary sentence on {len(ids)} pages ({', '.join(ids)}): {s!r}")

    by_kind: dict[str, list[dict]] = {}
    for f in pages:
        if f.get("summary"):
            by_kind.setdefault(f["kind"], []).append(f)
    for group in by_kind.values():
        if len(group) < 2:
            continue
        everywhere = set.intersection(*(_specific(f["summary"]) for f in group))
        for f in group:
            n = len(_specific(f["summary"]) - everywhere)
            if n < MIN_SUMMARY_NUMBERS:
                problems.append(f"{f['page_id']}: summary has {n} page-specific numbers (not printed by every "
                                f"{f['kind']} page), needs at least {MIN_SUMMARY_NUMBERS}")
    return problems
