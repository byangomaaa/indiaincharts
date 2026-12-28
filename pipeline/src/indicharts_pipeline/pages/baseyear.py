"""Facts for "GDP base year of India": the national base year, which states have published GSDP on it, and how far it
moves their figures.

The status of each state is data/state_base_year.csv, from a check of the states' own websites; "published" must agree
with the state documents loaded (Inputs.new_base). A change here compares the same year on the two bases; it is never a
growth rate. `values` holds every printed number, as in gsdp.py.
"""
import re
from datetime import date

from . import fmt, gsdp, slugs, text
from .load import NEW_BASE, Inputs

PAGE_ID = "gdp-base-year"
PATH = text.BASE_YEAR
OLD_BASE = "2011-12"
# PIB, "Understanding the New Series of GDP: Frequently Asked Questions", 27 February 2026 (FaqDetails, NoteId 157582)
NATIONAL_DATE = date(2026, 2, 27)

STATUS = {   # in the order of the table and the legend: label, and the map shade (None: hatched)
    "published": ("Published on 2022-23", 4),
    "announced": ("Announced, document awaited", 2),
    "old": ("Own site still on 2011-12", 1),
    "none": ("No new-base figure found", 0),
    "unread": ("State GDP page not found or not readable", None),
}
NUMBER = re.compile(r"\d+")


def _signed(x: float) -> str:
    return fmt.pct(x)


def _finding(changes: dict[str, dict[str, float]], inp: Inputs, v: dict[str, str]) -> str:
    """What the new base did to each state's GDP; for more than two states, the range over all of them."""
    every = [x for c in changes.values() for x in c.values()]
    if len(changes) > 2:
        return f"The new base changes state GDP by {_signed(min(every))} to {_signed(max(every))}"
    parts = []
    for g, c in changes.items():
        up, n = sum(x > 0 for x in c.values()), len(c)
        word, k = ("raised", up) if up * 2 >= n else ("lowered", n - up)
        some = ""
        if k < n:
            v[f"moved:{g}"], v[f"years:{g}"] = str(k), str(n)
            some = f" in {k} of {n} years"
        parts.append(f"{word} {fmt.poss(inp.names[g], '’')} GDP{some}")
    return "The new base " + " and ".join(parts)


def page_facts(inp: Inputs) -> dict:
    name, rows = inp.names, inp.base_status
    units = {g for g, t in inp.types.items() if t != "country"}
    if set(rows) != units:
        raise ValueError(f"state_base_year.csv: units differ from geography.csv: {sorted(set(rows) ^ units)}")
    if bad := {r["status"] for r in rows.values()} - set(STATUS):
        raise ValueError(f"state_base_year.csv: unknown status {sorted(bad)}")
    of = {s: sorted((g for g, r in rows.items() if r["status"] == s), key=lambda g: name[g]) for s in STATUS}
    if set(of["published"]) != set(inp.new_base):
        raise ValueError(f"state_base_year.csv: published {of['published']}, but documents are loaded for "
                         f"{sorted(inp.new_base)}")
    checked = max(date.fromisoformat(r["checked"]) for r in rows.values())
    v = {"n": str(len(units)), "n_published": str(len(of["published"])), "n_unread": str(len(of["unread"])),
         "day_national": str(NATIONAL_DATE.day), "day_checked": str(checked.day)}
    v |= {f"n:{s}": str(len(gs)) for s, gs in of.items()}

    # --- the same year on both bases, at current prices
    old = inp.nas["gsdp_current"]
    new = {g: inp.new_base[g].series["gsdp_current_2022_23"] for g in of["published"]}
    changes: dict[str, dict[str, float]] = {}
    table, obs, raw = [], [], []
    for g in of["published"]:
        for y in sorted(new[g]):
            o = old[g].get(y)
            cells = [fmt.indian(new[g][y].value), fmt.indian(o.value) if o else "—"]
            v[f"table:{g}:{y}:new"] = cells[0]
            obs.append(new[g][y])
            change = "—"
            if o:
                obs.append(o)
                x = (new[g][y].value / o.value - 1) * 100
                changes.setdefault(g, {})[y] = x
                v[f"table:{g}:{y}:old"], v[f"change:{g}:{y}"] = cells[1], f"{abs(x):.1f}"
                change = _signed(x)
            table.append({"label": f"{name[g]} {y}", "cells": [*cells, change]})
            raw.append((g, y, new[g][y], o, change))
    span = max(abs(x) for c in changes.values() for x in c.values())
    bars = [{"name": f"{name[g]} {y}", "value": x, "frac": abs(x) / span, "neg": x < 0, "value_str": _signed(x),
             "title": f"{name[g]} {y}: {_signed(x)} on the new base"} for g, c in changes.items() for y, x in c.items()]
    finding = _finding(changes, inp, v)

    # --- status of every state and UT
    status = []
    for s, (label, _) in STATUS.items():
        for g in of[s]:
            note = rows[g]["note"]
            if s == "published":
                nb = inp.new_base[g]
                note = f"{nb.document}, {fmt.date_long(nb.published)}"
            v.update({f"note:{g}:{i}": t for i, t in enumerate(NUMBER.findall(note))})
            status.append({"geo": g, "name": name[g], "label": label, "note": note})

    pub = [name[g] for g in of["published"]]
    who = text._and(pub) if len(pub) <= 3 else f"{len(pub)} states and UTs"
    answer = (f"The base year of India's GDP is **{NEW_BASE}**. It replaced {OLD_BASE} on {fmt.date_long(NATIONAL_DATE)}. "
              f"States are moving one by one: {who} {'has' if len(pub) == 1 else 'have'} published their GDP on the new base.")
    waiting = [name[g] for g in of["announced"]]
    awaited = (f" {text._and(waiting)} {'has' if len(waiting) == 1 else 'have'} announced figures; the document is awaited."
               if waiting else "")
    stand = [
        {"label": "Base year of India’s GDP", "figure": NEW_BASE,
         "sub": f"Before {fmt.date_long(NATIONAL_DATE)}: {OLD_BASE}."},
        {"label": "States and UTs with GDP on the new base", "figure": f"{v['n_published']} of {v['n']}",
         "sub": f"Found on their own websites; {v['n_unread']} had no readable GDP page.{awaited}"},
        {"label": "State ranking on the new base", "figure": "Not yet",
         "sub": f"MoSPI has published no state figures on it. Every rank on IndiCharts uses {OLD_BASE}."},
    ]

    def dated(g: str) -> str:
        nb = inp.new_base[g]
        return f"{fmt.poss(name[g], '’')} {nb.document.lower()} is dated {fmt.date_long(nb.published)}"
    effect = []
    for g, c in changes.items():
        y = max(c)
        effect.append(f"For {y}, the new base puts {fmt.poss(name[g], '’')} GSDP {fmt.one(abs(c[y]))}% "
                      f"{'higher' if c[y] > 0 else 'lower'} than the {OLD_BASE} base, at ₹{fmt.indian(new[g][y].value)} crore.")
    summary = [
        (f"India’s national GDP has been measured on the {NEW_BASE} base since {fmt.date_long(NATIONAL_DATE)}, when MoSPI "
         "released its new series. The states compile their own GDP and update their base year to match."),
        (f"A check of {v['n']} states and UTs on {fmt.date_long(checked)} found {v['n_published']} with GDP on the new base; for "
         f"{v['n_unread']}, no state GDP page could be read. " + ". ".join(dated(g) for g in of["published"]) + "."),
        " ".join(effect),
    ]
    v.update({f"day:{g}": str(inp.new_base[g].published.day) for g in of["published"]})

    first, latest = min(y for s in new.values() for y in s), max(y for s in new.values() for y in s)
    card = {"title": "GDP base year of India", "figure": NEW_BASE, "unit": f"replaced {OLD_BASE} on {fmt.date_long(NATIONAL_DATE)}",
            "claim": [f"On the new base: {who}"], "year": NEW_BASE,
            "bars_title": f"State GDP on the {NEW_BASE} base, {fmt.date_long(checked)}",
            "label": f"Share card: GDP base year of India, {NEW_BASE}. It replaced {OLD_BASE} on {fmt.date_long(NATIONAL_DATE)}."}
    related = [
        {"q": "Which state has the largest GDP?",
         "a": f"{name[gsdp.ranking(inp, 'gsdp_current', gsdp.rank_year(inp, 'gsdp_current', gsdp.ranked_units(inp)))[0][0]]}, "
              f"on the {OLD_BASE} base.", "href": text.STATEWISE["g"]},
        {"q": "Can growth be computed from an old-base year to a new-base year?",
         "a": "No. The result would mix the change in the economy with the change in method.", "href": None},
        {"q": "Is the base year of the Consumer Price Index the same?",
         "a": "No. MoSPI’s current CPI series has 2024 as its base year.", "href": f"/tools/{slugs.CALC}/"},
    ]
    csv_rows = [[name[g], STATUS["published"][0], y, f"{n.value:.2f}".rstrip("0").rstrip("."), f"{o.value:.0f}" if o else "", c, inp.new_base[g].publisher]
                for g, y, n, o, c in raw]
    csv_rows += [[r["name"], r["label"], "", "", "", "", ""] for r in status if r["geo"] not in inp.new_base]
    return {
        "page_id": PAGE_ID, "path": PATH, "first": first, "latest": latest, "checked": checked.isoformat(), "values": v,
        "answer": {"text": answer, "figure": None}, "stand": stand, "finding": finding, "bars": {"change": bars}, "table": table,
        "status": status, "summary": summary, "card": card, "related": related, "csv_rows": csv_rows,
        "notes": ["“No new-base figure found” means none was found on the pages opened, not that none exists."],
        "obs": obs, "datasets": {o.dataset for o in obs},
    }
