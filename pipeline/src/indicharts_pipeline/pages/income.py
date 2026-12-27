"""Facts for the "Per capita income of {state}" pages (spec 2026-12-27): per-capita net state domestic product.

The page shares its layout with the GDP page, so the facts use the same keys (stand, trend, rank_bars, table, card).
A rank is given only for a year in which every ranked unit has a figure. `values` holds every printed number, as in
gsdp.py. RELEASED lists the pages that are written; the others exist in the tests only, until the owner releases them.
"""
from itertools import pairwise

from . import fmt, gsdp, neighbours, slugs, text
from .load import Inputs, Obs

# LGD codes: the 16 most searched states first (Bihar was the owner's review page), then the others
BATCH_1 = ("10", "9", "24", "27", "29", "32", "6", "19", "7", "33", "36", "8", "23", "3", "28", "21")
BATCH_2 = ("1", "2", "4", "5", "11", "12", "14", "15", "16", "17", "18", "20", "22", "30", "34", "35")
RELEASED = BATCH_1 + BATCH_2
CUR, CON = "pcnsdp_current", "pcnsdp_constant"


def page_path(inp: Inputs, geo: str) -> str | None:
    """The address of a unit's income page; None while it is not released."""
    return f"/economy/per-capita-income/{slugs.slug(geo)}/" if geo in RELEASED and inp.nas[CUR].get(geo) else None


def all_released(inp: Inputs) -> bool:
    return all(page_path(inp, g) for g, s in inp.nas[CUR].items() if s)


def _moved(v: float, up: str, down: str) -> str:
    """ "rose **8.1%**" or "fell **2.0%**": never a signed fall."""
    return f"{down if v < 0 else up} **{abs(v):.1f}%**"


def _times(r: float) -> str:
    """A ratio with one decimal, or two where one would read as "1.0 times"."""
    return f"{r:.2f}" if r < 1.1 else f"{r:.1f}"


def state_facts(inp: Inputs, geo: str) -> dict:
    name, poss = inp.names[geo], fmt.poss(inp.names[geo])
    cur_o, con_o = inp.nas[CUR].get(geo, {}), inp.nas[CON].get(geo, {})
    cur, con = ({y: o.value for y, o in s.items()} for s in (cur_o, con_o))
    years = sorted(cur)
    if len(years) < 3 or set(years) != set(con):
        raise ValueError(f"geo {geo} ({name}): needs three years of per-capita NSDP at both prices, has {years}")
    if any(gsdp._prev_fy(b) != a for a, b in pairwise(years)):
        raise ValueError(f"geo {geo} ({name}): a year is missing between {years[0]} and {years[-1]}")
    first, prev, latest = years[0], years[-2], years[-1]
    growth = {b: (con[b] / con[a] - 1) * 100 for a, b in pairwise(years)}
    nominal = (cur[latest] / cur[prev] - 1) * 100

    units = {g for g, s in inp.nas[CUR].items() if s}
    n = len(units)
    ry = gsdp.rank_year(inp, CUR, units)
    ranked = gsdp.ranking(inp, CUR, ry)
    order = [g for g, _ in ranked]
    vals = dict(ranked)
    rank_in = {y: [g for g, _ in gsdp.ranking(inp, CUR, y)].index(geo) + 1
               for y in years if all(y in inp.nas[CUR][g] for g in units)}
    rank = rank_in[ry]

    # the neighbours with a figure, or without any the two places above and below in rank
    around = sorted(g for g in neighbours.of(geo) if g in vals)
    by_rank = not neighbours.of(geo)
    if by_rank:
        around = [g for g in order[max(0, rank - 3):rank + 2] if g != geo]
    closest = min(around, key=lambda g: abs(vals[g] - vals[geo]))

    since = gsdp.JK_SINCE if geo == gsdp.JK else first
    multiple = con[latest] / con[since]
    cagr = (multiple ** (1 / (int(latest[:4]) - int(since[:4]))) - 1) * 100
    v = {
        "latest": fmt.indian(cur[latest]), "prev": fmt.indian(cur[prev]), "month": fmt.indian(round(cur[latest] / 12)),
        "nominal_n": f"{abs(nominal):.1f}", "real_n": f"{abs(growth[latest]):.1f}", "real_prev_n": f"{abs(growth[prev]):.1f}",
        "real_total_n": f"{abs(multiple - 1) * 100:.0f}", "cagr_n": f"{abs(cagr):.1f}",
        "con_since": fmt.indian(con[since]), "con_latest": fmt.indian(con[latest]),
        "rank": fmt.ordinal(rank), "rank_since": fmt.ordinal(rank_in[since]), "n_rank": str(n),
        "n_units": str(sum(1 for t in inp.types.values() if t != "country")),
    }

    figure = f"₹{v['latest']}"
    answer = {"text": (f"{poss} per capita income was **{figure}** in {latest} at current prices"
                       + (f", {v['rank']} of {n} states and UTs." if ry == latest else
                          f". In {ry} it ranked {v['rank']} of {n} states and UTs.")), "figure": figure}

    real_total = f"{'−' if multiple < 1 else '+'}{v['real_total_n']}%"
    stand = [
        {"label": f"Rank by per capita income, {ry}", "figure": f"{v['rank']} of {n}",
         "sub": f"Highest income ranks first. In {since}: {v['rank_since']}"},
        {"label": f"Average per month, {latest}", "figure": f"₹{v['month']}",
         "sub": "The yearly figure divided by 12. An average of output per person, not a salary"},
        {"label": f"Growth after inflation since {since}", "figure": real_total,
         "sub": f"{'−' if cagr < 0 else ''}{v['cagr_n']}% a year on average; {latest}: {fmt.pct(growth[latest])}"},
    ]

    # --- summary: how it moved, over the whole period, rank over the period, distance from the others
    before = f"after {'a fall' if growth[prev] < 0 else 'a rise'} of {v['real_prev_n']}% in {prev}"
    best, worst = min(rank_in[y] for y in rank_in if y >= since), max(rank_in[y] for y in rank_in if y >= since)
    v["rank_best"], v["rank_worst"] = fmt.ordinal(best), fmt.ordinal(worst)
    held = (f"{name} ranked **{v['rank']}** of {n} on per capita income in every year from {since} to {ry}." if best == worst else
            f"{name} ranked **{v['rank']}** of {n} on per capita income in {ry}, "
            + (f"the same place as in {since}" if rank == rank_in[since] else
               f"{'up' if rank < rank_in[since] else 'down'} from {v['rank_since']} in {since}")
            + f"; its place ranged from {v['rank_best']} to {v['rank_worst']}.")
    top, low = order[0], order[-1]
    v["top"], v["low"] = fmt.indian(vals[top]), fmt.indian(vals[low])
    v["top_ratio"], v["low_ratio"] = _times(vals[top] / vals[geo]), _times(vals[geo] / vals[low])
    far = []
    if geo != top:
        far.append(f"{fmt.poss(inp.names[top])} figure, the highest, was {v['top_ratio']} times {poss}")
    if geo != low:
        far.append(f"{poss} {'figure, the highest, ' if geo == top else ''}was {v['low_ratio']} times that of {inp.names[low]}, the lowest")
    v["closest"] = fmt.indian(vals[closest])
    if by_rank:
        near = f"The closest figure to it was that of {inp.names[closest]}, ₹{v['closest']}."
    elif len(neighbours.of(geo)) == 1:
        near = f"Its neighbour {inp.names[closest]} had ₹{v['closest']}."
    else:
        near = f"Among {poss} neighbours, {inp.names[closest]} was the closest in income, with ₹{v['closest']}."
    summary = [
        (f"{poss} per capita income {_moved(nominal, 'rose', 'fell')} at current prices in {latest}, from ₹{v['prev']} to "
         f"{figure}. With inflation removed it {_moved(growth[latest], 'rose', 'fell')}, {before}."),
        (f"At 2011-12 prices, {poss} income per person went from ₹{v['con_since']} in {since} to ₹{v['con_latest']} in "
         f"{latest}, an average {'fall' if cagr < 0 else 'rise'} of {v['cagr_n']}% a year."),
        held,
        f"In {ry}, {'; '.join(far)}. {near}",
    ]

    trend = {
        "points": [{"year": y, "cur": cur[y] / 1000, "con": con[y] / 1000} for y in years],
        "labels": {"nominal": figure, "real": f"₹{v['con_latest']}", "dip": None},
    }
    falls = [y for y in years[1:] if growth[y] < 0]
    if len(falls) == 1:
        v["dip_n"] = f"{abs(growth[falls[0]]):.1f}"
        trend["labels"]["dip"] = {"year": falls[0], "text": f"{fmt.pct(growth[falls[0]])} in {falls[0]}"}

    # --- comparison: the state, those around it, and the highest state
    rows = sorted({geo, top, *around}, key=lambda g: order.index(g))
    bars = []
    for g in rows:
        r = order.index(g) + 1
        s = v[f"bar:{g}"] = fmt.indian(vals[g])
        v[f"bar:{g}:rank"] = str(r)
        bars.append({"geo": g, "name": inp.names[g] + (" (highest)" if g == top else ""), "rank": r, "value": vals[g],
                     "frac": vals[g] / vals[top], "value_str": f"₹{s}", "is_self": g == geo, "break": False,
                     "path": None if g == geo else page_path(inp, g),
                     "title": f"{inp.names[g]}: ₹{s} ({ry}), rank {r} of {n}"})
    beaten = sum(vals[g] < vals[geo] for g in around)
    v["n_around"], v["n_beaten"] = str(len(around)), str(beaten)

    # --- share card: the highest, the lowest and the state (its bar carries the rank, not a second figure)
    card_bars = [{"geo": g, "name": inp.names[g], "value": vals[g],
                  "frac": vals[g] / vals[top], "break": False, "is_self": g == geo,
                  "value_str": "" if g == geo else fmt.indian(vals[g]), "rank_label": v["rank"] if g == geo else ""}
                 for g in sorted({top, low, geo}, key=lambda g: order.index(g))]
    card = {
        "title": f"Per capita income of {name}, {latest}", "figure": figure, "unit": "a year per person, current prices",
        "claim": [f"{v['rank']} of {n} states and UTs", f"in {ry}"], "claim_ratio": None,
        "bars_title": f"Highest and lowest, {ry}, ₹", "bars": card_bars,
        "label": (f"Share card: per capita income of {name} {latest}, {figure} at current prices. "
                  f"{v['rank']} of {n} states and UTs in {ry}."),
    }

    table = []
    for y in reversed(years):
        row = {"year": y, "cur": fmt.indian(cur[y]), "con": fmt.indian(con[y]),
               "growth": fmt.pct(growth[y]) if y in growth else "", "rank": str(rank_in[y]) if y in rank_in else "—"}
        table.append(row)
        v[f"table:{y}:cur"], v[f"table:{y}:con"] = row["cur"], row["con"]
        if y in rank_in:
            v[f"table:{y}:rank"] = row["rank"]
        if y in growth:
            v[f"table:{y}:growth"] = f"{abs(growth[y]):.1f}"

    gdp = inp.nas["gsdp_current"][geo]
    gdp_year = max(gdp)
    v["gdp"] = fmt.lakh_crore(gdp[gdp_year].value)
    stand.append({"label": f"GDP, {gdp_year}", "figure": f"₹{v['gdp']} lakh crore", "sub": "At current prices.",
                  "link": {"text": f"GDP of {name}", "path": gsdp.page_path(inp, geo)}})
    related = [
        {"q": f"What is the GDP of {name}?",
         "a": f"₹{v['gdp']} lakh crore in {gdp_year} at current prices (Gross State Domestic Product).",
         "href": gsdp.page_path(inp, geo)},
        {"q": "Which state has the highest per capita income?",
         "a": f"{inp.names[top]}, with ₹{v['top']} in {ry}.", "href": f"/economy/{slugs.RICHEST}/"},
        {"q": "Is per capita income the same as a salary?",
         "a": "No. It is net output divided by the whole population, including children and others who do not earn.",
         "href": "#differ"},
    ]

    note_keys = ["no_latest"] if latest < max(p for s in inp.nas[CUR].values() for p in s) else []
    if geo == gsdp.JK:
        note_keys.append("jk_former_state")
    obs: list[Obs] = [*cur_o.values(), *con_o.values(), gdp[gdp_year]]
    obs += [inp.nas[CUR][g][y] for y in rank_in for g in units]
    return {
        "geo": geo, "name": name, "slug": slugs.slug(geo), "page_id": f"per-capita-income-{slugs.slug(geo)}",
        "path": f"/economy/per-capita-income/{slugs.slug(geo)}/", "latest": latest, "first": first, "since": since,
        "prev": prev, "rank_year": ry, "n_rank": n, "by_rank": by_rank, "around": [inp.names[g] for g in around], "beaten": beaten,
        "no_figure": sorted(inp.names[g] for g in neighbours.of(geo) if g not in vals),
        "values": v, "answer": answer, "stand": stand, "trend": trend, "rank_bars": bars, "table": table,
        "summary": summary, "note_keys": note_keys, "notes": text.notes_for(geo, {"note_keys": note_keys}, inp),
        "datasets": {o.dataset for o in obs}, "obs": obs, "card": card, "related": related,
    }
