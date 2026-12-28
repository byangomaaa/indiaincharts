"""Facts for the "GDP of {state}" pages: every number and sentence, computed from /data.

Ported from site/prototype/gsdp_model.py (the approved prototype). Ranks use the latest year in which every ranked
unit has a figure; real growth is computed from GSDP at 2011-12 prices (Ruling R2).
`values` holds every printed number as the bare token the number-match gate reads (no sign, %, or ₹).
"""
from . import fmt, slugs, text
from .load import Inputs, Obs

RANK_TOP = 10   # bars in the ranking chart
CARD_TOP = 5    # bars on the share card
JK = "1"
JK_SINCE = "2019-20"  # J&K figures before 2019-20 include Ladakh (the former state): growth spans start here
MIN_SPAN = 3          # periods a "since" growth span needs


def ranked_units(inp: Inputs) -> set[str]:
    """Geos with any GSDP figure at current prices."""
    return {g for g, series in inp.nas["gsdp_current"].items() if series}


def page_path(inp: Inputs, geo: str) -> str | None:
    """The address of a unit's GDP page; None for a unit without one (no GSDP figure, so no page)."""
    return f"/economy/gsdp/{slugs.slug(geo)}/" if inp.nas["gsdp_current"].get(geo) else None


def rank_year(inp: Inputs, indicator: str, units: set[str]) -> str:
    """Latest period in which every geo in `units` has a value for `indicator`."""
    data = inp.nas[indicator]
    periods = sorted({p for g in units for p in data.get(g, {})})
    for p in reversed(periods):
        if all(p in data.get(g, {}) for g in units):
            return p
    raise ValueError(f"no period in which all {len(units)} units have {indicator}")


def ranking(inp: Inputs, indicator: str, year: str) -> list[tuple[str, float]]:
    """[(geo_id, value)] for `year`, highest first, ties broken by name."""
    rows = [(g, s[year].value) for g, s in inp.nas[indicator].items() if year in s]
    return sorted(rows, key=lambda gv: (-gv[1], inp.names[gv[0]]))


def _prev_fy(y: str) -> str:
    start = int(y[:4]) - 1
    return f"{start}-{str(start + 1)[-2:]}"


def _bare(v: float) -> str:
    """One decimal without sign: the token the gate reads from "+7.9%" or "−9.5%"."""
    return f"{abs(v):.1f}"


def state_facts(inp: Inputs, geo: str) -> dict:
    name = inp.names[geo]
    name_s = fmt.poss(name)
    cur_o, con_o, pc_o = (inp.nas[i].get(geo, {}) for i in ("gsdp_current", "gsdp_constant", "pcnsdp_current"))
    cur = {y: o.value for y, o in cur_o.items()}
    con = {y: o.value for y, o in con_o.items()}
    pc = {y: o.value for y, o in pc_o.items()}
    years = sorted(cur)
    if len(years) < 2:
        raise ValueError(f"geo {geo} ({name}): needs GSDP for at least two years, has {years}")
    latest, first, prev = years[-1], years[0], years[-2]
    growth = {y: (con[y] / con[_prev_fy(y)] - 1) * 100 for y in years if y in con and _prev_fy(y) in con}
    for what, have, need in (("GSDP at 2011-12 prices", con, (first, latest)), ("real growth", growth, (prev, latest)),
                             ("per-capita NSDP", pc, (latest,))):
        for y in need:
            if y not in have:
                raise ValueError(f"geo {geo} ({name}): no {what} for {y}")

    units = ranked_units(inp)
    ry = rank_year(inp, "gsdp_current", units)
    pc_year = rank_year(inp, "pcnsdp_current", units)
    g_rank = ranking(inp, "gsdp_current", ry)
    p_rank = ranking(inp, "pcnsdp_current", pc_year)
    order = [g for g, _ in g_rank]
    my_rank = order.index(geo) + 1
    my_pc_rank = [g for g, _ in p_rank].index(geo) + 1
    n_rank, n_pc = len(g_rank), len(p_rank)
    n_units = sum(1 for t in inp.types.values() if t != "country")
    runner_up = g_rank[1] if my_rank == 1 else g_rank[0]
    ratio_next = cur[ry] / runner_up[1]
    share = cur[ry] / sum(v for _, v in g_rank) * 100

    since = JK_SINCE if geo == JK else first
    span = [y for y in years if y >= since]
    has_span = len(span) >= MIN_SPAN and since in con
    contractions = [y for y in years[1:] if y in growth and growth[y] < 0]      # the trend chart: every year
    span_contractions = [y for y in span[1:] if y in growth and growth[y] < 0]  # the since-sentence: its own span
    national_latest = max(p for s in inp.nas["gsdp_current"].values() for p in s)

    g_latest, g_prev = growth[latest], growth[prev]
    real_multiple = con[latest] / con[since] if has_span else None
    multiples = {"nominal_multiple": f"{cur[latest] / cur[since]:.1f}", "real_multiple": f"{real_multiple:.2f}",
                 "real_cagr": f"{(real_multiple ** (1 / (int(latest[:4]) - int(since[:4]))) - 1) * 100:.1f}",
                 } if has_span else {}
    values = {  # prototype `facts` keys first (golden), then every other printed number
        "gsdp_latest_lc": fmt.lakh_crore(cur[latest]),
        "growth_real_latest": fmt.one(g_latest),
        "growth_real_prev": fmt.one(g_prev),
        **multiples,
        "rank": fmt.ordinal(my_rank),
        "ratio_next": f"{ratio_next:.2f}",
        "runner_up": inp.names[runner_up[0]],
        "runner_up_lc": fmt.lakh_crore(runner_up[1]),
        "pc_latest": fmt.indian(pc[latest]),
        "pc_rank": fmt.ordinal(my_pc_rank),
        "growth_real_latest_n": _bare(g_latest),
        "growth_real_prev_n": _bare(g_prev),
        "n_rank": str(n_rank),
        "n_pc": str(n_pc),
        "n_units": str(n_units),
        "share_pct": f"{share:.1f}",
    }
    v = values
    # the deepest contraction in the since-sentence's span; with two or more, their count too (owner review 2026-12-23)
    deepest = min(span_contractions, key=lambda y: growth[y]) if span_contractions else None
    if deepest:
        v["contraction_n"] = _bare(growth[deepest])
    if len(span_contractions) >= 2:
        v["contraction_count"] = str(len(span_contractions))
    if len(contractions) == 1 and contractions != span_contractions:
        v["dip_n"] = _bare(growth[contractions[0]])

    answer_fig = f"₹{v['gsdp_latest_lc']} lakh crore"
    answer = {
        # the rank year is printed only when it differs from the state's latest year
        "text": (f"{name_s} GDP (Gross State Domestic Product) was **{answer_fig}** in {latest} at current prices, "
                 + ("the largest of any state or UT" if my_rank == 1 else f"{v['rank']} among states and UTs")
                 + ("" if ry == latest else f" in {ry}") + "."),
        "figure": answer_fig,
    }

    # never "grew −x%": a fall is a contraction, printed unsigned
    moved = f"{'contracted' if g_latest < 0 else 'grew'} **{v['growth_real_latest_n']}%**"
    before = ("after a contraction of" if g_prev < 0 else "after growth of" if g_latest < 0 else "after") \
        + f" {v['growth_real_prev_n']}%"
    since_sentence = [
        (f"Since {since}, {name_s} economy has grown {v['nominal_multiple']} times at current prices and "
         f"{v['real_multiple']} times after adjusting for prices, an average real growth of {v['real_cagr']}% a year."
         + (f" {name_s} only year of real contraction was {deepest} ({fmt.pct(growth[deepest])})."
            if len(span_contractions) == 1 else
            f" {name} had {v['contraction_count']} years of real contraction, the deepest in {deepest} "
            f"({fmt.pct(growth[deepest])})."
            if span_contractions else ""))] if has_span else []
    summary = [
        (f"{name_s} economy {moved} in real terms in {latest}, "
         f"{before} in {prev}. At current prices {name_s} GSDP reached ₹{v['gsdp_latest_lc']} lakh crore."),
        *since_sentence,
        (f"In {ry}, the latest year with a figure for every state and UT ranked ({n_rank} of {n_units}), {name} ranked "
         f"**{v['rank']}** by GSDP"
         + (f", {v['ratio_next']} times the size of second-placed {v['runner_up']} (₹{v['runner_up_lc']} lakh crore)."
            if my_rank == 1 else ".")),
        (f"{name_s} income per person (per-capita net state domestic product) was ₹{v['pc_latest']} in {latest}, "
         + ("and" if pc_year == latest else f"and in {pc_year} it") + f" ranked **{v['pc_rank']}** of {n_pc}."),
    ]

    stand = [
        {"label": f"Rank by GSDP, {ry}", "figure": f"{v['rank']} of {n_rank}",
         "sub": f"{v['share_pct']}% of the combined GSDP of the {n_rank} states and UTs with a figure"},
        {"label": f"Real growth, {latest}", "figure": fmt.pct(g_latest), "sub": f"{prev}: {fmt.pct(g_prev)}"},
        {"label": f"Income per person, {latest}", "figure": f"₹{v['pc_latest']}",
         "sub": f"{v['pc_rank']} of {n_pc} in {pc_year}"},
    ]

    trend = {
        "points": [{"year": y, "nominal_lc": cur[y] / 1e5, "real_lc": con[y] / 1e5} for y in years],
        "labels": {
            "nominal": f"₹{fmt.lakh_crore(cur[latest])}",
            "real": f"₹{fmt.lakh_crore(con[latest])}",
            "dip": ({"year": contractions[0], "text": f"{fmt.pct(growth[contractions[0]])} in {contractions[0]}"}
                    if len(contractions) == 1 else None),
        },
    }

    def bars(top: int) -> list[tuple[str, float]]:
        rows = g_rank[:top]
        if geo not in [g for g, _ in rows]:
            rows = rows[:top - 1] + [(geo, cur[ry])]
        return rows

    def gap(rows: list[tuple[str, float]], i: int) -> bool:
        """A dotted break before the state's own bar when it is not the next in rank (owner review 2026-12-23)."""
        return rows[i][0] == geo and order.index(geo) > i

    rows10 = bars(RANK_TOP)
    vmax10 = rows10[0][1]
    rank_bars = [{"geo": g, "name": inp.names[g], "rank": order.index(g) + 1,
                  "value": val / 1e5, "frac": val / vmax10, "value_str": f"₹{fmt.lakh_crore(val, 1)}",
                  "is_self": g == geo, "break": gap(rows10, i), "path": None if g == geo else page_path(inp, g),
                  "title": f"{inp.names[g]}: ₹{fmt.lakh_crore(val)} lakh crore ({ry}), rank {order.index(g) + 1}"}
                 for i, (g, val) in enumerate(rows10)]
    for b in rank_bars:
        v[f"bar:{b['geo']}"] = fmt.lakh_crore(b["value"] * 1e5, 1)
        v[f"bar:{b['geo']}:lc"] = fmt.lakh_crore(b["value"] * 1e5)
        v[f"bar:{b['geo']}:rank"] = str(b["rank"])
    v["trend:real"] = fmt.lakh_crore(con[latest])

    rows5 = bars(CARD_TOP)
    vmax5 = rows5[0][1]
    card_bars = []
    for i, (g, val) in enumerate(rows5):
        card_bars.append({"geo": g, "name": inp.names[g], "value": val / 1e5, "frac": val / vmax5, "break": gap(rows5, i),
                          # the state's own bar carries its rank, not a second GDP figure (one figure per image)
                          "value_str": "" if g == geo else fmt.lakh_crore(val, 1),
                          "rank_label": v["rank"] if g == geo else "",
                          "is_self": g == geo})
        if g != geo:
            v[f"card:{g}"] = fmt.lakh_crore(val, 1)
    if my_rank == 1:
        claim_ratio = f"{v['ratio_next']} times"
        claim = ["India’s largest state economy:", f"{claim_ratio} the size of {v['runner_up']}", f"in {ry}"]
    else:
        claim_ratio = None
        claim = [f"{v['rank']} of {n_rank} states and UTs", f"by GSDP in {ry}"]   # as the page's rank lines
    card = {
        "title": f"GDP of {name}, {latest}",
        "figure": f"₹{v['gsdp_latest_lc']}",
        "unit": "lakh crore at current prices",
        "claim": claim,
        "claim_ratio": claim_ratio,
        # the state's own bar replaces the fifth when it is outside the top five, and the heading says so
        "bars_title": (f"Five largest state economies, {ry}, ₹ lakh crore" if geo in [g for g, _ in g_rank[:CARD_TOP]]
                       else f"Four largest state economies and {name}, {ry}, ₹ lakh crore"),
        "bars": card_bars,
        "label": (f"Share card: GDP of {name} {latest}, ₹{v['gsdp_latest_lc']} lakh crore at current prices. "
                  + (f"India’s largest state economy, {v['ratio_next']} times the size of {v['runner_up']} in {ry}."
                     if my_rank == 1 else "")).strip(),
    }

    table = []
    for y in reversed(years):
        row = {"year": y, "cur": fmt.lakh_crore(cur[y]),
               "con": fmt.lakh_crore(con[y]) if y in con else "—",
               "growth": fmt.pct(growth[y]) if y in growth else "",
               "pc": fmt.indian(pc[y]) if y in pc else "—"}
        table.append(row)
        for k in ("cur", "con", "pc"):
            if row[k] != "—":
                v[f"table:{y}:{k}"] = row[k]
        if y in growth:
            v[f"table:{y}:growth"] = _bare(growth[y])

    related = [
        {"q": "Which is the richest state in India?",
         "a": f"By total GSDP in {ry}: {inp.names[g_rank[0][0]]}. By income per person: {inp.names[p_rank[0][0]]}.",
         "href": f"/economy/{slugs.RICHEST}/"},
        {"q": f"How fast is {name_s} economy growing?",
         "a": (f"Contracted {v['growth_real_latest_n']}% in real terms in {latest}." if g_latest < 0
               else f"{v['growth_real_latest_n']}% in real terms in {latest}."), "href": "#trend"},
        {"q": f"Why are {name_s} figures on the 2011-12 base?",
         "a": "MoSPI has moved national GDP to a 2022-23 base, but has not yet published state figures on it. "
              + (f"The figures {name} has released itself are shown separately." if geo in inp.new_base else
                 "Some states have released their own."),
         "href": "#new-base" if geo in inp.new_base else "#method"},
    ]

    note_keys = []
    if latest < national_latest:
        note_keys.append("no_latest")
    if geo == "1":
        note_keys.append("jk_former_state")

    # Values shown on the page: this state's series, and every unit behind the ranks, shares and bars.
    obs: list[Obs] = [*cur_o.values(), *con_o.values(), *pc_o.values()]
    obs += [inp.nas["gsdp_current"][g][ry] for g, _ in g_rank]
    obs += [inp.nas["pcnsdp_current"][g][pc_year] for g, _ in p_rank]

    datasets = {o.dataset for o in obs}   # the sources of the series and ranks; the new-base section names its own
    if geo in inp.new_base:
        obs += [o for s in inp.new_base[geo].series.values() for o in s.values()]   # they count for "Updated"

    slug = slugs.slug(geo)
    return {
        "geo": geo, "name": name, "slug": slug, "page_id": slugs.page_id_state(geo), "path": f"/economy/gsdp/{slug}/",
        "latest": latest, "first": first, "since": since, "prev": prev, "rank_year": ry, "pc_rank_year": pc_year, "n_rank": n_rank,
        "values": values, "answer": answer, "stand": stand, "trend": trend, "rank_bars": rank_bars, "table": table,
        "summary": summary, "note_keys": note_keys, "notes": text.notes_for(geo, {"note_keys": note_keys}, inp),
        "neighbours": {"above": order[my_rank - 2] if my_rank > 1 else None,
                       "below": order[my_rank] if my_rank < n_rank else None},
        "datasets": datasets, "obs": obs, "card": card, "related": related,
    }
