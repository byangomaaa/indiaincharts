"""All-India CPI (Combined, General, 2012=100) for the calculator prototype. Arithmetic mirrored in calc.js."""
import json
import os
import functools
import operator

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                    "data/raw/prototype/cpi-2012-combined-general.json")


def from_months(months):
    # annual mean adds left to right, as calc.js does (sum() is compensated and can differ by one ulp)
    months = dict(sorted(months.items()))
    years = {}
    for k, v in months.items():
        years.setdefault(int(k[:4]), []).append(v)
    return dict(months=months, years={y: functools.reduce(operator.add, v) / 12 for y, v in years.items() if len(v) == 12},
                first=next(iter(months)), latest=list(months)[-1])


def load(path=DATA):
    with open(path) as fh:
        raw = json.load(fh)
    return from_months({k: v for k, v in raw["series"]})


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
    return dict(value=round(amount * ratio, 2), ratio=ratio, annual_rate=rate, years=years, reverse=span < 0)


def decade_rows(s, to):
    return [(str(y), convert(s, 100, str(y), to)["value"]) for y in (2013, 2015, 2020, 2025) if y in s["years"] and _t(str(y)) < _t(to)]
