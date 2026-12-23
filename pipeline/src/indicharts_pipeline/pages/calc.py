"""Facts for the inflation calculator: the default result, chart, table and the index file the page script reads.

The arithmetic (from_months, index_at, convert, decade_rows) is moved verbatim from site/prototype/cpi_model.py;
site/prototype/options/calc.js mirrors it. Everything else is ported from site/prototype/options/t_calc.py build().
"""
import functools
import operator

from . import fmt, slugs
from .load import Inputs, Obs

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def from_months(months):
    # annual mean adds left to right, as calc.js does (sum() is compensated and can differ by one ulp)
    months = dict(sorted(months.items()))
    years = {}
    for k, v in months.items():
        years.setdefault(int(k[:4]), []).append(v)
    return dict(months=months, years={y: functools.reduce(operator.add, v) / 12 for y, v in years.items() if len(v) == 12},  # noqa: C408
                first=next(iter(months)), latest=list(months)[-1])


MAX_AMOUNT = 1e15  # larger amounts are invalid, as in calc.js


def _yrange(s):
    return int(s["first"][:4]), int(s["latest"][:4])


def index_at(s, when):
    try:
        return s["months"][when] if len(when) == 7 else s["years"][int(when)]
    except (KeyError, ValueError):
        a, b = _yrange(s)
        raise ValueError(f"Choose a year from {a} to {b}.")


def _t(when):  # position in years, months mid-year for annual values
    return int(when[:4]) + ((int(when[5:7]) - 0.5) / 12 if len(when) == 7 else 0.5)


def convert(s, amount, frm, to):
    if not isinstance(amount, (int, float)) or not 0 < amount <= MAX_AMOUNT:
        raise ValueError("Enter an amount above zero.")
    i0, i1 = index_at(s, frm), index_at(s, to)
    span = _t(to) - _t(frm)
    if span == 0:
        raise ValueError("Choose two different dates.")
    years = abs(span)
    ratio = i1 / i0  # to earlier than from: the value in the earlier period's prices
    chrono = i1 / i0 if span > 0 else i0 / i1  # later index over earlier, so the rate is positive when prices rose, either direction
    rate = round((chrono ** (1 / years) - 1) * 100, 1) if years >= 1 else None
    return dict(value=round(amount * ratio, 2), ratio=ratio, annual_rate=rate, years=years, reverse=span < 0)  # noqa: C408


def decade_rows(s, to):
    return [(str(y), convert(s, 100, str(y), to)["value"]) for y in (2013, 2015, 2020, 2025) if y in s["years"] and _t(str(y)) < _t(to)]


def month_label(k: str) -> str:
    return f"{MON[int(k[5:7]) - 1]} {k[:4]}"


def _inr(v: float, places: int = 2) -> str:
    return fmt.indian(v, places)


def page_facts(inp: Inputs) -> dict:
    s = from_months({k: o.value for k, o in inp.cpi.items()})
    years = sorted(s["years"])
    if len(years) < 2:
        raise ValueError(f"the calculator needs at least two complete years of CPI, has {years}")
    first_year, last_year = years[0], years[-1]
    latest = s["latest"]
    lm = month_label(latest)
    r = convert(s, 100, str(first_year), latest)
    rate = r["annual_rate"] + 0.0 if r["annual_rate"] is not None else None
    v: dict[str, str] = {
        "amount": "100", "first_year": str(first_year), "last_year": str(last_year), "latest_year": latest[:4],
        "value": _inr(r["value"]), "year_span": str(last_year - first_year),
    }
    if rate is not None:
        v["rate"] = f"{rate:.1f}"
    default = {"amount": 100, "from": str(first_year), "to": latest,
               "lead": f"₹100 in {first_year} =", "value_str": f"₹{_inr(r['value'])}", "when": f"in {lm}",
               "rate_str": "" if rate is None else f"Average inflation {rate:.1f}% a year"}

    answer_text = f"{default['lead']} **{default['value_str']}** {default['when']}."
    if default["rate_str"]:
        answer_text += f" {default['rate_str']}."
    months = [{"value": k, "label": month_label(k)} for k in reversed(list(s["months"])) if k[:4] == latest[:4]]
    months += [{"value": str(y), "label": str(y)} for y in reversed(years)]
    for y in years:
        v[f"year:{y}"] = str(y)

    chart = [(str(y), convert(s, 100, str(first_year), str(y))["value"] if y > first_year else 100.0) for y in years]
    for y, val in chart:
        v[f"chart:{y}"] = _inr(val)
    end_label = _inr(chart[-1][1], 0)
    v["chart_end"] = end_label

    rows = decade_rows(s, str(last_year))
    table = [{"year": y, "value_str": f"₹{_inr(val)}"} for y, val in rows]
    for y, val in rows:
        v[f"table:{y}"] = _inr(val)

    notes = ["Annual figures use the average of the twelve monthly indices.",
             f"The result above uses the latest month, {lm}. The table uses yearly averages."]
    # the card's claim: the average rate over the card's own period (first year to last full year, as its figure and
    # chart); the page's answer keeps the rate to the latest month
    card_rate = convert(s, 100, str(first_year), str(last_year))["annual_rate"]
    if card_rate is not None:
        v["card_rate"] = f"{card_rate + 0.0:.1f}"
    claim = ([f"Prices rose {v['card_rate']}% a year on average, {v['first_year']}–{v['last_year']}"]
             if card_rate is not None else [])
    obs: list[Obs] = list(inp.cpi.values())
    return {
        "page_id": slugs.CALC, "path": f"/tools/{slugs.CALC}/",
        "answer": {"text": answer_text, "figure": default["value_str"]}, "default": default,
        "table_heading": f"₹100 in earlier years, in {last_year} prices", "months": months, "chart": chart, "table": table,
        "index_json": {"months": s["months"], "first": s["first"], "latest": latest},
        "values": v, "summary": [], "notes": notes, "obs": obs, "datasets": {o.dataset for o in obs},
        "card": {"title": f"₹100 in {first_year} is worth", "figure": f"₹{end_label}", "unit": f"in {last_year} prices",
                 "year": str(last_year), "chart_label": f"Value by year, {first_year}–{last_year}", "claim": claim,
                 "label": f"Share card: ₹100 in {first_year} is worth ₹{end_label} in {last_year} prices."},
    }
