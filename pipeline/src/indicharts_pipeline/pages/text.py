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
from .geo_map import _bins
from .load import RBI_GEOS, Inputs, last_updated
from .maplabels import LABEL_NOTE

SITE = "https://indicharts.com"
SUFFIX = " | IndiCharts"
MAP_SHARE_TARGET = f"/economy/{slugs.RICHEST}/"  # until /economy/gsdp/ranking/ exists

BANNED = ["we", "our", "you may see", "don't worry", "simply", "just", "amazing"]

MOSPI_NAS, RBI, NITI, CPI = "mospi-nas-state", "rbi-handbook-states", "niti-mpi", "indicharts-cpi-linked"
ORDER = (MOSPI_NAS, RBI, NITI, CPI)  # display order of the source lines
SHORT = {MOSPI_NAS: "MoSPI", RBI: "RBI", NITI: "NITI Aayog", CPI: "MoSPI"}
CREATOR = {MOSPI_NAS: "Ministry of Statistics and Programme Implementation (MoSPI)", RBI: "Reserve Bank of India",
           NITI: "NITI Aayog", CPI: "Ministry of Statistics and Programme Implementation (MoSPI)"}
INDICATOR = {"g": "gsdp_current", "p": "pcnsdp_current"}  # ranking measure key -> NAS indicator ("m" is NITI MPI)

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


def _own_datasets(f: dict, inp: Inputs) -> set[str]:
    """Datasets behind the page's own state's series (state pages only)."""
    return {o.dataset for i in ("gsdp_current", "gsdp_constant", "pcnsdp_current")
            for o in inp.nas[i].get(f["geo"], {}).values()}


def _rbi_names(inp: Inputs) -> str:
    return _and(sorted(inp.names[g] for g in RBI_GEOS))


def _credits(f: dict, inp: Inputs) -> list[tuple[str, str | None]]:
    """[(dataset, scope)] in display order: on a state page its own state's source first and unscoped."""
    present = [d for d in ORDER if d in f["datasets"]]
    unknown = set(f["datasets"]) - set(ORDER)
    if unknown:
        raise ValueError(f"{f['page_id']}: no source line for datasets {sorted(unknown)}")
    if "geo" in f:
        own = _own_datasets(f, inp)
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
                                   "NFHS-5, 2019-21", _published(inp, NITI)), scope)
    if ds == CPI:
        return _scoped(source_line("MoSPI", "Consumer Price Index, All India, Combined, General",
                                   "2012=100 to December 2025; 2024=100 from January 2025, linked with factor 0.5267",
                                   None), scope)
    raise ValueError(f"no source line for dataset {ds}")


def sources(f: dict, inp: Inputs) -> list[str]:
    """Full source lines for every dataset behind a value the page shows (Ruling P7)."""
    return [_line(d, f, inp, scope) for d, scope in _credits(f, inp)]


def publishers(f: dict, inp: Inputs) -> str:
    """Short publisher list, e.g. "MoSPI; RBI" (citation, method Sources row)."""
    return "; ".join(dict.fromkeys(SHORT[d] for d, _ in _credits(f, inp)))


def _short(datasets: Iterable[str]) -> str:
    ds = set(datasets)
    return "; ".join(dict.fromkeys(SHORT[d] for d in ORDER if d in ds))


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


def _rich(f: dict) -> bool:
    return f["page_id"] == slugs.RICHEST


def method_rows(kind: str, f: dict, inp: Inputs) -> list[tuple[str, str]]:
    v = f.get("values", {})
    n_units = sum(1 for t in inp.types.values() if t != "country")
    gaps = ("Gaps", "a dash marks a figure not available. No values are imputed.")
    if kind == "state":
        ry, py = f["rank_year"], f["pc_rank_year"]
        ranks = (f"{ry}, the latest year with a figure for every state and UT ranked." if ry == py else
                 f"{ry} for GSDP and {py} for income per person, the latest years with a figure for every state and "
                 "UT ranked.")
        return [("Coverage", (f"{f['name']}, {f['first']} to {f['latest']}; {f['n_rank']} of {n_units} states and UTs "
                              f"have a {ry} figure.")),
                ("Base year", "2011-12."),
                ("Prices", "current prices are each year's rupees; 2011-12 prices remove inflation."),
                ("Growth", "computed from GSDP at 2011-12 prices."),
                ("Ranks", ranks),
                ("Sources", _sources_row(f, inp))]
    if kind == "ranking":
        yp = v["year_p"]
        if _rich(f):
            rows = [("Coverage", f"{n_units} states and UTs; {v['n_ranked_g']} have a {v['year_g']} figure."),
                    ("Ranks", f"{yp}, the latest year with a figure for every state and UT ranked."),
                    ("Prices", ("current prices, with no adjustment for inflation. Income per person is per-capita net "
                                "state domestic product."))]
        else:
            rows = [("Coverage", (f"{n_units} states and UTs; {v['n_ranked_p']} have an income per person figure for "
                                  f"{yp} and {v['n_ranked_m']} have a poverty share.")),
                    ("Ranks", (f"income per person uses {yp}, the latest year with a figure for every state and UT "
                               f"ranked; the poverty share refers to {v['year_m']}, the survey years.")),
                    ("Prices", ("income per person is per-capita net state domestic product at current prices, with "
                                "no adjustment for inflation."))]
        return [*rows, gaps, ("Sources", _sources_row(f, inp))]
    if kind == "calc":
        first, latest = f["index_json"]["first"], f["index_json"]["latest"]
        long = lambda k: f"{fmt.MONTHS[int(k[5:7]) - 1]} {k[:4]}"
        return [("Index", "Consumer Price Index, All India, Combined (rural and urban), General."),
                ("Coverage", f"{long(first)} to {long(latest)}."),
                ("Base", ("2024=100. Months to December 2025 are the 2012=100 index multiplied by 0.5267, MoSPI's "
                          "linking factor.")),
                ("Averages", ("an annual figure is the average of the twelve monthly indices; a year with fewer than "
                              "twelve months is not offered.")),
                ("Sources", _sources_row(f, inp))]
    raise ValueError(f"unknown page kind {kind!r}")


def citation(title: str, path: str, year: int, accessed: date, publisher: str) -> str:
    return (f"IndiCharts ({year}). {title}. {SITE}{path} (accessed {fmt.date_long(accessed)}). "
            f"Data: {publisher}.")


def caption(period: str, short: str, boundaries: bool = False) -> str:
    return f"Data: {period}. Source: {short}." + (" Boundaries: Survey of India." if boundaries else "")


def _nas_ds(inp: Inputs, indicator: str, geos: Iterable[str], period: str) -> set[str]:
    return {inp.nas[indicator][g][period].dataset for g in geos}


def _measure_ds(inp: Inputs, m: dict, geos: Iterable[str]) -> set[str]:
    if m["key"] == "m":
        return {inp.mpi[g].dataset for g in geos}
    return _nas_ds(inp, INDICATOR[m["key"]], geos, m["year"])


def captions(kind: str, f: dict, inp: Inputs) -> dict[str, str]:
    """One caption per picture: "Data: {period}. Source: {short}." with the sources of the values it shows."""
    if kind == "state":
        ry, span = f["rank_year"], f"{f['first']} to {f['latest']}"
        own = _short(_own_datasets(f, inp))
        ranked = [g for g, s in inp.nas["gsdp_current"].items() if ry in s]
        card_geos = [b["geo"] for b in f["card"]["bars"]]
        card_period = " and ".join(dict.fromkeys(sorted({ry, f["latest"]})))
        return {"map": caption(ry, _short(_nas_ds(inp, "gsdp_current", ranked, ry)), boundaries=True),
                "trend": caption(span, own),
                "rank": caption(ry, _short(_nas_ds(inp, "gsdp_current", [b["geo"] for b in f["rank_bars"]], ry))),
                "table": caption(span, own),
                "card": caption(card_period, _short(_own_datasets(f, inp)
                                                    | _nas_ds(inp, "gsdp_current", card_geos, ry)))}
    if kind == "ranking":
        out = {}
        for m in f["measures"]:
            k = m["key"]
            out[f"map:{k}"] = caption(m["year"], _short(_measure_ds(inp, m, m["values"])), boundaries=True)
            out[f"bars:{k}"] = caption(m["year"], _short(_measure_ds(inp, m, [b["geo"] for b in f["bars"][k]])))
        years = " and ".join(dict.fromkeys(m["year"] for m in f["measures"]))
        out["table"] = caption(years, _short(d for m in f["measures"] for d in _measure_ds(inp, m, m["values"])))
        lead = f["measures"][0]
        out["card"] = caption(lead["year"], _short(_measure_ds(inp, lead, [b["geo"] for b in f["card"]["bars"]])))
        return out
    if kind == "calc":
        v = f["values"]
        span = caption(f"{v['first_year']} to {v['last_year']}", _short(f["datasets"]))
        return {"chart": span, "table": span, "card": span}
    raise ValueError(f"unknown page kind {kind!r}")


# --- titles, meta, breadcrumbs, JSON-LD ------------------------------------------------------------------------

def h1(kind: str, f: dict) -> str:
    if kind == "state":
        return f"GDP of {f['name']}"
    if kind == "ranking":
        return "Richest state in India" if _rich(f) else "Poorest state in India"
    if kind == "calc":
        return "Inflation calculator"
    raise ValueError(f"unknown page kind {kind!r}")


def title(kind: str, f: dict) -> str:
    v = f["values"]
    if kind == "state":
        t = f"GDP of {f['name']} {f['latest']}: ₹{v['gsdp_latest_lc']} lakh crore"
    elif kind == "ranking":
        t = (f"Richest state in India by GDP and income per person, {v['year_p']}" if _rich(f) else
             f"Poorest state in India by income per person and poverty, {v['year_p']}")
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
    if kind == "state":
        return f"{_span(f['first'])[0]}/{_span(f['latest'])[1]}"
    if kind == "ranking":
        spans = [_span(m["year"]) for m in f["measures"]]
        return f"{min(s for s, _ in spans)}/{max(e for _, e in spans)}"
    return f"{f['index_json']['first']}/{f['index_json']['latest']}"


def jsonld(kind: str, f: dict, csv_url: str, card_url: str, inp: Inputs) -> dict:
    url = SITE + f["path"]
    name = h1(kind, f)
    creators = dict.fromkeys(CREATOR[d] for d, _ in _credits(f, inp))
    dataset = {
        "@type": "Dataset", "name": title(kind, f).removesuffix(SUFFIX),
        "description": meta_description(f["answer"]["text"]), "url": url,
        "creator": [{"@type": "Organization", "name": c} for c in creators],
        "temporalCoverage": _temporal(kind, f),
        "spatialCoverage": {"@type": "Place", "name": f"{f['name']}, India" if kind == "state" else "India"},
        "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": csv_url},
        "image": card_url, "isAccessibleForFree": True, "creditText": " ".join(sources(f, inp)),
        "dateModified": last_updated(inp, f["obs"]).isoformat(),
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
    return "; ".join(_line(d, f, inp).removeprefix("Source: ").removesuffix(".") for d in ORDER if d in ds)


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
            ds = {d for m in have for d in _measure_ds(inp, m, [r["geo"]])}
            rows.append([r["name"], *cells, _csv_source(f, inp, ds), page])
        return header, rows
    if kind == "calc":
        header = ["year", f"value_of_rs_100_in_{f['values']['last_year']}_prices", "source", "page"]
        src = _csv_source(f, inp, f["datasets"])
        return header, [[r["year"], _plain(r["value_str"]), src, page] for r in f["table"]]
    raise ValueError(f"unknown page kind {kind!r}")


# --- page texts (Ruling P26) -----------------------------------------------------------------------------------
# Headings, ledes, captions, legend headings, aria-labels, chart titles, share-strip titles and subs (printed inside
# downloaded images), contents entries and sibling links, in the approved prototypes' wording (a_atlas.py, r_rank.py,
# t_calc.py, common.py). Every number they print is put in f["values"] here, so the gate can match it.
# Keys named "source", "credit" and "updated_long" hold fixed-wording lines (dates, table numbers): banned phrases only.

CHART_CREDIT = "Chart: IndiCharts, CC BY 4.0."
BOUNDARIES = "Boundaries: Survey of India."
HATCH = "Hatched: no figure."
TOP = 10   # bars in a ranking chart (gsdp.RANK_TOP, ranking.BAR_TOP)


def _lines(f: dict, inp: Inputs, datasets: Iterable[str]) -> str:
    """The page's source lines for the datasets behind one picture, joined as the share image prints them."""
    ds = set(datasets)
    return " ".join(_line(d, f, inp, scope) for d, scope in _credits(f, inp) if d in ds)


def _groups(values: dict[str, float]) -> list[list[float]]:
    """Values per map shade (geo_map._bins, as the map is shaded: quintiles over the units with a value)."""
    bins = _bins(values)
    out: list[list[float]] = [[] for _ in range(5)]
    for g, b in bins.items():
        out[b].append(values[g])
    return [sorted(x) for x in out if x]


def _page_link(page_id: str, kind: str, path: str) -> dict[str, str]:
    name = h1(kind, {"page_id": page_id})
    return {"name": name, "path": path, "label": name}


def _common(f: dict, inp: Inputs) -> dict:
    return {"credit": f"{' '.join(sources(f, inp))} {CHART_CREDIT}",
            "updated_long": fmt.date_long(last_updated(inp, f["obs"]))}


def _toc(*items: tuple[str, str]) -> list[dict[str, str]]:
    return [{"id": i, "label": t} for i, t in items]


def _state_texts(f: dict, inp: Inputs) -> dict:
    from . import gsdp  # gsdp imports this module
    v, name, path = f["values"], f["name"], f["path"]
    first, latest, ry, n = f["first"], f["latest"], f["rank_year"], f["n_rank"]
    page = SITE + path
    in_top = all(b["rank"] <= TOP for b in f["rank_bars"]) and len(f["rank_bars"]) == TOP
    if in_top:
        v["bars_top"] = str(TOP)
    v["lakh_crore_in_trillion"] = "1"   # "1 lakh crore = ₹1 trillion" in the table caption

    ranked = dict(gsdp.ranking(inp, "gsdp_current", ry))
    items = []
    for b, grp in enumerate(_groups(ranked)):
        lo, hi = fmt.lakh_crore(grp[0], 1), fmt.lakh_crore(grp[-1], 1)
        v[f"legend:g:{b}:lo"], v[f"legend:g:{b}:hi"] = lo, hi
        items.append(f"₹{lo}–{hi}")

    top = {r["year"]: r for r in f["table"]}
    trend_h2 = f"{name}’s economy is {v['nominal_multiple']} times its {first} size"
    rank_h2 = (f"{name} is {v['ratio_next']} times the size of {v['runner_up']}" if _geo(f["neighbours"]["above"]) is None
               else f"{name} ranks {v['rank']} of {n} by GSDP")
    own = _own_datasets(f, inp)
    card_ds = own | _nas_ds(inp, "gsdp_current", [b["geo"] for b in f["card"]["bars"]], ry)
    map_ds = _nas_ds(inp, "gsdp_current", ranked, ry)
    rank_ds = _nas_ds(inp, "gsdp_current", [b["geo"] for b in f["rank_bars"]], ry)
    target = SITE + MAP_SHARE_TARGET
    siblings = [{"name": inp.names[g], "path": f"/economy/gsdp/{slugs.slug(g)}/", "label": f"GDP of {inp.names[g]}"}
                for g in (_geo(f["neighbours"]["above"]), _geo(f["neighbours"]["below"])) if g]
    siblings += [_page_link(slugs.RICHEST, "ranking", f"/economy/{slugs.RICHEST}/"),
                 _page_link(slugs.POOREST, "ranking", f"/economy/{slugs.POOREST}/"),
                 _page_link(slugs.CALC, "calc", f"/tools/{slugs.CALC}/")]
    return {
        "toc": _toc(("map", "Map of all states"), ("stand", f"Where {name} stands"), ("card", "Share"),
                    ("trend", f"Trend since {first}"), ("rank", "Rank among states"), ("table", "Year-by-year table"),
                    ("summary", "Summary"), ("method", "Source and method"), ("related", "Related questions")),
        "stand_h2": f"Where {name} stands",
        "map_aria": (f"Map of India by state and UT, shaded by GSDP in {ry}, darker is larger. {name} is shown in red. "
                     f"{HATCH}"),
        "legend": {"h": f"GSDP, {ry}, ₹ lakh crore", "items": items, "nd": "No data"},
        "trend_h2": trend_h2,
        "trend_lede": (f"GSDP, ₹ lakh crore, {first} to {latest}. Solid line: current prices. Dashed line: 2011-12 "
                       f"prices; {v['real_multiple']} times the {first} level, average growth {v['real_cagr']}% a year."),
        "trend_title": f"{name} GSDP, {first} to {latest}",
        "trend_desc": (f"Line chart in lakh crore rupees. At current prices GSDP rose from {top[first]['cur']} to "
                       f"{top[latest]['cur']}; at 2011-12 prices from {top[first]['con']} to {top[latest]['con']}."),
        "trend_unit": "₹ lakh crore",
        "trend_ends": ["current prices", "2011-12 prices"],
        "rank_h2": rank_h2,
        "rank_lede": (f"GSDP at current prices, ₹ lakh crore, {ry}."
                      + (f" The {TOP} largest of {n} states and UTs with a figure." if in_top else "")),
        "rank_all": {"text": f"All {n} ranked", "href": MAP_SHARE_TARGET},
        "bars_aria": (f"Top {TOP} states and UTs by GSDP, {ry}, ₹ lakh crore" if in_top
                      else f"States and UTs by GSDP, {ry}, ₹ lakh crore"),
        "table_h2": f"{name} GSDP by year",
        "table_caption": (f"{name} GSDP by year. Small figure under the 2011-12 prices value: real growth on the "
                          "previous year. 1 lakh crore = ₹1 trillion. Income per person is per-capita NSDP. A dash marks "
                          f"a figure not available. Source: {_short(own)}."),
        "table_cols": ["Year", "GSDP, current (₹ lakh crore)", "GSDP, 2011-12 prices (₹ lakh crore), growth",
                       "Income per person (₹)"],
        "share": {
            "map": {"title": (f"{name}: {v['share_pct']}% of the combined GSDP of the {n} states and UTs with a figure, "
                              f"{ry}"),
                    "sub": f"{name} in red. Darker shade: larger GSDP. {HATCH}", "link": target,
                    "credit": BOUNDARIES, "source": _lines(f, inp, map_ds)},
            "card": {"title": f"GDP of {name}, {latest}: ₹{v['gsdp_latest_lc']} lakh crore", "sub": "",
                     "link": f"{page}#card", "source": _lines(f, inp, card_ds)},
            "trend": {"title": trend_h2,
                      "sub": (f"GSDP, ₹ lakh crore. Solid: current prices. Dashed: 2011-12 prices, inflation removed "
                              f"({v['real_multiple']} times)."),
                      "link": f"{page}#trend", "source": _lines(f, inp, own)},
            "rank": {"title": f"{rank_h2}, {ry}",
                     "sub": ("GSDP at current prices, ₹ lakh crore."
                             + (f" The {TOP} largest state economies." if in_top else "")),
                     "link": target, "source": _lines(f, inp, rank_ds)},
            "table": {"title": f"{name} GSDP by year, {first} to {latest}",
                      "sub": "GSDP in ₹ lakh crore. Income per person (per-capita NSDP) in ₹.",
                      "link": f"{page}#table", "source": _lines(f, inp, own)},
        },
        "siblings": siblings,
        **_common(f, inp),
    }


def _geo(x) -> str | None:
    """A neighbour as state_facts gives it (a geo id) or as the facts command writes it ({geo, name, path})."""
    return x["geo"] if isinstance(x, dict) else x


RANK_LEGEND = {"g": "Darker shade: larger GSDP.", "p": "Darker shade: higher income per person.",
               "m": "Darker shade: higher share."}


def _ranking_texts(f: dict, inp: Inputs) -> dict:
    from . import ranking  # ranking imports this module
    v, ms, path = f["values"], f["measures"], f["path"]
    rich = _rich(f)
    page = SITE + path
    v["rank_first"] = "1"   # "rank, 1 = highest value" in the table caption and its share sub
    legend, bars_h2, lede, aria = {}, {}, {}, {}
    share_map = {"title": {}, "sub": {}, "source": {}}
    share_rank = {"title": {}, "sub": {}, "source": {}}
    for m in ms:
        k, year, n = m["key"], m["year"], len(m["ranked"])
        bars = f["bars"][k]
        lead_name, lead_fig = bars[0]["name"], bars[0]["value_str"]
        word = ranking.WORD[(k, m["lead"])]
        items = []
        for b, grp in enumerate(_groups(m["values"])):
            lo, hi = ranking._bare(m, grp[0]), ranking._bare(m, grp[-1])
            v[f"legend:{k}:{b}:lo"], v[f"legend:{k}:{b}:hi"] = lo, hi
            items.append(lo if lo == hi else f"{lo}–{hi}")
        legend[k] = {"h": f"{m['label']}, {m['unit']}, {year}{LABEL_NOTE.get(k, '')}", "items": items, "nd": "No figure"}
        ends = "lowest" if m["lead"] == "min" else "highest"
        bars_h2[k] = {"g": f"Ten largest economies, {year}", "m": f"Ten highest poverty shares, {year}",
                      "p": f"Ten {ends} incomes per person, {year}"}[k]
        what = {"g": f"GSDP at current prices, ₹ lakh crore, {year}. Ten largest of {n} states and UTs with a figure.",
                "p": (f"Income per person (per-capita net state domestic product, current prices), ₹, {year}. "
                      f"Ten {ends} of {n} states and UTs with a figure."),
                "m": (f"Share of people in multidimensional poverty, %, {year}. Ten highest of {n} states and UTs "
                      "with a figure.")}[k]
        lede[k] = f"{what} Every state is in the table below."
        aria[k] = f"{m['label']} by state and UT, {year}"
        share_map["title"][k] = f"{lead_name} {word[0]}: {lead_fig}, {year}"
        share_map["sub"][k] = f"{lead_name} in red. {RANK_LEGEND[k]} {HATCH}"
        share_map["source"][k] = _lines(f, inp, _measure_ds(inp, m, m["values"]))
        share_rank["title"][k] = f"{word[1]}, {year}: {lead_name} first"
        share_rank["sub"][k] = {"g": "GSDP at current prices, ₹ lakh crore. Ten largest state economies.",
                                "p": f"Income per person, ₹, current prices. Ten {ends}.",
                                "m": "Share of people in multidimensional poverty, %. Ten highest."}[k]
        share_rank["source"][k] = _lines(f, inp, _measure_ds(inp, m, [b["geo"] for b in bars]))
    heads = {"g": lambda m: f"GSDP, {m['year']} (₹ lakh crore)", "p": lambda m: f"Income per person, {m['year']} (₹)",
             "m": lambda m: f"Poverty share, {m['year']} (%)"}
    table_ds = {d for m in ms for d in _measure_ds(inp, m, m["values"])}
    lowest_first = not rich
    return {
        "toc": _toc(("map", "Map of all states"), ("stand", "The two measures"), ("rank", "Ten states and UTs by measure"),
                    ("table", "Table of all states"), ("summary", "Summary"), ("method", "Source and method"),
                    ("related", "Related questions")),
        "stand_h2": "The two measures",
        "map_aria": "Map of India: states shaded by the selected measure; the leader is in red; no-figure areas are hatched.",
        "legend": legend, "bars_h2": bars_h2, "lede": lede, "bars_aria": aria,
        "table_h2": "All states and UTs",
        "table_caption": ("Figure after each value: rank, 1 = highest value."
                          + (" Listed lowest income first." if lowest_first else "")
                          + f" A dash marks a figure not available in this dataset. Source: {_short(table_ds)}."),
        "table_cols": ["State", *(heads[m["key"]](m) for m in ms)],
        "share": {
            "map": {**share_map, "link": page, "credit": BOUNDARIES},
            "rank": {**share_rank, "link": page},
            "table": {"title": f"{h1('ranking', f)}: all states and UTs",
                      "sub": ("Figure after each value: rank, 1 = highest value"
                              + ("; lowest income first. " if lowest_first else ". ")
                              + "A dash marks a figure not available in this dataset."),
                      "link": f"{page}#table", "source": " ".join(sources(f, inp))},
        },
        "siblings": [{"name": x["name"], "path": x["href"], "label": x["text"]} for x in f["links"]],
        **_common(f, inp),
    }


def _calc_texts(f: dict, inp: Inputs) -> dict:
    v, path = f["values"], f["path"]
    first, last = v["first_year"], v["last_year"]
    page = SITE + path
    src = " ".join(sources(f, inp))
    return {
        "toc": _toc(("calc", "Calculator"), ("chart", "Chart"), ("table", "Table"), ("method", "Source and method")),
        "chart_h2": f"Value of ₹100 from {first}, by year",
        "chart_title": f"Value of ₹100 from {first}, by year",
        "chart_desc": f"Line chart in rupees. ₹100 in {first} equals ₹{v[f'chart:{last}']} in {last} prices.",
        "chart_unit": "₹, annual average prices",
        "table_h2": f["table_heading"],
        "table_caption": f"₹100 in each year, in {last} prices. Data: {first} to {last}. Source: {_short(f['datasets'])}.",
        "table_cols": ["Year", f"Value in {last} (₹)"],
        "share": {
            "chart": {"title": f"₹100 in {first} is worth ₹{v['chart_end']} in {last} prices",
                      "sub": f"Annual average prices, {first}–{last}.", "link": page, "source": src},
            "table": {"title": f["table_heading"], "sub": f"Consumer Price Index, all-India, {first} onward.",
                      "link": f"{page}#table", "source": src},
        },
        "siblings": [_page_link(slugs.RICHEST, "ranking", f"/economy/{slugs.RICHEST}/"),
                     _page_link(slugs.POOREST, "ranking", f"/economy/{slugs.POOREST}/")],
        **_common(f, inp),
    }


def texts_for(kind: str, f: dict, inp: Inputs) -> dict:
    """The page's texts (see the section comment); adds the numbers they print to f["values"]."""
    build = {"state": _state_texts, "ranking": _ranking_texts, "calc": _calc_texts}.get(kind)
    if build is None:
        raise ValueError(f"unknown page kind {kind!r}")
    return build(f, inp)
