"""Ranking facts for the 'richest state' and 'poorest state' pages (spec 2026-12-17).
Every value comes from MoSPI NAS (gsdp_model.D), except MPI, which is NITI Aayog's National MPI 2023
(pipeline/manual/niti/mpi-2023-states.csv, checked against the report; docs/licences/niti-aayog.md)."""
import csv
import os

from gsdp_model import D, num, lakh_crore, indian, complete_year, ALL_UNITS


MPI_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pipeline", "manual", "niti", "mpi-2023-states.csv")
MPI_ALL_INDIA_ROW = "India"
# The one printed name that differs from the project's unit names (MoSPI spellings). The report prints "Kerala", as ALL_UNITS does;
# when ALL_UNITS moves to "Keralam", add "Kerala": "Keralam" here. Any other unmatched name raises.
MPI_NAMES = {"Dadra & Nagar Haveli & Daman & Diu": "Dadra & Nagar Haveli and Daman & Diu"}


def load_mpi(path=MPI_CSV):
    """NITI Aayog National MPI 2023, headcount ratio (% of people multidimensionally poor, NFHS-5 2019-21).
    Returns (values by unit, all-India figure, rows as printed). An unmatched name raises."""
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    values, india = {}, None
    for r in rows:
        name, v = r["state_as_printed"], float(r["h_2019_21"])
        if name == MPI_ALL_INDIA_ROW:
            india = v
            continue
        unit = MPI_NAMES.get(name, name)
        if unit not in ALL_UNITS:
            raise ValueError(f"MPI name {name!r} does not match a unit")
        if unit in values:
            raise ValueError(f"MPI unit {unit!r} appears twice")
        values[unit] = v
    if india is None:
        raise ValueError("MPI file has no India row")
    return values, india, rows


MPI_VALUES, MPI_INDIA, _MPI_ROWS = load_mpi()
MPI_SOURCE_LONG = "NITI Aayog, National Multidimensional Poverty Index: A Progress Review 2023 (NFHS-5, 2019-21)"


def _measure(key, code, label, unit, fmt, fmt_n, year=None):
    year = year or complete_year(code)
    vals = {r["state"]: num(r["current_price"]) for r in D[code] if r["year"] == year and num(r["current_price"])}
    return dict(key=key, label=label, unit=unit, year=year, values=vals, fmt=fmt, fmt_n=fmt_n,
                ranked=sorted(((v, s) for s, v in vals.items()), reverse=True))


def gsdp_measure():
    return _measure("g", "23", "Total GDP", "₹ lakh crore", lambda v: f"₹{lakh_crore(v)} lakh crore", lambda v: lakh_crore(v))


def pc_measure():
    return _measure("p", "25", "Income per person", "₹ per person", lambda v: f"₹{indian(v)}", lambda v: indian(v))


def mpi_measure():
    return dict(key="m", label="Share of people in multidimensional poverty", unit="%", year="2019-21", all_india=MPI_INDIA,
                values=dict(MPI_VALUES), fmt=lambda v: f"{v:.2f}%", fmt_n=lambda v: f"{v:.2f}",
                ranked=sorted(((v, s) for s, v in MPI_VALUES.items()), reverse=True))


def _missing(*measures):
    have = set().union(*(m["values"] for m in measures))
    return sorted(u for u in ALL_UNITS if u not in have)


def richest_facts(g, p):
    rg, rp = [s for _, s in g["ranked"]], [s for _, s in p["ranked"]]
    return dict(lead_g=(g["ranked"][0][1], g["ranked"][0][0]), lead_p=(p["ranked"][0][1], p["ranked"][0][0]),
                top3_g=[(s, v) for v, s in g["ranked"][:3]], top3_p=[(s, v) for v, s in p["ranked"][:3]],
                up_rank_g=rg.index("Uttar Pradesh") + 1, up_rank_p=rp.index("Uttar Pradesh") + 1,
                ratio_top_bottom_p=p["ranked"][0][0] / p["ranked"][-1][0],
                n_ranked_g=len(rg), n_ranked_p=len(rp), missing=_missing(g, p))


def poorest_facts(p, m):
    low = p["ranked"][::-1]
    return dict(low_p=(low[0][1], low[0][0]), low3_p=[(s, v) for v, s in low[:3]],
                high_m=(m["ranked"][0][1], m["ranked"][0][0]), high3_m=[(s, v) for v, s in m["ranked"][:3]],
                n_ranked_p=len(low), n_ranked_m=len(m["ranked"]), missing_p=_missing(p),
                india_m=m["all_india"], lead_over_india_m=m["ranked"][0][0] / m["all_india"])
