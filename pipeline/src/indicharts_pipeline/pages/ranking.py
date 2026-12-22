"""Facts for the "Richest state in India" and "Poorest state in India" pages: every number and sentence, from /data.

Ported from site/prototype/rank_model.py and site/prototype/options/r_rank.py build() (the approved prototype), with the
sentence wording kept. Ranks use the latest year in which every ranked unit has a figure. `values` holds every printed
number as the bare token the number-match gate reads (no sign, %, or ₹). The map layers are built by the site task.
"""
from typing import Literal

from . import fmt, gsdp, slugs
from .load import Inputs, Obs

BAR_TOP = 10    # bars per measure
CARD_TOP = 5    # bars on the share card
OPTION = {"g": "Total GDP", "p": "Income per person", "m": "Poverty share (MPI)"}
WORD = {  # (map/leader phrase, bar heading) per measure and direction
    ("g", "max"): ("has the largest economy", "Largest state economies"),
    ("p", "max"): ("has the highest income per person", "Highest income per person"),
    ("p", "min"): ("has the lowest income per person", "Lowest income per person"),
    ("m", "max"): ("has the highest poverty share", "Highest poverty share"),
}
STAND = {("g", "max"): "Largest economy", ("p", "max"): "Highest income per person",
         ("p", "min"): "Lowest income per person", ("m", "max"): "Highest share in multidimensional poverty"}


def _bare(m: dict, v: float) -> str:
    return {"lakh_crore": fmt.lakh_crore, "indian": fmt.indian, "pct2": lambda x: f"{x:.2f}"}[m["fmt"]](v)


def _show(m: dict, v: float) -> str:
    b = _bare(m, v)
    return {"lakh_crore": f"₹{b} lakh crore", "indian": f"₹{b}", "pct2": f"{b}%"}[m["fmt"]]


def _from_nas(inp: Inputs, indicator: str, key: str, label: str, unit: str, fmt_name: str, units: set[str]) -> dict:
    year = gsdp.rank_year(inp, indicator, units)
    ranked = gsdp.ranking(inp, indicator, year)
    return {"key": key, "label": label, "unit": unit, "year": year, "values": dict(ranked), "ranked": ranked,
            "fmt": fmt_name, "obs": [inp.nas[indicator][g][year] for g, _ in ranked]}


def measures(inp: Inputs) -> dict[str, dict]:
    """The three measures: g (GSDP, current prices), p (income per person), m (multidimensional poverty share)."""
    units = gsdp.ranked_units(inp)
    mpi = {g: o for g, o in inp.mpi.items() if inp.types[g] != "country"}
    india = [o for g, o in inp.mpi.items() if inp.types[g] == "country"]
    if len(india) != 1:
        raise ValueError(f"expected one all-India MPI figure, found {len(india)}")
    values = {g: o.value for g, o in mpi.items()}
    return {
        "g": _from_nas(inp, "gsdp_current", "g", "Total GDP", "₹ lakh crore", "lakh_crore", units),
        "p": _from_nas(inp, "pcnsdp_current", "p", "Income per person", "₹ per person", "indian", units),
        "m": {"key": "m", "label": "Share of people in multidimensional poverty", "unit": "%", "year": "2019-21",
              "values": values, "ranked": sorted(values.items(), key=lambda gv: (-gv[1], inp.names[gv[0]])),
              "fmt": "pct2", "all_india": india[0].value, "obs": [*mpi.values(), india[0]]},
    }


def _leader_order(inp: Inputs, m: dict) -> list[tuple[str, float]]:
    """Rows with the leader first: highest value, or lowest for lead="min"."""
    if m["lead"] == "min":
        return sorted(m["ranked"], key=lambda gv: (gv[1], inp.names[gv[0]]))
    return m["ranked"]


def _names(inp: Inputs, geos: list[str]) -> str:
    n = [inp.names[g] for g in geos]
    return n[0] if len(n) == 1 else ", ".join(n[:-1]) + " and " + n[-1]


def page_facts(inp: Inputs, kind: Literal["richest", "poorest"]) -> dict:
    rich = kind == "richest"
    ms_all = measures(inp)
    used = [ms_all["g"], ms_all["p"]] if rich else [ms_all["p"], ms_all["m"]]
    ms = [{**m, "lead": "min" if (not rich and m["key"] == "p") else "max", "option": OPTION[m["key"]]} for m in used]
    by = {m["key"]: m for m in ms}
    name = inp.names
    path = f"/economy/{slugs.RICHEST if rich else slugs.POOREST}/"
    v: dict[str, str] = {}

    def put(prefix: str, m: dict, rows: list[tuple[str, float]], n: int = 1) -> None:
        for i, (g, val) in enumerate(rows[:n], 1):
            suffix = f"_{i}" if n > 1 else ""
            v[f"{prefix}{suffix}_name"], v[f"{prefix}{suffix}"] = name[g], _bare(m, val)

    for m in ms:
        k = m["key"]
        v[f"year_{k}"], v[f"n_ranked_{k}"] = m["year"], str(len(m["ranked"]))
    year = by["p"]["year"]
    n_units = sum(1 for t in inp.types.values() if t != "country")
    v["n_units"] = str(n_units)

    desc = {m["key"]: m["ranked"] for m in ms}                   # highest first, for ranks
    rank = {k: {g: i + 1 for i, (g, _) in enumerate(rows)} for k, rows in desc.items()}
    lead_rows = {m["key"]: _leader_order(inp, m) for m in ms}

    if rich:
        g, p = by["g"], by["p"]
        put("lead_g", g, lead_rows["g"]); put("lead_p", p, lead_rows["p"])
        put("top3_g", g, lead_rows["g"], 3); put("top3_p", p, lead_rows["p"], 3)
        put("low_p", p, desc["p"][::-1])
        up = "9"
        v["up_rank_g"], v["up_rank_p"] = fmt.ordinal(rank["g"][up]), fmt.ordinal(rank["p"][up])
        v["ratio_top_bottom_p"] = f"{desc['p'][0][1] / desc['p'][-1][1]:.1f}"
        (g1, g1v), (g2, g2v), (g3, g3v) = lead_rows["g"][:3]
        (p1, p1v), (p2, p2v), (p3, p3v) = lead_rows["p"][:3]
        answer = (f"{name[g1]} has the largest economy ({_show(g, g1v)}) and {name[p1]} the highest income per person "
                  f"({_show(p, p1v)}), {year}.")
        summary = [
            (f"{name[g1]} has the largest economy of the {len(g['ranked'])} states and UTs with a {g['year']} figure, at "
             f"{_show(g, g1v)}. {name[g2]} ({_show(g, g2v)}) and {name[g3]} ({_show(g, g3v)}) follow."),
            (f"{name[p1]} has the highest income per person, {_show(p, p1v)}, ahead of "
             f"{name[p2]} ({_show(p, p2v)}) and {name[p3]} ({_show(p, p3v)})."),
            (f"Income per person in {name[p1]} is {v['ratio_top_bottom_p']} times that of {name[desc['p'][-1][0]]} "
             f"({_show(p, desc['p'][-1][1])}), the lowest of the {len(p['ranked'])} states and UTs with a figure."),
            f"{name[up]} ranks {v['up_rank_g']} by total GDP and {v['up_rank_p']} by income per person.",
        ]
        links_geos = [x for x, _ in lead_rows["g"][:3]]
    else:
        p, m = by["p"], by["m"]
        put("low_p", p, lead_rows["p"]); put("low3_p", p, lead_rows["p"], 3)
        put("high_m", m, lead_rows["m"]); put("high3_m", m, lead_rows["m"], 3)
        put("high_p", p, desc["p"])
        v["india_m"] = f"{m['all_india']:.2f}"
        v["ratio_top_bottom_p"] = f"{desc['p'][0][1] / lead_rows['p'][0][1]:.1f}"
        v["lead_over_india_m"] = f"{lead_rows['m'][0][1] / m['all_india']:.1f}"
        (l1, l1v), (l2, l2v), (l3, l3v) = lead_rows["p"][:3]
        (h1, h1v), (h2, h2v), (h3, h3v) = lead_rows["m"][:3]
        mv = f"{_bare(m, h1v)}%, {m['year']}"
        answer = (f"{name[l1]} has both the lowest income per person ({_show(p, l1v)}, {p['year']}) and the highest share of "
                  f"people in multidimensional poverty ({mv})." if l1 == h1 else
                  f"{name[l1]} has the lowest income per person ({_show(p, l1v)}, {p['year']}) and {name[h1]} the highest "
                  f"share of people in multidimensional poverty ({mv}).")
        summary = [
            (f"{name[l1]} has the lowest income per person of the {len(p['ranked'])} states and UTs with a {p['year']} "
             f"figure, {_show(p, l1v)}. {name[l2]} ({_show(p, l2v)}) and {name[l3]} ({_show(p, l3v)}) follow."),
            (f"Income per person in {name[desc['p'][0][0]]}, the highest, is {v['ratio_top_bottom_p']} times that of "
             f"{name[l1]}."),
            (f"For {m['year']}, {name[h1]} has the highest share of people in multidimensional poverty, "
             f"{_show(m, h1v)}, ahead of {name[h2]} ({_show(m, h2v)}) and {name[h3]} ({_show(m, h3v)}). "
             f"The all-India share is {_show(m, m['all_india'])}; the share in {name[h1]} is "
             f"{v['lead_over_india_m']} times that."),
        ]
        if l1 == h1:
            summary.append(f"{name[l1]} is lowest on income per person and highest on poverty share in the figures shown.")
        links_geos = [x for x, _ in lead_rows["p"][:3]]

    # two measures side by side: the leader and the next two
    two_measures = []
    for m in ms:
        k, lead = m["key"], m["lead"]
        top = lead_rows[k][:3]
        nxt = "; ".join(f"{name[g]} {_show(m, val)}" for g, val in top[1:])
        two_measures.append({"key": k, "label": f"{STAND[(k, lead)]}, {m['year']}", "name": name[top[0][0]],
                             "figure": _show(m, top[0][1]), "sub": f"{_show(m, top[0][1])}. Next: {nxt}."})

    def bars(m: dict, top: int) -> list[dict]:
        rows = lead_rows[m["key"]][:top]
        vmax = max(val for _, val in rows)
        n = len(m["ranked"])
        out = []
        for g, val in rows:
            r = rank[m["key"]][g]
            out.append({"geo": g, "name": name[g], "rank": r, "value": val, "frac": val / vmax,
                        "value_str": _show(m, val), "is_lead": g == rows[0][0],
                        "title": f"{name[g]}: {_show(m, val)} ({m['year']}), rank {r} of {n}"})
            v[f"bar:{m['key']}:{g}"], v[f"bar:{m['key']}:{g}:rank"] = _bare(m, val), str(r)
        return out

    all_bars = {m["key"]: bars(m, BAR_TOP) for m in ms}

    # table: every state and UT, in the order of the first measure (leader first), no-figure rows last
    first, second = ms
    units = sorted((g for g, t in inp.types.items() if t != "country"), key=lambda g: name[g])
    listed = [g for g, _ in lead_rows[first["key"]]]
    order = listed + [g for g in units if g not in listed]
    table = []
    for g in order:
        row = {"geo": g, "name": name[g]}
        for m in (first, second):
            k = m["key"]
            if g in m["values"]:
                row[f"value_{k}"], row[f"rank_{k}"] = _bare(m, m["values"][g]), str(rank[k][g])
                v[f"table:{g}:{k}"], v[f"table:{g}:{k}:rank"] = row[f"value_{k}"], row[f"rank_{k}"]
            else:
                row[f"value_{k}"] = row[f"rank_{k}"] = "—"
        table.append(row)

    missing = [g for g in units if g not in first["values"]]
    notes = [f"Ranks use {year}, the latest year with figures for every reporting state."]
    if rich:
        absent = [g for g in units if not all(g in m["values"] for m in ms)]
        if absent:
            notes.append(f"No figure is published for {_names(inp, absent)}.")
    elif missing:
        have = "; each has a poverty share" if all(g in second["values"] for g in missing) else ""
        notes.append(f"No income per person figure for {_names(inp, missing)}{have}.")

    lead_m = ms[0]
    k0 = lead_m["key"]
    word = WORD[(k0, lead_m["lead"])]
    card_rows = all_bars[k0][:CARD_TOP]
    card_bars = [{"geo": b["geo"], "name": b["name"], "frac": b["frac"], "is_lead": b["is_lead"],
                  "value_str": "" if b["is_lead"] else _bare(lead_m, b["value"])} for b in card_rows]
    for b in card_bars:
        if b["value_str"]:
            v[f"card:{b['geo']}"] = b["value_str"]
    lead_geo, lead_val = lead_rows[k0][0]
    card = {
        "title": f"{name[lead_geo]} {word[0]}",
        "figure": f"₹{_bare(lead_m, lead_val)}",
        "unit": "lakh crore at current prices" if k0 == "g" else "per person at current prices",
        "year": lead_m["year"],
        "bars_title": f"{word[1]}, {lead_m['year']}, {lead_m['unit']}",
        "bars": card_bars,
    }

    links = [{"geo": g, "name": name[g], "text": f"GDP of {name[g]}", "href": f"/economy/gsdp/{slugs.slug(g)}/"}
             for g in links_geos]

    obs: list[Obs] = [o for m in ms for o in m["obs"]]
    return {
        "page_id": slugs.RICHEST if rich else slugs.POOREST, "path": path, "measures": ms, "answer": answer,
        "two_measures": two_measures, "bars": all_bars, "table": table, "summary": summary, "values": v,
        "notes": notes, "links": links, "obs": obs, "datasets": {o.dataset for o in obs}, "card": card,
    }
