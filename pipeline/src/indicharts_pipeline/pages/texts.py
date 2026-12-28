"""Page texts (Ruling P26): headings, ledes, captions, legend headings, aria-labels, chart titles, share-strip titles
and subs (printed inside downloaded images), contents entries and sibling links.

Wording is copied from the approved prototypes (site/prototype/options/a_atlas.py, r_rank.py, t_calc.py, common.py);
every figure, year and name comes from the facts, and every number a text prints is put in f["values"] here, so the
gate can match it. Fixed-wording keys (gate.TEXTS_FIXED: source and credit lines, the date, table captions and the
table share sub-title) carry no data figures and are read for banned phrases only.
"""
from datetime import date

from . import baseyear, fmt, gsdp, income, ranking, slugs, text
from .geo_map import bins
from .load import Inputs, last_updated
from .maplabels import LABEL_NOTE

CHART_CREDIT = "Chart: IndiCharts, CC BY 4.0."
BOUNDARIES = "Boundaries: Survey of India."
HATCH = "Hatched: no figure."
MAP_HINT = "Select a state to open its page."   # under every map whose states are links
MAP_HINT_PART = "Select a state to see its figure."   # income maps, until every income page is released


def _groups(values: dict[str, float]) -> list[list[float]]:
    """Values per map shade (geo_map.bins, as the map is shaded: quintiles over the units with a value)."""
    out: list[list[float]] = [[] for _ in range(5)]
    for g, b in bins(values).items():
        out[b].append(values[g])
    return [sorted(x) for x in out if x]


def _page_link(page_id: str, kind: str, path: str, measure: str | None = None) -> dict[str, str]:
    name = text.h1(kind, {"page_id": page_id, "measure": measure})
    return {"name": name, "path": path, "label": name}


def _state_link(kind: str, inp: Inputs, geo: str, path: str) -> dict[str, str]:
    return {"name": inp.names[geo], "path": path, "label": text.h1(kind, {"name": inp.names[geo]})}


def _statewise_links(*measures: str) -> list[dict[str, str]]:
    """The state-by-year tables of these measures."""
    return [_page_link(f"statewise-{m}", "statewise", text.STATEWISE[m], m) for m in measures]


def _hub_links() -> list[dict[str, str]]:
    return [_page_link(slugs.RICHEST, "ranking", f"/economy/{slugs.RICHEST}/"),
            _page_link(slugs.POOREST, "ranking", f"/economy/{slugs.POOREST}/"),
            _page_link(slugs.CALC, "calc", f"/tools/{slugs.CALC}/")]


def _all_states(f: dict, inp: Inputs) -> dict:
    """The block near the foot of every content page: each state page, alphabetically, the page's own state without
    an address (shown as plain text). The count it prints is put in f["values"]."""
    geos = sorted(gsdp.ranked_units(inp), key=lambda g: inp.names[g])
    f["values"]["all_states_n"] = str(len(geos))
    # an income page lists the income pages, once every state has one
    what, path_of = (("Per capita income", income.page_path) if (f.get("kind") == "income" or f.get("measure") == "p") and income.all_released(inp) else
                     ("GDP", gsdp.page_path))
    paths = {g: path_of(inp, g) for g in geos}
    return {"h2": f"{what} of {len(geos)} states and union territories",
            "items": [{"name": inp.names[g], "path": None if paths[g] == f["path"] else paths[g]} for g in geos]}


def _common(f: dict, inp: Inputs) -> dict:
    return {"credit": f"{' '.join(text.sources(f, inp))} {CHART_CREDIT}",
            "updated_long": fmt.date_long(last_updated(inp, f["obs"])), "all_states": _all_states(f, inp)}


def _toc(*items: tuple[str, str]) -> list[dict[str, str]]:
    return [{"id": i, "label": t} for i, t in items]


def new_base_texts(f: dict, inp: Inputs) -> dict | None:
    """The section with the state's own figures on the 2022-23 base, or None. Each figure is as published; the
    2011-12 figure of the same year stands beside it, and nothing here feeds a rank, a chart or the answer."""
    nb = inp.new_base.get(f["geo"])
    if nb is None:
        return None
    v, name = f["values"], f["name"]
    cur, con, pc = (nb.series[f"{i}_2022_23"] for i in ("gsdp_current", "gsdp_constant", "pcnsdp_current"))
    old = inp.nas["gsdp_current"][f["geo"]]
    years = sorted(cur)
    last = years[-1]
    rows = []
    for y in reversed(years):
        cells = [fmt.lakh_crore(cur[y].value), fmt.lakh_crore(old[y].value) if y in old else "—", fmt.indian(pc[y].value)]
        v.update({f"new_base:{y}:{i}": c for i, c in enumerate(cells) if c != "—"})
        rows.append({"year": y, "status": cur[y].status.replace("-", " "), "cells": cells})
    growth = (con[last].value / con[years[-2]].value - 1) * 100
    v["new_base:growth"] = fmt.one(growth).lstrip(fmt.MINUS)
    against = (f"against ₹{rows[0]["cells"][1]} lakh crore on the 2011-12 base" if last in old else
               f"a year the 2011-12 base series does not cover (it ends in {max(old)})")
    return {
        "h2": f"{name} GDP on the new base year, {years[0]}",
        "lede": (f"The state government has published its own GSDP on the new base: ₹{rows[0]["cells"][0]} lakh crore in {last} at "
                 f"current prices, {against}. Real growth in {last} on the new base was "
                 f"{'' if growth >= 0 else fmt.MINUS}{v['new_base:growth']}%."),
        "cols": ["Year", "New base, ₹ lakh crore", "2011-12 base, ₹ lakh crore", "Income per person, new base, ₹"],
        "rows": rows,
        "apart": ("The two lakh crore columns are GSDP at current prices. The rank, charts and growth rates elsewhere on this page use "
                  "only the 2011-12 base, the one base on which every state can be compared."),
        "source": f"Source: {nb.publisher}, {fmt.date_long(nb.published)} (2022-23 base); {text.short(text.own_datasets(f, inp))} (2011-12 base).",
    }


def _state_texts(f: dict, inp: Inputs) -> dict:
    v, name, path = f["values"], f["name"], f["path"]
    first, latest, ry, n = f["first"], f["latest"], f["rank_year"], f["n_rank"]
    since, span = f["since"], "nominal_multiple" in v   # the growth span (J&K: from 2019-20); none if too short
    page = text.SITE + path
    n_bars = len(f["rank_bars"])
    in_top = all(b["rank"] <= n_bars for b in f["rank_bars"])   # the largest units, not the top 9 and the state
    if in_top:
        v["bars_top"] = str(n_bars)

    ranked = dict(gsdp.ranking(inp, "gsdp_current", ry))
    groups = _groups(ranked)
    bounds = [[fmt.lakh_crore(g[0], 1), fmt.lakh_crore(g[-1], 1)] for g in groups]
    for b in range(len(groups) - 1):   # two shades must not share a printed bound: show those two with 2 dp
        if bounds[b][1] == bounds[b + 1][0]:
            bounds[b][1], bounds[b + 1][0] = fmt.lakh_crore(groups[b][-1]), fmt.lakh_crore(groups[b + 1][0])
    items = []
    for b, (lo, hi) in enumerate(bounds):
        v[f"legend:g:{b}:lo"], v[f"legend:g:{b}:hi"] = lo, hi
        items.append(f"₹{lo}–{hi}")

    top = {r["year"]: r for r in f["table"]}
    trend_h2 = (f"{fmt.poss(name, '’')} economy is {v['nominal_multiple']} times its {since} size" if span
                else f"{name} GSDP, {first} to {latest}")
    rank_h2 = (f"{name} is {v['ratio_next']} times the size of {v['runner_up']}" if _geo(f["neighbours"]["above"]) is None
               else f"{name} ranks {v['rank']} of {n} by GSDP")
    own = text.own_datasets(f, inp)
    card_ds = own | text.nas_datasets(inp, "gsdp_current", [b["geo"] for b in f["card"]["bars"]], ry)
    map_ds = text.nas_datasets(inp, "gsdp_current", ranked, ry)
    rank_ds = text.nas_datasets(inp, "gsdp_current", [b["geo"] for b in f["rank_bars"]], ry)
    target = text.SITE + text.STATEWISE["g"]
    new_base = new_base_texts(f, inp)
    siblings = [{"name": inp.names[g], "path": f"/economy/gsdp/{slugs.slug(g)}/", "label": f"GDP of {inp.names[g]}"}
                for g in (_geo(f["neighbours"]["above"]), _geo(f["neighbours"]["below"])) if g]
    if income.page_path(inp, f["geo"]):
        siblings.insert(0, _state_link("income", inp, f["geo"], income.page_path(inp, f["geo"])))
    siblings += _hub_links()
    return {
        "toc": _toc(("map", "Map of all states"), ("stand", f"Where {name} stands"), ("card", "Share"),
                    ("trend", f"Trend since {first}"), ("rank", "Rank among states"), ("table", "Year-by-year table"),
                    *([("new-base", "New base year figures")] if new_base else []),
                    ("summary", "Summary"), ("method", "Source and method"), ("related", "Related questions")),
        **({"new_base": new_base} if new_base else {}),
        "stand_h2": f"Where {name} stands",
        "map_hint": MAP_HINT,
        "map_aria": (f"Map of India by state and UT, shaded by GSDP in {ry}, darker is larger. {name} is shown in red. "
                     f"{HATCH}"),
        "legend": {"h": f"GSDP, {ry}, ₹ lakh crore", "items": items, "nd": "No data"},
        "trend_h2": trend_h2,
        "trend_lede": (f"GSDP, ₹ lakh crore, {first} to {latest}. Solid line: current prices. Dashed line: 2011-12 "
                       + (f"prices; {v['real_multiple']} times the {since} level, average growth {v['real_cagr']}% a "
                          "year." if span else "prices.")),
        "trend_title": f"{name} GSDP, {first} to {latest}",
        "trend_desc": (f"Line chart in lakh crore rupees. At current prices GSDP rose from {top[first]['cur']} to "
                       f"{top[latest]['cur']}; at 2011-12 prices from {top[first]['con']} to {top[latest]['con']}."),
        "trend_unit": "₹ lakh crore",
        "trend_ends": ["current prices", "2011-12 prices"],
        "rank_h2": rank_h2,
        "rank_lede": (f"GSDP at current prices, ₹ lakh crore, {ry}."
                      + (f" The {n_bars} largest of {n} states and UTs with a figure." if in_top else "")),
        "rank_all": {"text": f"All {n} ranked", "href": text.STATEWISE["g"]},
        "bars_aria": (f"Top {n_bars} states and UTs by GSDP, {ry}, ₹ lakh crore" if in_top
                      else f"States and UTs by GSDP, {ry}, ₹ lakh crore"),
        "table_h2": f"{name} GSDP by year",
        "table_caption": (f"{name} GSDP by year. Small figure with the 2011-12 prices value: real growth on the "
                          "previous year. 1 lakh crore = ₹1 trillion. Income per person is per-capita NSDP. A dash marks "
                          f"a figure not available. Source: {text.short(own)}."),
        "table_cols": ["Year", "GSDP, current (₹ lakh crore)", "GSDP, 2011-12 prices (₹ lakh crore), growth",
                       "Income per person (₹)"],
        "share": {
            "map": {"title": (f"{name}: {v['share_pct']}% of the combined GSDP of the {n} states and UTs with a figure, "
                              f"{ry}"),
                    "sub": f"{name} in red. Darker shade: larger GSDP. {HATCH}", "link": target,
                    "credit": BOUNDARIES, "source": text.lines_for(f, inp, map_ds)},
            "card": {"title": f"GDP of {name}, {latest}: ₹{v['gsdp_latest_lc']} lakh crore", "sub": "",
                     "link": f"{page}#card", "source": text.lines_for(f, inp, card_ds)},
            "trend": {"title": trend_h2,
                      "sub": ("GSDP, ₹ lakh crore. Solid: current prices. Dashed: 2011-12 prices, inflation removed"
                              + (f" ({v['real_multiple']} times since {since})." if since != first and span else
                                 f" ({v['real_multiple']} times)." if span else ".")),
                      "link": f"{page}#trend", "source": text.lines_for(f, inp, own)},
            "rank": {"title": f"{rank_h2}, {ry}",
                     "sub": ("GSDP at current prices, ₹ lakh crore."
                             + (f" The {n_bars} largest state economies." if in_top else "")),
                     "link": target, "source": text.lines_for(f, inp, rank_ds)},
            "table": {"title": f"{name} GSDP by year, {first} to {latest}",
                      "sub": "GSDP in ₹ lakh crore. Income per person (per-capita NSDP) in ₹.",
                      "link": f"{page}#table", "source": text.lines_for(f, inp, own)},
        },
        "siblings": siblings,
        **_common(f, inp),
    }


def _geo(x) -> str | None:
    """A neighbour as state_facts gives it (a geo id) or as the facts command writes it ({geo, name, path})."""
    return x["geo"] if isinstance(x, dict) else x


def _versus_h2(f: dict) -> str:
    """The finding of the comparison chart: the state against its neighbours, or its rank where it has none."""
    name, v, n, beaten, total = f["name"], f["values"], f["n_rank"], f["beaten"], len(f["around"])
    if f["by_rank"]:
        return f"{name} ranks {v['rank']} of {n} by income per person"
    word = "higher" if beaten else "lower"
    if total == 1 and not f["no_figure"]:
        return f"{name} has a {word} income per person than its neighbour {f['around'][0]}"
    figure = " with a figure" if f["no_figure"] else ""
    if beaten in (0, total):
        return f"{name} has a {word} income per person than all its neighbours{figure}"
    return f"{name} has a higher income per person than {beaten} of its {total} neighbours{figure}"


def _income_texts(f: dict, inp: Inputs) -> dict:
    v, name, ry, n = f["values"], f["name"], f["rank_year"], f["n_rank"]
    first, latest, since = f["first"], f["latest"], f["since"]
    poss, page = fmt.poss(name, "’"), text.SITE + f["path"]
    ranked = dict(gsdp.ranking(inp, "pcnsdp_current", ry))
    items = []
    for b, grp in enumerate(_groups(ranked)):
        v[f"legend:p:{b}:lo"], v[f"legend:p:{b}:hi"] = fmt.indian(grp[0]), fmt.indian(grp[-1])
        items.append(f"₹{fmt.indian(grp[0])}–{fmt.indian(grp[-1])}")
    top = {r["year"]: r for r in f["table"]}
    grew = f["stand"][2]["figure"].startswith("+")
    trend_h2 = (f"{poss} income per person {'grew' if grew else 'fell'} {v['real_total_n']}% after inflation since {since}")
    rank_h2 = _versus_h2(f)
    who = f"{name} and the places next to it in rank" if f["by_rank"] else f"{name} and its neighbour{'s' if len(f['around']) > 1 else ''}"
    gap = f" {text._and(f['no_figure'])} {'has' if len(f['no_figure']) == 1 else 'have'} no figure." if f["no_figure"] else ""
    own, every = text.own_datasets(f, inp), text.nas_datasets(inp, "pcnsdp_current", ranked, ry)
    own_src, all_src = text.lines_for(f, inp, own), text.lines_for(f, inp, every)
    near = [b["geo"] for b in f["rank_bars"] if b["geo"] in ranked and not b["is_self"]]
    siblings = [_state_link("state", inp, f["geo"], gsdp.page_path(inp, f["geo"]))]
    siblings += [_state_link("income", inp, g, income.page_path(inp, g)) for g in near if income.page_path(inp, g)]
    return {
        "toc": _toc(("map", "Map of all states"), ("stand", f"Where {name} stands"), ("card", "Share"),
                    ("trend", f"Trend since {first}"), ("rank", "Compared with others"), ("table", "Year-by-year table"),
                    ("summary", "Summary"), ("differ", "Why figures differ"), ("method", "Source and method"),
                    ("related", "Related questions")),
        "stand_h2": f"Where {name} stands", "map_hint": MAP_HINT if income.all_released(inp) else MAP_HINT_PART,
        "map_aria": (f"Map of India by state and UT, shaded by per capita income in {ry}, darker is higher. {name} is "
                     f"shown in red. {HATCH}"),
        "legend": {"h": f"Per capita income, {ry}, ₹{LABEL_NOTE['p']}", "items": items, "nd": "No data"},
        "trend_h2": trend_h2,
        "trend_lede": (f"Per capita income, ₹ thousand a year, {first} to {latest}. Solid line: current prices. Dashed line: "
                       "2011-12 prices, inflation removed."),
        "trend_title": f"{name} per capita income, {first} to {latest}",
        "trend_desc": (f"Line chart in thousand rupees a year. At current prices it went from ₹{top[first]['cur']} to "
                       f"₹{top[latest]['cur']}; at 2011-12 prices from ₹{top[first]['con']} to ₹{top[latest]['con']}."),
        "trend_unit": "₹ thousand", "trend_ends": ["current prices", "2011-12 prices"],
        "rank_h2": rank_h2,
        "rank_lede": (f"Income per person in ₹ a year, {ry}, at current prices: {who}. {f['rank_bars'][0]['name'].removesuffix(' (highest)')} has the "
                      f"highest income of all {n} states and UTs.{gap}"),
        "rank_all": {"text": f"All {n} ranked", "href": text.STATEWISE["p"]},
        "bars_aria": f"Per capita income of {who}, {ry}, ₹",
        "table_h2": f"{name} per capita income by year",
        "table_caption": (f"{name} per capita income (per-capita NSDP) by year. Small figure with the 2011-12 prices value: "
                          f"real growth on the previous year. Rank: 1 = highest, given where all {n} have a figure. "
                          f"Source: {text.short(own)}."),
        "table_cols": ["Year", "Current prices (₹)", "2011-12 prices (₹), growth", "Rank"],
        "differ_h2": "Why other figures differ",
        "differ": [
            ["GSDP per person", ("Higher than the figure here: GSDP is counted before the wear of machines and buildings "
                                 "(depreciation) is taken off, and NSDP, used on this page, after it.")],
            ["2011-12 prices", (f"With inflation removed, the {latest} figure for {name} is ₹{v['con_latest']}, against "
                                f"₹{v['latest']} at current prices.")],
            ["Budget projections", "State budgets project years that have not been measured yet. This page shows none."],
            ["Household income", ("Surveys ask households what they earn or spend. Per capita income is output divided by "
                                  "the population, so it does not show what a typical person earns.")],
        ],
        "share": {
            "map": {"title": f"{name} ranks {v['rank']} of {n} by per capita income, {ry}",
                    "sub": f"{name} in red. Darker shade: higher income per person. {HATCH}",
                    "link": text.SITE + text.STATEWISE["p"], "credit": BOUNDARIES, "source": all_src},
            "card": {"title": f"Per capita income of {name}, {latest}: ₹{v['latest']}", "sub": "", "link": f"{page}#card",
                     "source": all_src},
            "trend": {"title": trend_h2, "sub": ("Per capita income, ₹ thousand. Solid: current prices. Dashed: 2011-12 "
                                                 "prices, inflation removed."), "link": f"{page}#trend", "source": own_src},
            "rank": {"title": f"{rank_h2}, {ry}", "sub": "Per capita income in ₹, at current prices.",
                     "link": f"{page}#rank", "source": all_src},
            "table": {"title": f"{name} per capita income by year, {first} to {latest}",
                      "sub": f"₹ a year. Rank: 1 = highest of {n} states and UTs.", "link": f"{page}#table",
                      "source": own_src},
        },
        "siblings": siblings + _hub_links(),
        **_common(f, inp),
    }


RANK_LEGEND = {"g": "Darker shade: larger GSDP.", "p": "Darker shade: higher income per person.",
               "m": "Darker shade: higher share."}


def _ranking_texts(f: dict, inp: Inputs) -> dict:
    v, ms, path = f["values"], f["measures"], f["path"]
    rich = text.is_richest(f)
    page = text.SITE + path
    legend, bars_h2, lede, aria = {}, {}, {}, {}
    share_map = {"title": {}, "sub": {}, "source": {}}
    share_rank = {"title": {}, "sub": {}, "source": {}}
    for m in ms:
        k, year, n = m["key"], m["year"], len(m["ranked"])
        bars = f["bars"][k]
        lead_name, lead_fig = bars[0]["name"], ranking.show(m, bars[0]["value"])
        word = ranking.WORD[(k, m["lead"])]
        items = []
        for b, grp in enumerate(_groups(m["values"])):
            lo, hi = ranking.bare(m, grp[0]), ranking.bare(m, grp[-1])
            v[f"legend:{k}:{b}:lo"], v[f"legend:{k}:{b}:hi"] = lo, hi
            items.append(lo if lo == hi else f"{lo}–{hi}")
        legend[k] = {"h": f"{m['label']}, {m['unit']}, {year}{LABEL_NOTE.get(k, '')}", "items": items, "nd": "No figure"}
        ends = "lowest" if m["lead"] == "min" else "highest"
        # the unit once, in the heading; each bar prints its bare number (owner review 2026-12-23)
        bars_h2[k] = {"g": f"Ten largest economies, {year}", "m": f"Ten highest poverty shares, {year}",
                      "p": f"Ten {ends} incomes per person, {year}"}[k] + f", {ranking.HEAD_UNIT[k]}"
        what = {"g": f"GSDP at current prices, ₹ lakh crore, {year}. Ten largest of {n} states and UTs with a figure.",
                "p": (f"Income per person (per-capita net state domestic product, current prices), ₹, {year}. "
                      f"Ten {ends} of {n} states and UTs with a figure."),
                "m": (f"Share of people in multidimensional poverty, %, {year}. Ten highest of {n} states and UTs "
                      "with a figure.")}[k]
        lede[k] = f"{what} Every state is in the table below."
        aria[k] = f"{m['label']} by state and UT, {year}"
        share_map["title"][k] = f"{lead_name} {word[0]}: {lead_fig}, {year}"
        share_map["sub"][k] = f"{lead_name} in red. {RANK_LEGEND[k]} {HATCH}"
        share_map["source"][k] = text.lines_for(f, inp, text.measure_datasets(inp, m, m["values"]))
        share_rank["title"][k] = f"{word[1]}, {year}: {lead_name} first"
        share_rank["sub"][k] = {"g": "GSDP at current prices, ₹ lakh crore. Ten largest state economies.",
                                "p": f"Income per person, ₹, current prices. Ten {ends}.",
                                "m": "Share of people in multidimensional poverty, %. Ten highest."}[k]
        share_rank["source"][k] = text.lines_for(f, inp, text.measure_datasets(inp, m, [b["geo"] for b in bars]))
    heads = {"g": lambda m: f"GSDP, {m['year']} (₹ lakh crore)", "p": lambda m: f"Income per person, {m['year']} (₹)",
             "m": lambda m: f"Poverty share, {m['year']} (%)"}
    table_ds = {d for m in ms for d in text.measure_datasets(inp, m, m["values"])}
    lowest_first = not rich
    return {
        "toc": _toc(("map", "Map of all states"), ("stand", "The two measures"), ("rank", "Ten states and UTs by measure"),
                    ("table", "Table of all states"), ("summary", "Summary"), ("method", "Source and method"),
                    ("related", "Related questions")),
        "stand_h2": "The two measures",
        "map_hint": MAP_HINT,
        "map_aria": "Map of India: states shaded by the selected measure; the leader is in red; no-figure areas are hatched.",
        "legend": legend, "bars_h2": bars_h2, "lede": lede, "bars_aria": aria,
        "table_h2": "All states and UTs",
        "table_caption": ("Figure after each value: rank, 1 = highest value."
                          + (" Listed lowest income first." if lowest_first else "")
                          + f" A dash marks a figure not available in this dataset. Source: {text.short(table_ds)}."),
        "table_cols": ["State", *(heads[m["key"]](m) for m in ms)],
        "share": {
            "map": {**share_map, "link": page, "credit": BOUNDARIES},
            "rank": {**share_rank, "link": page},
            "table": {"title": f"{text.h1('ranking', f)}: all states and UTs",
                      "sub": ("Figure after each value: rank, 1 = highest value"
                              + ("; lowest income first. " if lowest_first else ". ")
                              + "A dash marks a figure not available in this dataset."),
                      "link": f"{page}#table", "source": " ".join(text.sources(f, inp))},
        },
        "siblings": [*_statewise_links("g", "p"),
                     *({"name": x["name"], "path": x["href"], "label": x["text"]} for x in f["links"])],
        **_common(f, inp),
    }


def _statewise_texts(f: dict, inp: Inputs) -> dict:
    v, m, ry, first = (f[k] for k in ("values", "measure", "rank_year", "first"))
    gdp, page, title = m == "g", text.SITE + f["path"], text.h1("statewise", f)
    ranked = dict(gsdp.ranking(inp, text.INDICATOR[m], ry))
    bare = (lambda x: fmt.lakh_crore(x)) if gdp else fmt.indian
    items = []
    for b, grp in enumerate(_groups(ranked)):
        v[f"legend:{m}:{b}:lo"], v[f"legend:{m}:{b}:hi"] = bare(grp[0]), bare(grp[-1])
        items.append(f"₹{bare(grp[0])}–{bare(grp[-1])}")
    bars, src = f["bars"]["growth"], " ".join(text.sources(f, inp))
    what, unit = ("GSDP", "₹ lakh crore") if gdp else ("Per capita income", "₹")
    v["n_bars"] = str(len(bars))
    top = bars[0]["name"]
    rank_h2 = (f"{fmt.poss(top, '’')} economy grew fastest after inflation" if gdp else
               f"Income per person grew fastest in {top} after inflation")
    grew = f"Average growth a year from {first} to {ry}, with inflation removed"
    other = "p" if gdp else "g"
    return {
        "toc": _toc(("map", "Map of all states"), ("stand", "Key figures"), ("table", "Table by state and year"),
                    ("rank", "Fastest growing"), ("summary", "Summary"), ("method", "Source and method"),
                    ("related", "Related questions")),
        "stand_h2": "Key figures", "map_hint": MAP_HINT if gdp or income.all_released(inp) else MAP_HINT_PART,
        "map_aria": f"Map of India by state and UT, shaded by {'GSDP' if gdp else 'per capita income'} in {ry}, darker is higher. {HATCH}",
        "legend": {"h": f"{what}, {ry}, {unit}{LABEL_NOTE.get(m, '')}", "items": items, "nd": "No data"},
        "table_h2": f"{'GDP' if gdp else 'Per capita income'} by state and year, {unit}",
        "table_lede": f"Listed by {ry} rank, latest year first. Scroll the table sideways for earlier years.",
        "table_caption": (f"{what} at current prices, {unit}. Rank: 1 = highest in {ry}, the latest year with a figure for "
                          f"every state and UT listed. A dash marks a figure not available. Source: {text.short(f['datasets'])}."),
        "table_cols": ["State", "Rank", *f["years"]],
        "rank_h2": rank_h2, "rank_lede": f"{grew}. The {v['n_bars']} fastest of {v['n_over']} states and UTs.",
        "bars_aria": f"{grew}: the {v['n_bars']} fastest states and UTs",
        "share": {
            "map": {"title": f"{'GDP' if gdp else 'Per capita income'} by state, {ry}",
                    "sub": f"Darker shade: {'larger GSDP' if gdp else 'higher income per person'}. {HATCH}", "link": page,
                    "credit": BOUNDARIES, "source": src},
            "rank": {"title": f"{rank_h2}, {first} to {ry}", "sub": f"{grew}.", "link": f"{page}#rank", "source": src},
            "table": {"title": f"{title}, by year", "sub": f"{what} at current prices, {unit}. Rank: {ry}.",
                      "link": f"{page}#table", "source": src},
        },
        "siblings": [*_statewise_links(other), *(_base_year_links(inp) if gdp else []), *_hub_links()],
        **_common(f, inp),
    }


def _base_year_links(inp: Inputs) -> list[dict[str, str]]:
    return [_page_link(baseyear.PAGE_ID, "baseyear", text.BASE_YEAR)] if inp.base_status else []


def _baseyear_texts(f: dict, inp: Inputs) -> dict:
    v, page, on = f["values"], text.SITE + f["path"], fmt.date_long(date.fromisoformat(f["checked"]))
    src, sites = " ".join(text.sources(f, inp)), "Source: state government websites."
    count = {s: f"{label} ({v[f'n:{s}']})" for s, (label, _) in baseyear.STATUS.items()}
    what = "Change in GSDP at current prices when the same year is measured on the 2022-23 base instead of 2011-12."
    return {
        "toc": _toc(("map", "Map of all states"), ("stand", "Key figures"), ("rank", "What changed"),
                    ("table", "Old and new figures"), ("status", "Which states have moved"), ("summary", "Summary"),
                    ("about", "What a base year does"), ("method", "Source and method"), ("related", "Related questions")),
        "stand_h2": "Key figures", "map_hint": MAP_HINT,
        "map_aria": f"Map of India by state and UT, shaded by whether state GDP is published on the 2022-23 base, {on}.",
        "legend": {"h": f"State GDP on the 2022-23 base, {on}", "items": [count[s] for s, (_, k) in baseyear.STATUS.items() if k is not None],
                   "shades": [k for _, k in baseyear.STATUS.values() if k is not None], "nd": count["unread"]},
        "rank_h2": f["finding"], "rank_lede": what, "bars_aria": what,
        "table_h2": "Old and new figures, ₹ crore",
        "table_caption": f"GSDP at current prices, ₹ crore. A dash marks a figure not available. Source: {text.short(f['datasets'])}.",
        "table_cols": ["State and year", "2022-23 base", "2011-12 base", "Change"],
        "status_h2": "Which states have moved", "status_cols": ["State or UT", f"Status on {on}"],
        "about_h2": "What a base year does",
        "about": [
            ["Base year", "The year whose prices are used to measure real growth. In that year, GDP at current prices and real GDP are equal."],
            ["Why current-price GDP moves too", "A new series also brings new data sources and methods, so figures at current prices change as well."],
            ["Why the two are not mixed", "Growth from an old-base year to a new-base year would mix the change in the economy with the change in method."]],
        "share": {
            "map": {"title": "Which states have GDP on the 2022-23 base", "sub": "Darkest: published. Hatched: no state GDP page could be read.",
                    "link": page, "credit": BOUNDARIES, "source": sites},
            "rank": {"title": f["finding"], "sub": "GSDP at current prices, 2022-23 base against 2011-12 base, same year.",
                     "link": f"{page}#rank", "source": src},
            "table": {"title": "State GDP on the old and new base year", "sub": "GSDP at current prices, ₹ crore.",
                      "link": f"{page}#table", "source": src},
        },
        "siblings": [*_statewise_links("g", "p"), *_hub_links()],
        **_common(f, inp),
    }


def _calc_texts(f: dict, inp: Inputs) -> dict:
    v, path = f["values"], f["path"]
    first, last = v["first_year"], v["last_year"]
    page = text.SITE + path
    src = " ".join(text.sources(f, inp))
    return {
        "toc": _toc(("calc", "Calculator"), ("chart", "Chart"), ("table", "Table"), ("method", "Source and method")),
        "chart_h2": f"Value of ₹100 from {first}, by year",
        "chart_title": f"Value of ₹100 from {first}, by year",
        "chart_desc": f"Line chart in rupees. ₹100 in {first} equals ₹{v[f'chart:{last}']} in {last} prices.",
        "chart_unit": "₹, annual average prices",
        "table_h2": f["table_heading"],
        "table_caption": f"₹100 in each year, in {last} prices. Data: {first} to {last}. Source: {text.short(f['datasets'])}.",
        "table_cols": ["Year", f"Value in {last} (₹)"],
        "share": {
            "chart": {"title": f"₹100 in {first} is worth ₹{v['chart_end']} in {last} prices",
                      "sub": f"Annual average prices, {first}–{last}.", "link": page, "source": src},
            "table": {"title": f["table_heading"], "sub": f"Consumer Price Index, all-India, {first} onward.",
                      "link": f"{page}#table", "source": src},
        },
        "siblings": [_page_link(slugs.RICHEST, "ranking", f"/economy/{slugs.RICHEST}/"),
                     _page_link(slugs.POOREST, "ranking", f"/economy/{slugs.POOREST}/"), *_statewise_links("g", "p")],
        **_common(f, inp),
    }


def texts_for(kind: str, f: dict, inp: Inputs) -> dict:
    """The page's texts (see the section comment); adds the numbers they print to f["values"]."""
    build = {"state": _state_texts, "income": _income_texts, "ranking": _ranking_texts,
             "statewise": _statewise_texts, "baseyear": _baseyear_texts, "calc": _calc_texts}.get(kind)
    if build is None:
        raise ValueError(f"unknown page kind {kind!r}")
    return build(f, inp)
