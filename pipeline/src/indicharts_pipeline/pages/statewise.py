"""Facts for the two state-by-year tables, "State-wise GDP of India" and "State-wise per capita income of India".

The richest and poorest pages say who is first; these give every ranked unit in every year and what changed: growth
after inflation, the share of the five largest, rises and falls in rank. Jammu and Kashmir is listed and ranked, but
left out of the comparisons over time: its figures before gsdp.JK_SINCE include Ladakh. `values` holds every printed
number, as in gsdp.py.
"""
from typing import Literal

from . import fmt, gsdp, income, slugs, text
from .load import Inputs

BAR_TOP, CARD_TOP = 10, 5
CUR = {"g": "gsdp_current", "p": "pcnsdp_current"}
CON = {"g": "gsdp_constant", "p": "pcnsdp_constant"}
PAGE_ID = {"g": "statewise-gdp", "p": "statewise-per-capita-income"}
PATH = text.STATEWISE


def page_facts(inp: Inputs, m: Literal["g", "p"]) -> dict:
    name, cur, con = inp.names, inp.nas[CUR[m]], inp.nas[CON[m]]
    units = {g for g, s in cur.items() if s}
    ry = gsdp.rank_year(inp, CUR[m], units)
    years = sorted({y for g in units for y in cur[g]})
    first, latest, n = years[0], years[-1], len(units)
    full = [y for y in years if all(y in cur[g] for g in units)]
    if first not in full or any(y not in con[g] for g in units for y in (first, ry)):
        raise ValueError(f"{PAGE_ID[m]}: {first} and {ry} need a figure at both prices for all {n} units")
    bare = fmt.lakh_crore if m == "g" else fmt.indian
    show = (lambda x: f"₹{bare(x)} lakh crore") if m == "g" else (lambda x: f"₹{bare(x)}")
    path_of = gsdp.page_path if m == "g" else income.page_path
    rank_in = {y: {g: i for i, (g, _) in enumerate(gsdp.ranking(inp, CUR[m], y), 1)} for y in full}
    now, then = gsdp.ranking(inp, CUR[m], ry), gsdp.ranking(inp, CUR[m], first)
    v = {"n": str(n), "n_latest": str(sum(latest in cur[g] for g in units))}

    def put(key: str, s: str) -> str:
        v[key] = s
        return s

    # --- over time: real growth a year, and places won or lost since the first year (without Jammu and Kashmir)
    span = int(ry[:4]) - int(first[:4])
    over = sorted(units - {gsdp.JK}, key=lambda g: name[g])
    v["n_over"] = str(len(over))
    growth = {g: ((con[g][ry].value / con[g][first].value) ** (1 / span) - 1) * 100 for g in over}
    fast = sorted(over, key=lambda g: (-growth[g], name[g]))
    if growth[fast[BAR_TOP - 1]] <= 0:
        raise ValueError(f"{PAGE_ID[m]}: fewer than {BAR_TOP} units grew")
    moved = {g: rank_in[first][g] - rank_in[ry][g] for g in over}   # above 0: up
    pct = lambda g: put(f"growth:{g}", f"{abs(growth[g]):.1f}")
    signed = lambda g: f"{'−' if growth[g] < 0 else ''}{pct(g)}%"
    place = lambda y, g: put(f"rank:{y}:{g}", fmt.ordinal(rank_in[y][g]))

    def mover(sign: int) -> tuple[str, str]:
        """Names and places of the unit(s) with the biggest rise (1) or fall (-1) in rank."""
        best = max(sign * d for d in moved.values())
        who = [g for g in over if sign * moved[g] == best]
        return text._and([name[g] for g in who]), "; ".join(f"from {place(first, g)} to {place(ry, g)}" for g in who)

    top, second, third, low = now[0][0], now[1][0], now[2][0], now[-1][0]
    lead = {g: show(cur[g][ry].value) for g in (top, second, third, low)}
    for g in lead:
        v[f"lead:{g}"] = bare(cur[g][ry].value)
    v["latest_top"] = bare(max(s[latest].value for g, s in cur.items() if latest in s))
    latest_top = max((g for g in units if latest in cur[g]), key=lambda g: cur[g][latest].value)
    partial = (f"For {latest}, {v['n_latest']} of the {n} have a figure so far; the highest is "
               f"{fmt.poss(name[latest_top])}, {show(cur[latest_top][latest].value)}.") if latest != ry else None
    table_line = f"The table covers {n} states and UTs from {first}."
    fastest = f"{signed(fast[0])} a year after inflation. Next: " + "; ".join(f"{name[g]} {signed(g)}" for g in fast[1:3]) + "."

    if m == "g":
        total = {y: sum(cur[g][y].value for g in units) for y in (first, ry)}
        five = {y: sum(x for _, x in rows[:5]) / total[y] * 100 for y, rows in ((first, then), (ry, now))}
        v["total"] = fmt.lakh_crore(total[ry])
        v["five_now"], v["five_then"] = (f"{five[y]:.1f}" for y in (ry, first))
        v["n_moved"] = str(sum(d != 0 for d in moved.values()))
        answer = (f"{name[top]} has the largest state GDP, **{lead[top]}** in {ry}, ahead of {name[second]} and "
                  f"{name[third]}. {table_line}")
        stand = [
            {"label": f"Largest state GDP, {ry}", "figure": name[top], "sub": f"{lead[top]} at current prices."},
            {"label": f"Fastest growth, {first} to {ry}", "figure": name[fast[0]], "sub": fastest},
            {"label": f"Share of the five largest, {ry}", "figure": f"{v['five_now']}%",
             "sub": f"Of the combined GSDP of the {n} states and UTs. In {first}: {v['five_then']}%."},
        ]
        summary = [
            (f"The {n} states and UTs with a figure had a combined GSDP of ₹{v['total']} lakh crore in {ry}. The five "
             f"largest, {text._and([name[g] for g, _ in now[:5]])}, made up {v['five_now']}% of it; in {first} the five "
             f"largest made up {v['five_then']}%."),
            (f"After inflation, {fmt.poss(name[fast[0]])} economy grew fastest from {first} to {ry}, at {signed(fast[0])} "
             f"a year on average, and {fmt.poss(name[fast[-1]])} slowest, at {signed(fast[-1])}."),
            f"Of {v['n_over']} states and UTs, {v['n_moved']} rank in a different place by GSDP in {ry} than in {first}.",
        ]
    else:
        up, down = mover(1), mover(-1)
        v["ratio_now"] = f"{now[0][1] / now[-1][1]:.1f}"
        v["ratio_then"] = f"{then[0][1] / then[-1][1]:.1f}"
        answer = (f"{name[top]} has the highest per capita income, **{lead[top]}** in {ry}, and {name[low]} the lowest, "
                  f"{lead[low]}. {table_line}")
        stand = [
            {"label": f"Highest per capita income, {ry}", "figure": name[top], "sub": f"{lead[top]} at current prices."},
            {"label": f"Biggest rise in rank since {first}", "figure": up[0], "sub": f"{up[1][0].upper()}{up[1][1:]}."},
            {"label": f"Biggest fall in rank since {first}", "figure": down[0], "sub": f"{down[1][0].upper()}{down[1][1:]}."},
        ]
        summary = [
            (f"In {ry}, income per person in {name[top]}, the highest, was {v['ratio_now']} times that of {name[low]}, the "
             f"lowest. In {first} the highest was {name[then[0][0]]}, at {v['ratio_then']} times "
             f"{'that of' if then[-1][0] == low else 'the figure of'} {name[then[-1][0]]}."),
            (f"{up[0]} rose most in rank between {first} and {ry}, {up[1]}. {down[0]} fell most, {down[1]}."),
            (f"After inflation, income per person grew fastest in {name[fast[0]]}, at {signed(fast[0])} a year on average "
             f"from {first} to {ry}, and slowest in {name[fast[-1]]}, at {signed(fast[-1])}."),
        ]
    summary += [partial] if partial else []

    bars = [{"geo": g, "name": name[g], "rank": i, "value": growth[g], "frac": growth[g] / growth[fast[0]],
             "value_str": f"{pct(g)}%", "is_lead": i == 1, "path": path_of(inp, g),
             "title": f"{name[g]}: {pct(g)}% a year, {first} to {ry}"} for i, g in enumerate(fast[:BAR_TOP], 1)]

    # --- share card: growth for GDP (the richest page's card already shows the largest), the highest for income
    place_1 = put("card_1", fmt.ordinal(1))
    if m == "g":
        rows = [(g, growth[g], f"{pct(g)}%") for g in fast[:CARD_TOP]]
        card = {"title": f"State-wise GDP of India, {first} to {ry}", "figure": f"{pct(fast[0])}%",
                "unit": "a year after inflation, the fastest growth", "year": ry,
                "claim": [f"Next: {name[fast[1]]}, {pct(fast[1])}% a year"], "bars_title": "Average growth a year after inflation"}
    else:
        rows = [(g, x, put(f"card:{g}", fmt.indian(x))) for g, x in now[:CARD_TOP]]
        card = {"title": f"State-wise per capita income of India, {ry}", "figure": lead[top],
                "unit": "a year per person, current prices", "year": ry,
                "claim": [f"{v['ratio_now']} times {name[low]}, the lowest"], "bars_title": f"Highest income per person, {ry}, ₹"}
    card |= {"name": name[rows[0][0]], "claim_ratio": None,
             "bars": [{"geo": g, "name": name[g], "value": x, "frac": x / rows[0][1], "break": False, "is_self": i == 0,
                       "value_str": "" if i == 0 else s, "rank_label": place_1 if i == 0 else ""}
                      for i, (g, x, s) in enumerate(rows)],
             "label": f"Share card: {card['title']}. {name[rows[0][0]]}: {card['figure']} {card['unit']}."}

    table = []
    for g, _ in now:
        cells = [bare(cur[g][y].value) if y in cur[g] else "—" for y in reversed(years)]
        for y, c in zip(reversed(years), cells, strict=True):
            if c != "—":
                v[f"table:{g}:{y}"] = c
        table.append({"geo": g, "name": name[g], "path": path_of(inp, g),
                      "rank": put(f"table:{g}:rank", str(rank_in[ry][g])), "cells": cells})

    # the CSV: one row per unit and year, at both prices, with the rank in the years every unit has
    both = [(g, y) for g, _ in now for y in years if y in cur[g] and y in con[g]]
    csv_rows = [[name[g], y, bare(cur[g][y].value), bare(con[g][y].value), str(rank_in[y][g]) if y in full else "",
                 cur[g][y].dataset] for g, y in both]

    absent = sorted(name[g] for g, t in inp.types.items() if t != "country" and g not in units)
    notes = [f"The sources have no figures for {text._and(absent)}."] if absent else []
    notes.append(f"{name[gsdp.JK]} is left out of growth and rank changes: its figures before {gsdp.JK_SINCE} include Ladakh.")

    other = "p" if m == "g" else "g"
    o_top, o_val = gsdp.ranking(inp, CUR[other], gsdp.rank_year(inp, CUR[other], units))[0]
    v["other_top"] = fmt.indian(o_val) if other == "p" else fmt.lakh_crore(o_val)
    related = [
        {"q": "Which state has the highest per capita income?", "a": f"{name[o_top]}, with ₹{v['other_top']} in {ry}.",
         "href": PATH["p"]},
        {"q": "What is the difference between GDP and GSDP?",
         "a": "GSDP (Gross State Domestic Product) is GDP measured for one state: the value of what it produces in a year.",
         "href": None},
        {"q": "Do the state figures add up to the GDP of India?",
         "a": "No. Some states and UTs have no figure here, and national GDP is compiled separately.", "href": None},
    ] if m == "g" else [
        {"q": "Which state has the largest GDP?", "a": f"{name[o_top]}, with ₹{v['other_top']} lakh crore in {ry}.",
         "href": PATH["g"]},
        {"q": "Which is the poorest state in India?", "a": f"By income per person in {ry}: {name[low]}, with {lead[low]}.",
         "href": f"/economy/{slugs.POOREST}/"},
        {"q": "Is per capita income the same as a salary?",
         "a": "No. It is net output divided by the whole population, including children and others who do not earn.",
         "href": None},
    ]
    obs = [o for g in units for s in (cur[g], con[g]) for o in s.values()]
    return {
        "page_id": PAGE_ID[m], "path": PATH[m], "measure": m, "first": first, "latest": latest, "rank_year": ry,
        "n_rank": n, "years": list(reversed(years)), "values": v, "answer": {"text": answer, "figure": None},
        "csv_rows": csv_rows, "stand": stand, "bars": {"growth": bars}, "table": table, "summary": summary, "card": card, "related": related,
        "notes": text.notes_for(None, {"notes": notes}, inp), "obs": obs, "datasets": {o.dataset for o in obs},
    }
