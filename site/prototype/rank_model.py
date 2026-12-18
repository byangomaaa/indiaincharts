"""Ranking facts for the 'richest state' and 'poorest state' pages (spec 2026-12-17).
Every value comes from MoSPI NAS (gsdp_model.D), except MPI, which is a labelled sample until
the owner downloads NITI Aayog's report (docs/licences/niti-aayog.md)."""
from gsdp_model import D, num, lakh_crore, indian, complete_year, ALL_UNITS


# SAMPLE ONLY: NITI Aayog National MPI 2023 headcount ratios (NFHS-5, 2019-21), as recalled; to be replaced by
# figures read from the report (pipeline/manual/niti/) before any page is published.
MPI_SAMPLE = {"Bihar": 33.76, "Jharkhand": 28.81, "Meghalaya": 27.79, "Uttar Pradesh": 22.93, "Madhya Pradesh": 20.63}


def _measure(key, code, label, unit, fmt, fmt_n, year=None):
    year = year or complete_year(code)
    vals = {r["state"]: num(r["current_price"]) for r in D[code] if r["year"] == year and num(r["current_price"])}
    return dict(key=key, label=label, unit=unit, year=year, values=vals, sample=False, fmt=fmt, fmt_n=fmt_n,
                ranked=sorted(((v, s) for s, v in vals.items()), reverse=True))


def gsdp_measure():
    return _measure("g", "23", "Total GDP", "₹ lakh crore", lambda v: f"₹{lakh_crore(v)} lakh crore", lambda v: lakh_crore(v))


def pc_measure():
    return _measure("p", "25", "Income per person", "₹ per person", lambda v: f"₹{indian(v)}", lambda v: indian(v))


def mpi_measure():
    return dict(key="m", label="Share of people in multidimensional poverty", unit="%", year="2019-21", sample=True,
                values=dict(MPI_SAMPLE), fmt=lambda v: f"{v:.2f}%", fmt_n=lambda v: f"{v:.2f}",
                ranked=sorted(((v, s) for s, v in MPI_SAMPLE.items()), reverse=True))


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
                n_ranked_p=len(low), n_ranked_m=len(m["ranked"]), missing_p=_missing(p))
