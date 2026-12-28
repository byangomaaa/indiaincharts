"""Fixed page text: source lines, notes, method rows, citation, captions, titles, meta, breadcrumbs, JSON-LD, CSV rows.

Wording follows the text standard (docs/design-system.md, "Text standard"). Publication dates come from releases.csv
(`Inputs.published`) and are printed only for manually loaded datasets (RBI, NITI); MoSPI lines carry no date.
BANNED and banned_phrases are copied from site/prototype/options/textstd.py, which stays frozen.
"""
import html
import re
from collections.abc import Iterable
from datetime import date

from . import fmt, slugs
from .calc import month_label
from .load import RBI_GEOS, Inputs, last_updated

SITE = "https://indicharts.com"
SUFFIX = " | IndiCharts"
# The Dataset's license: our terms page, not CC BY itself, which covers the charts and text but not the figures.
LICENSE = {"@type": "CreativeWork", "url": SITE + "/terms/",
           "name": "IndiCharts terms: charts and text CC BY 4.0; data under the terms of its source"}
# The state-by-year table of each measure (statewise.py): where "All 32 ranked" and a shared state map lead.
BASE_YEAR = "/economy/gdp-base-year/"
STATEWISE = {"g": "/economy/gsdp/ranking/", "p": "/economy/per-capita-income/ranking/"}

BANNED = ["we", "our", "you may see", "don't worry", "simply", "just", "amazing"]

MOSPI_NAS, RBI, NITI, CPI = "mospi-nas-state", "rbi-handbook-states", "niti-mpi", "indicharts-cpi-linked"
ORDER = (MOSPI_NAS, RBI, NITI, CPI)  # display order of the source lines
SHORT = {MOSPI_NAS: "MoSPI", RBI: "RBI", NITI: "NITI Aayog", CPI: "MoSPI"}
CREATOR = {MOSPI_NAS: "Ministry of Statistics and Programme Implementation (MoSPI)", RBI: "Reserve Bank of India",
           NITI: "NITI Aayog", CPI: "Ministry of Statistics and Programme Implementation (MoSPI)"}
STATE_DOCS = "state-accounts-"   # datasets read from a state's own document (Inputs.new_base)
INDICATOR = {"g": "gsdp_current", "p": "pcnsdp_current"}  # ranking measure key -> NAS indicator ("m" is NITI MPI)

# The survey behind NITI Aayog's state MPI figures, as the NITI source line names it.
NFHS, SURVEY_YEARS = "NFHS-5", "2019-21"
NAMED = {NFHS}  # survey round names the facts gate accepts as names, not figures (gate.TOKEN)
SURVEY_NOTE = f"These are survey estimates ({NFHS}). Small differences between states may not be meaningful."
NO_LATEST = "The source has no {year} figure for {name}."
JK_FORMER_STATE = ("Figures for 2011-12 to 2018-19 relate to the former State of Jammu and Kashmir, including "
                   "present-day Ladakh (RBI, Handbook of Statistics on Indian States {edition}).")


def banned_phrases(page_html):
    text = re.sub(r"<(script|style|summary|label)[^>]*>.*?</\1>", " ", page_html, flags=re.DOTALL)
    text = " " + html.unescape(re.sub(r"<[^>]+>", " ", text)).lower() + " "
    found = [p for p in BANNED if re.search(r"(?<![\w'])" + re.escape(p) + r"(?![\w'])", text)]
    if "?" in text:
        found.append("?")
    return found


# --- sources ---------------------------------------------------------------------------------------------------

def _ordered(datasets: Iterable[str]) -> list[str]:
    """Datasets in display order: the national and RBI sources, then the states' own documents."""
    ds = set(datasets)
    return [d for d in ORDER if d in ds] + sorted(d for d in ds if d.startswith(STATE_DOCS))


def _short(d: str) -> str:
    return "state governments" if d.startswith(STATE_DOCS) else SHORT[d]


def _document(inp: Inputs, d: str):
    return next(nb for nb in inp.new_base.values() if any(o.dataset == d for s in nb.series.values() for o in s.values()))


def _scoped(line: str, scope: str | None) -> str:
    return line.replace("Source:", f"Source ({scope}):", 1) if scope else line


def source_line(publisher: str, dataset: str, edition: str, published: date | None) -> str:
    tail = f", published {fmt.date_long(published)}" if published else ""
    return f"Source: {publisher}, {dataset} ({edition}){tail}."


def _and(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def edition(inp: Inputs, ds: str) -> str:
    """The edition or report year a release names in releases.csv `reference`: "2025-26 edition" -> "2025-26",
    "2023 report" -> "2023"."""
    ref = inp.reference.get(ds, "")
    m = re.match(r"(\d{4}-\d{2}|\d{4})\b", ref)
    if not m:
        raise ValueError(f"{ds}: no edition in releases.csv reference {ref!r}")
    return m.group(1)


def rbi_line(table: int | Iterable[int], published: date, edition: str, scope: str | None = None) -> str:
    tables = sorted({table} if isinstance(table, int) else set(table))
    which = f"table {tables[0]}" if len(tables) == 1 else f"tables {_and([str(t) for t in tables])}"
    return _scoped(f"Source: RBI, Handbook of Statistics on Indian States {edition} ({which}), published "
                   f"{fmt.date_long(published)}; compiled from National Statistics Office, MoSPI.", scope)


def _published(inp: Inputs, ds: str) -> date:
    d = inp.published.get(ds)
    if d is None:
        raise ValueError(f"{ds}: no publication date in releases.csv")
    return d


def _rbi_tables(f: dict) -> list[int]:
    out = set()
    for o in f["obs"]:
        if o.dataset == RBI:
            m = re.match(r"T(\d+)\b", o.ref)
            if not m:
                raise ValueError(f"RBI value without a table reference: {o}")
            out.add(int(m.group(1)))
    return sorted(out)


def own_datasets(f: dict, inp: Inputs) -> set[str]:
    """Datasets behind the page's own state's series (state pages only)."""
    return {o.dataset for i in ("gsdp_current", "gsdp_constant", "pcnsdp_current")
            for o in inp.nas[i].get(f["geo"], {}).values()}


def _rbi_names(inp: Inputs) -> str:
    return _and(sorted(inp.names[g] for g in RBI_GEOS))


def _credits(f: dict, inp: Inputs) -> list[tuple[str, str | None]]:
    """[(dataset, scope)] in display order: on a state page its own state's source first and unscoped."""
    present = _ordered(f["datasets"])
    unknown = set(f["datasets"]) - set(present)
    if unknown:
        raise ValueError(f"{f['page_id']}: no source line for datasets {sorted(unknown)}")
    if "geo" in f:
        own = own_datasets(f, inp)
        out = [(d, None) for d in present if d in own]
        rest = "other states and UTs" if RBI in own else None
        return out + [(d, _rbi_names(inp) if d == RBI else rest) for d in present if d not in own]
    return [(d, _rbi_names(inp) if d == RBI and len(present) > 1 else None) for d in present]


def _line(ds: str, f: dict, inp: Inputs, scope: str | None = None) -> str:
    if ds == MOSPI_NAS:
        return _scoped(source_line("MoSPI", "National Accounts Statistics, state series", "2011-12 base", None), scope)
    if ds == RBI:
        return rbi_line(_rbi_tables(f), _published(inp, RBI), edition(inp, RBI), scope)
    if ds == NITI:
        report = f"National Multidimensional Poverty Index: A Progress Review {edition(inp, NITI)}"
        return _scoped(source_line("NITI Aayog", report,
                                   f"{NFHS}, {SURVEY_YEARS}", _published(inp, NITI)), scope)
    if ds == CPI:
        return _scoped(source_line("MoSPI", "Consumer Price Index, All India, Combined, General",
                                   "2012=100 to December 2025; 2024=100 from January 2025, linked with factor 0.5267",
                                   None), scope)
    if ds.startswith(STATE_DOCS):
        nb = _document(inp, ds)
        return f"Source: {nb.publisher}, {nb.document.lower()}, {fmt.date_long(nb.published)} (2022-23 base)."
    raise ValueError(f"no source line for dataset {ds}")


def sources(f: dict, inp: Inputs) -> list[str]:
    """Full source lines for every dataset behind a value the page shows (Ruling P7)."""
    return [_line(d, f, inp, scope) for d, scope in _credits(f, inp)]


def publishers(f: dict, inp: Inputs) -> str:
    """Short publisher list, e.g. "MoSPI; RBI" (citation, method Sources row)."""
    return "; ".join(dict.fromkeys(_short(d) for d, _ in _credits(f, inp)))


def short(datasets: Iterable[str]) -> str:
    return "; ".join(dict.fromkeys(_short(d) for d in _ordered(datasets)))


# --- notes -----------------------------------------------------------------------------------------------------

def _national_latest(inp: Inputs) -> str:
    return max(p for s in inp.nas["gsdp_current"].values() for p in s)


def notes_for(geo: str | None, f: dict, inp: Inputs) -> list[str]:
    """The page's notes as bare sentences (the template adds "Note: "): the page's own notes, then those for `geo`."""
    out = list(f.get("notes", []))
    for key in f.get("note_keys", []):
        if key == "no_latest":
            out.append(NO_LATEST.format(year=_national_latest(inp), name=inp.names[geo]))
        elif key == "jk_former_state":
            out.append(JK_FORMER_STATE.format(edition=edition(inp, RBI)))
        else:
            raise ValueError(f"unknown note key {key!r}")
    out = list(dict.fromkeys(out))
    if len(out) > 3:
        raise ValueError(f"at most three notes, got {len(out)}: {out}")
    for n in out:
        if not n.endswith("."):
            raise ValueError(f"note must end with a full stop: {n!r}")
    return out


# --- method, citation, captions --------------------------------------------------------------------------------

def _sources_row(f: dict, inp: Inputs) -> str:
    return "; ".join(SHORT[d] + (f" ({scope})" if scope else "") for d, scope in _credits(f, inp)) + "."


def is_richest(f: dict) -> bool:
    return f["page_id"] == slugs.RICHEST


# The release calendar's dataset for each page dataset: the linked CPI is rebuilt from each new 2024=100 month
# (refresh.py), so its next update is that series' next release.
CALENDAR = {CPI: "mospi-cpi-2024"}


def _next_one(inp: Inputs, ds: str) -> str:
    """The expected date of the dataset's next waiting release, "(expected)" when estimated; never inferred."""
    when, basis = inp.next_release.get(CALENDAR.get(ds, ds), (None, ""))
    if when is None:
        return "no fixed date"
    return fmt.date_long(when) + (" (expected)" if basis == "estimated" else "")


def next_update(f: dict, inp: Inputs) -> str:
    """The method block's "Next update" value: for the page's source datasets (a state page: its own series)."""
    ds = [d for d in ORDER if d in (own_datasets(f, inp) if "geo" in f else f["datasets"])]
    if len(ds) == 1:
        s = _next_one(inp, ds[0])
        return s[0].upper() + s[1:] + "."
    return "; ".join(f"{SHORT[d]}: {_next_one(inp, d)}" for d in ds) + "."


def method_rows(kind: str, f: dict, inp: Inputs) -> list[tuple[str, str]]:
    if kind == "baseyear":
        return [*_method_rows(kind, f, inp), ("Next update", "When MoSPI or a state publishes new figures.")]
    return [*_method_rows(kind, f, inp), ("Next update", next_update(f, inp))]


def _method_rows(kind: str, f: dict, inp: Inputs) -> list[tuple[str, str]]:
    v = f.get("values", {})
    n_units = sum(1 for t in inp.types.values() if t != "country")
    gaps = ("Gaps", "A dash marks a figure not available. No values are imputed.")
    if kind == "state":
        ry, py = f["rank_year"], f["pc_rank_year"]
        ranks = (f"{ry}, the latest year with a figure for every state and UT ranked." if ry == py else
                 f"{ry} for GSDP and {py} for income per person, the latest years with a figure for every state and "
                 "UT ranked.")
        return [("Coverage", (f"{f['name']}, {f['first']} to {f['latest']}; {f['n_rank']} of {n_units} states and UTs "
                              f"have a {ry} figure.")),
                ("Base year", "2011-12."),
                ("Prices", "Current prices are each year's rupees; 2011-12 prices remove inflation."),
                ("Growth", "Computed from GSDP at 2011-12 prices."),
                ("Ranks", ranks),
                ("Sources", _sources_row(f, inp))]
    if kind == "income":
        ry, n = f["rank_year"], f["n_rank"]
        return [("Measure", "Per-capita net state domestic product (NSDP), also called income per person."),
                ("Coverage", (f"{f['name']}, {f['first']} to {f['latest']}; {n} of {n_units} states and UTs have a {ry} "
                              "figure.")),
                ("Base year", "2011-12."),
                ("Prices", "Current prices are each year's rupees; 2011-12 prices remove inflation."),
                ("Growth", "Computed from the figures at 2011-12 prices."),
                ("Ranks", f"Given for the years in which all {n} have a figure; the latest is {ry}."),
                ("Sources", _sources_row(f, inp))]
    if kind == "baseyear":
        docs = [(inp.names[g], f"{nb.publisher}, {nb.document.lower()}, {fmt.date_long(nb.published)}.")
                for g, nb in sorted(inp.new_base.items(), key=lambda x: inp.names[x[0]])]
        return [("National base year", "Press Information Bureau, “Understanding the New Series of GDP”, 27 February 2026."),
                *docs, ("2011-12 base", f"{short(d for d in f['datasets'] if not d.startswith(STATE_DOCS))}, state series."),
                ("Change", "The new-base figure compared with the 2011-12 base figure of the same year, at current prices."),
                ("State check", f"Each state’s statistics or planning website, {fmt.date_long(date.fromisoformat(f['checked']))}.")]
    if kind == "statewise":
        ry, n, gdp = f["rank_year"], f["n_rank"], f["measure"] == "g"
        return [("Measure", "Gross State Domestic Product (GSDP), the GDP of a state." if gdp else
                 "Per-capita net state domestic product (NSDP), also called income per person."),
                ("Coverage", f"{n} of {n_units} states and UTs, {f['first']} to {f['latest']}."),
                ("Base year", "2011-12."),
                ("Prices", ("The table is at current prices, each year's rupees. The CSV also has 2011-12 prices, which "
                            "remove inflation.")),
                ("Growth", f"The average change a year from {f['first']} to {ry}, computed from figures at 2011-12 prices."),
                ("Ranks", f"{ry}, the latest year with a figure for every state and UT ranked."),
                gaps, ("Sources", _sources_row(f, inp))]
    if kind == "ranking":
        yp = v["year_p"]
        if is_richest(f):
            rows = [("Coverage", f"{n_units} states and UTs; {v['n_ranked_g']} have a {v['year_g']} figure."),
                    ("Ranks", f"{yp}, the latest year with a figure for every state and UT ranked."),
                    ("Prices", ("Current prices, with no adjustment for inflation. Income per person is per-capita net "
                                "state domestic product."))]
        else:
            rows = [("Coverage", (f"{n_units} states and UTs; {v['n_ranked_p']} have an income per person figure for "
                                  f"{yp} and {v['n_ranked_m']} have a poverty share.")),
                    ("Ranks", (f"Income per person uses {yp}, the latest year with a figure for every state and UT "
                               f"ranked; the poverty share refers to {v['year_m']}, the survey years.")),
                    ("Prices", ("Income per person is per-capita net state domestic product at current prices, with "
                                "no adjustment for inflation."))]
        return [*rows, gaps, ("Sources", _sources_row(f, inp))]
    if kind == "calc":
        first, latest = f["index_json"]["first"], f["index_json"]["latest"]
        long = lambda k: f"{fmt.MONTHS[int(k[5:7]) - 1]} {k[:4]}"
        return [("Index", "Consumer Price Index, All India, Combined (rural and urban), General."),
                ("Coverage", f"{long(first)} to {long(latest)}."),
                ("Base", ("2024=100. Months to December 2025 are the 2012=100 index multiplied by 0.5267, MoSPI's "
                          "linking factor.")),
                ("Averages", ("An annual figure is the average of the twelve monthly indices; a year with fewer than "
                              "twelve months is not offered.")),
                ("Sources", _sources_row(f, inp))]
    raise ValueError(f"unknown page kind {kind!r}")


def citation(title: str, path: str, year: int, updated: date, publisher: str) -> str:
    """`updated` is the page's Last updated date, so the citation stays true on any later day."""
    return (f"IndiCharts ({year}). {title}. {SITE}{path} (updated {fmt.date_long(updated)}). "
            f"Data: {publisher}.")


def caption(period: str, short: str, boundaries: bool = False) -> str:
    return f"Data: {period}. Source: {short}." + (" Boundaries: Survey of India." if boundaries else "")


def nas_datasets(inp: Inputs, indicator: str, geos: Iterable[str], period: str) -> set[str]:
    return {inp.nas[indicator][g][period].dataset for g in geos}


def measure_datasets(inp: Inputs, m: dict, geos: Iterable[str]) -> set[str]:
    if m["key"] == "m":
        return {inp.mpi[g].dataset for g in geos}
    return nas_datasets(inp, INDICATOR[m["key"]], geos, m["year"])


def captions(kind: str, f: dict, inp: Inputs) -> dict[str, str]:
    """One caption per picture: "Data: {period}. Source: {short}." with the sources of the values it shows."""
    if kind == "state":
        ry, span = f["rank_year"], f"{f['first']} to {f['latest']}"
        own = short(own_datasets(f, inp))
        ranked = [g for g, s in inp.nas["gsdp_current"].items() if ry in s]
        card_geos = [b["geo"] for b in f["card"]["bars"]]
        card_period = " and ".join(dict.fromkeys(sorted({ry, f["latest"]})))
        return {"map": caption(ry, short(nas_datasets(inp, "gsdp_current", ranked, ry)), boundaries=True),
                "trend": caption(span, own),
                "rank": caption(ry, short(nas_datasets(inp, "gsdp_current", [b["geo"] for b in f["rank_bars"]], ry))),
                "table": caption(span, own),
                "card": caption(card_period, short(own_datasets(f, inp)
                                                    | nas_datasets(inp, "gsdp_current", card_geos, ry)))}
    if kind == "income":
        ry, span, own = f["rank_year"], f"{f['first']} to {f['latest']}", short(own_datasets(f, inp))
        every = short(nas_datasets(inp, "pcnsdp_current", [g for g, s in inp.nas["pcnsdp_current"].items() if s], ry))
        # ranks are computed from every unit, so the comparison and the card name every source
        return {"map": caption(ry, every, boundaries=True), "trend": caption(span, own), "rank": caption(ry, every),
                "table": caption(span, own),
                "card": caption(" and ".join(dict.fromkeys(sorted({ry, f["latest"]}))), every)}
    if kind == "baseyear":
        both, on = caption(f"{f['first']} to {f['latest']}", short(f["datasets"])), fmt.date_long(date.fromisoformat(f["checked"]))
        return {"map": caption(on, "state government websites", boundaries=True), "rank": both, "table": both,
                "status": caption(on, "state government websites"), "card": caption(on, "PIB; state websites", boundaries=True)}
    if kind == "statewise":
        ry, src = f["rank_year"], short(f["datasets"])
        over = caption(f"{f['first']} to {ry}", src)
        return {"map": caption(ry, src, boundaries=True), "rank": over,
                "table": caption(f"{f['first']} to {f['latest']}", src),
                "card": over if f["measure"] == "g" else caption(ry, src)}
    if kind == "ranking":
        out = {}
        for m in f["measures"]:
            k = m["key"]
            out[f"map:{k}"] = caption(m["year"], short(measure_datasets(inp, m, m["values"])), boundaries=True)
            out[f"bars:{k}"] = caption(m["year"], short(measure_datasets(inp, m, [b["geo"] for b in f["bars"][k]])))
        years = " and ".join(dict.fromkeys(m["year"] for m in f["measures"]))
        out["table"] = caption(years, short(d for m in f["measures"] for d in measure_datasets(inp, m, m["values"])))
        lead = f["measures"][0]
        out["card"] = caption(lead["year"], short(measure_datasets(inp, lead, [b["geo"] for b in f["card"]["bars"]])))
        return out
    if kind == "calc":
        v = f["values"]
        span = caption(f"{v['first_year']} to {v['last_year']}", short(f["datasets"]))
        return {"chart": span, "table": span, "card": span}
    raise ValueError(f"unknown page kind {kind!r}")


# --- titles, meta, breadcrumbs, JSON-LD ------------------------------------------------------------------------

def h1(kind: str, f: dict) -> str:
    if kind == "state":
        return f"GDP of {f['name']}"
    if kind == "income":
        return f"Per capita income of {f['name']}"
    if kind == "ranking":
        return "Richest state in India" if is_richest(f) else "Poorest state in India"
    if kind == "statewise":
        return "State-wise GDP of India" if f["measure"] == "g" else "State-wise per capita income of India"
    if kind == "baseyear":
        return "GDP base year of India"
    if kind == "calc":
        return "Inflation calculator"
    raise ValueError(f"unknown page kind {kind!r}")


def title(kind: str, f: dict) -> str:
    v = f["values"]
    if kind == "state":
        t = f"GDP of {f['name']} {f['latest']}: ₹{v['gsdp_latest_lc']} lakh crore"
    elif kind == "income":
        t = f"Per capita income of {f['name']} {f['latest']}: ₹{v['latest']}"
    elif kind == "ranking":
        t = (f"Richest state in India by GDP and income per person, {v['year_p']}" if is_richest(f) else
             f"Poorest state in India by income per person and poverty, {v['year_p']}")
    elif kind == "statewise":
        t = f"{h1(kind, f)} {f['rank_year']}, and every year from {f['first']}"
    elif kind == "baseyear":
        t = f"{h1(kind, f)}: {f['card']['figure']}, and which states have moved"
    elif kind == "calc":
        t = f"Inflation calculator India: value of the rupee, {v['first_year']} to {month_label(f['default']['to'])}"
    else:
        raise ValueError(f"unknown page kind {kind!r}")
    return t + SUFFIX


def meta_description(answer_text: str, limit: int = 155) -> str:
    s = answer_text.replace("**", "")
    if len(s) <= limit:
        return s
    room = limit - 1                    # one character for the ellipsis
    head = s[:room]
    if s[room] != " " and " " in head:  # the room ends inside a word: drop that partial word
        head = head[:head.rfind(" ")]
    return head.rstrip(" ,;:") + "…"


def breadcrumbs(name: str, path: str) -> list[dict[str, str]]:
    return [{"name": "Home", "path": "/"}, {"name": name, "path": path}]


def _span(period: str) -> tuple[str, str]:
    """ISO start and end of a period label: "2024-25" (financial year) or "2019-21" (survey years)."""
    a, b = int(period[:4]), int(period[5:7])
    if b == (a + 1) % 100:
        return f"{a}-04", f"{a + 1}-03"
    return str(a), str(a - a % 100 + b)


def _temporal(kind: str, f: dict) -> str:
    if kind in ("state", "income", "statewise", "baseyear"):
        return f"{_span(f['first'])[0]}/{_span(f['latest'])[1]}"
    if kind == "ranking":
        spans = [_span(m["year"]) for m in f["measures"]]
        return f"{min(s for s, _ in spans)}/{max(e for _, e in spans)}"
    return f"{f['index_json']['first']}/{f['index_json']['latest']}"


def jsonld(kind: str, f: dict, csv_url: str, card_url: str, inp: Inputs) -> dict:
    url = SITE + f["path"]
    name = h1(kind, f)
    creators = dict.fromkeys(_document(inp, d).publisher if d.startswith(STATE_DOCS) else CREATOR[d]
                             for d, _ in _credits(f, inp))
    dataset = {
        "@type": "Dataset", "name": title(kind, f).removesuffix(SUFFIX),
        "description": meta_description(f["answer"]["text"]), "url": url,
        "creator": [{"@type": "Organization", "name": c} for c in creators],
        "temporalCoverage": _temporal(kind, f),
        "spatialCoverage": {"@type": "Place", "name": f"{f['name']}, India" if kind in ("state", "income") else "India"},
        "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": csv_url},
        "image": card_url, "isAccessibleForFree": True, "creditText": " ".join(sources(f, inp)),
        "dateModified": last_updated(inp, f["obs"]).isoformat(), "license": LICENSE,
    }
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": c["name"], "item": SITE + c["path"]}
        for i, c in enumerate(breadcrumbs(name, f["path"]), 1)]}
    return {"@context": "https://schema.org", "@graph": [dataset, crumbs]}


# --- CSV -------------------------------------------------------------------------------------------------------

def _plain(cell: str) -> str:
    """A table cell as a CSV value: no grouping, sign marks, % or ₹; a dash (no figure) becomes empty."""
    if cell in ("—", ""):
        return ""
    return cell.replace(",", "").replace("₹", "").replace("%", "").replace("+", "").replace(fmt.MINUS, "-").strip()


def _csv_source(f: dict, inp: Inputs, datasets: Iterable[str]) -> str:
    ds = set(datasets)
    return "; ".join(_line(d, f, inp).removeprefix("Source: ").removesuffix(".") for d in _ordered(ds))


def csv_rows(kind: str, f: dict, inp: Inputs) -> tuple[list[str], list[list[str]]]:
    """Header and rows of the page's table as CSV values; every row ends with its source and the page address."""
    page = SITE + f["path"]
    if kind == "state":
        header = ["year", "gsdp_current_prices_rs_lakh_crore", "gsdp_2011_12_prices_rs_lakh_crore",
                  "real_growth_pct", "income_per_person_rs", "source", "page"]
        rows = []
        for r in f["table"]:
            ds = {o.dataset for i in ("gsdp_current", "gsdp_constant", "pcnsdp_current")
                  for p, o in inp.nas[i].get(f["geo"], {}).items() if p == r["year"]}
            rows.append([r["year"], *(_plain(r[k]) for k in ("cur", "con", "growth", "pc")),
                         _csv_source(f, inp, ds), page])
        return header, rows
    if kind == "income":
        header = ["year", "income_per_person_rs", "income_per_person_2011_12_prices_rs", "real_growth_pct", "rank",
                  "source", "page"]
        src = _csv_source(f, inp, own_datasets(f, inp))
        return header, [[r["year"], *(_plain(r[k]) for k in ("cur", "con", "growth", "rank")), src, page]
                        for r in f["table"]]
    if kind == "baseyear":
        header = ["state_or_ut", "status", "year", "gsdp_2022_23_base_rs_crore", "gsdp_2011_12_base_rs_crore", "change_pct",
                  "source", "page"]
        return header, [[*r[:5], _plain(r[5]), r[6], page] for r in f["csv_rows"]]
    if kind == "statewise":
        col = "gsdp" if f["measure"] == "g" else "income_per_person"
        unit = "rs_lakh_crore" if f["measure"] == "g" else "rs"
        header = ["state_or_ut", "year", f"{col}_current_prices_{unit}", f"{col}_2011_12_prices_{unit}", "rank",
                  "source", "page"]
        return header, [[*(_plain(c) for c in r[:5]), _csv_source(f, inp, {r[5]}), page] for r in f["csv_rows"]]
    if kind == "ranking":
        col = {"g": "gsdp_current_prices_rs_lakh_crore", "p": "income_per_person_rs",
               "m": "multidimensional_poverty_pct"}
        ms = f["measures"]
        header = ["state_or_ut"] + [c for m in ms for c in (col[m["key"]], f"{col[m['key']]}_rank",
                                                            f"{col[m['key']]}_year")] + ["source", "page"]
        rows = []
        for r in f["table"]:
            have = [m for m in ms if r[f"value_{m['key']}"] != "—"]
            keys = {m["key"] for m in have}
            cells = [c for m in ms for c in (_plain(r[f"value_{m['key']}"]), _plain(r[f"rank_{m['key']}"]),
                                             m["year"] if m["key"] in keys else "")]
            ds = {d for m in have for d in measure_datasets(inp, m, [r["geo"]])}
            rows.append([r["name"], *cells, _csv_source(f, inp, ds), page])
        return header, rows
    if kind == "calc":
        header = ["year", f"value_of_rs_100_in_{f['values']['last_year']}_prices", "source", "page"]
        src = _csv_source(f, inp, f["datasets"])
        return header, [[r["year"], _plain(r["value_str"]), src, page] for r in f["table"]]
    raise ValueError(f"unknown page kind {kind!r}")



def lines_for(f: dict, inp: Inputs, datasets: Iterable[str]) -> str:
    """The page's source lines for the datasets behind one picture, joined as a share image prints them."""
    ds = set(datasets)
    return " ".join(_line(d, f, inp, scope) for d, scope in _credits(f, inp) if d in ds)
