"""Shared data model for the "GDP of {state}" prototypes.

Every number shown on any prototype page comes from here (MoSPI NAS state accounts, base 2011-12).
Import with `from gsdp_model import *`; the state comes from argv[1] (default Maharashtra).
"""
import html
import json
import math
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATE = sys.argv[1] if len(sys.argv) > 1 else "Maharashtra"
RAW = json.load(open(os.path.join(ROOT, "data/raw/prototype/nas-state-2011-12.json")))
D = RAW["data"]
FETCHED = RAW["fetched"]
BUILT = date.today()
SLUG = re.sub(r"[^a-z0-9]+", "-", STATE.lower()).strip("-")
URL_PATH = f"/economy/gsdp/{SLUG}/"
e = html.escape


# ---------- number formatting (Indian conventions) ----------
def num(v):
    return float(v) if v not in (None, "") else None


def indian(n, dec=0):
    """12345678 -> 1,23,45,678 (Indian digit grouping)."""
    s = f"{abs(n):.{dec}f}"
    whole, _, frac = s.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
        whole = head + "," + tail
    return ("-" if n < 0 else "") + whole + ("." + frac if frac else "")


def lakh_crore(crore, dec=2):
    return f"{crore / 1e5:.{dec}f}"


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def pct(v, sign=True):
    return (f"{v:+.1f}" if sign else f"{v:.1f}").replace("-", "−") + "%"


ALL_UNITS = [  # 28 states + 8 UTs, MoSPI spellings where MoSPI reports
    "Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh",
    "Dadra & Nagar Haveli and Daman & Diu", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu & Kashmir",
    "Jharkhand", "Karnataka", "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal"]


# ---------- data ----------
def series(code, state, field):
    rows = [r for r in D[code] if r["state"] == state]
    return {r["year"]: num(r[field]) for r in rows}


gsdp_cur = series("23", STATE, "current_price")
gsdp_con = series("23", STATE, "constant_price")
growth_real = series("26", STATE, "constant_price")
growth_nom = series("26", STATE, "current_price")
pc_cur = series("25", STATE, "current_price")
years = sorted(y for y in gsdp_cur if gsdp_cur[y] is not None)
latest, first = years[-1], years[0]

# Ranks use the latest year in which every reporting state/UT has a value.
all_states = sorted({r["state"] for r in D["23"]})
def complete_year(code):
    ys = sorted({r["year"] for r in D[code]})
    for y in reversed(ys):
        vals = [num(r["current_price"]) for r in D[code] if r["year"] == y]
        if vals and all(v is not None for v in vals):
            return y
rank_year = complete_year("23")
def ranking(code, year):
    rows = [(num(r["current_price"]), r["state"]) for r in D[code] if r["year"] == year and num(r["current_price"])]
    return sorted(rows, reverse=True)
gsdp_rank = ranking("23", rank_year)
pc_rank = ranking("25", rank_year)
my_rank = [s for _, s in gsdp_rank].index(STATE) + 1
my_pc_rank = [s for _, s in pc_rank].index(STATE) + 1
n_rank = len(gsdp_rank)
runner_up = gsdp_rank[1] if my_rank == 1 else gsdp_rank[0]
ratio_to_next = gsdp_cur[rank_year] / runner_up[0]

nominal_multiple = gsdp_cur[latest] / gsdp_cur[first]
real_multiple = gsdp_con[latest] / gsdp_con[first]
n_years = years.index(latest) - years.index(first)
real_cagr = (real_multiple ** (1 / n_years) - 1) * 100
contractions = [y for y in years[1:] if growth_real.get(y) is not None and growth_real[y] < 0]
prev = years[-2]
latest_reporting = sum(1 for r in D["23"] if r["year"] == latest and num(r["current_price"]))

# ---------- facts -> prose (every number here comes from the variables above) ----------
facts = {
    "gsdp_latest_lc": lakh_crore(gsdp_cur[latest]),
    "growth_real_latest": f"{growth_real[latest]:.1f}",
    "growth_real_prev": f"{growth_real[prev]:.1f}",
    "nominal_multiple": f"{nominal_multiple:.1f}",
    "real_multiple": f"{real_multiple:.2f}",
    "real_cagr": f"{real_cagr:.1f}",
    "rank": ordinal(my_rank),
    "ratio_next": f"{ratio_to_next:.2f}",
    "runner_up": runner_up[1],
    "runner_up_lc": lakh_crore(runner_up[0]),
    "pc_latest": indian(pc_cur[latest]),
    "pc_rank": ordinal(my_pc_rank),
}

direct_answer = (
    f"{STATE}'s GDP (Gross State Domestic Product) was <strong>₹{facts['gsdp_latest_lc']} lakh crore</strong> "
    f"in {latest} at current prices, "
    + (f"the largest of any state or UT in {rank_year}" if my_rank == 1 else f"{facts['rank']} among states and UTs in {rank_year}")
    + f" (MoSPI, 2011-12 base)."
)

summary_paras = [
    f"{STATE}'s economy grew <strong>{facts['growth_real_latest']}%</strong> in real terms in {latest}, "
    f"after {facts['growth_real_prev']}% in {prev}. At current prices its GSDP reached ₹{facts['gsdp_latest_lc']} lakh crore.",
    f"Since {first}, the economy has grown {facts['nominal_multiple']} times at current prices and "
    f"{facts['real_multiple']} times after adjusting for prices, an average real growth of {facts['real_cagr']}% a year."
    + (f" The only year of real contraction was {', '.join(contractions)} ({pct(growth_real[contractions[0]])})." if len(contractions) == 1 else ""),
    (f"In {rank_year}, the latest year with a figure for every reporting state and UT ({n_rank} of {len(ALL_UNITS)}), {STATE} ranked "
     f"<strong>{facts['rank']}</strong> by GSDP"
     + (f", {facts['ratio_next']} times the size of second-placed {facts['runner_up']} (₹{facts['runner_up_lc']} lakh crore)." if my_rank == 1 else ".")),
    f"{STATE}'s income per person (per-capita net state domestic product) was ₹{facts['pc_latest']} in {latest}, "
    f"and in {rank_year} it ranked <strong>{facts['pc_rank']}</strong> of {n_rank}.",
]

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "options"))
from textstd import source_line, csv_credit  # noqa: E402
credit = source_line("MoSPI", "National Accounts Statistics, state series", "2011-12 base", f"fetched {FETCHED}")
csv_text = "year,gsdp_current_crore,gsdp_2011_12_prices_crore,real_growth_pct,per_capita_nsdp_current_rupees\n" + "".join(
    f"{y},{gsdp_cur[y]:.0f},{gsdp_con[y]:.0f},{growth_real.get(y) if growth_real.get(y) is not None else ''},{pc_cur.get(y) or ''}\n"
    for y in years) + csv_credit([credit], URL_PATH)
embed = (f'<iframe src="https://indiaincharts.com/embed{URL_PATH}" width="100%" height="420" '
         f'style="border:0" loading="lazy" title="GDP of {STATE}"></iframe>\n'
         f'<p>Chart: <a href="https://indiaincharts.com{URL_PATH}">IndiaInCharts</a> (CC BY 4.0). Data: MoSPI.</p>')

jsonld = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "Dataset", "name": f"GDP (GSDP) of {STATE}, {first} to {latest}",
         "description": f"Gross State Domestic Product of {STATE} at current and 2011-12 prices, real growth and per-capita NSDP.",
         "creator": {"@type": "Organization", "name": "Ministry of Statistics and Programme Implementation (MoSPI)"},
         "temporalCoverage": f"{first[:4]}/{int(latest[:4]) + 1}",
         "spatialCoverage": {"@type": "Place", "name": f"{STATE}, India"},
         "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv",
                          "contentUrl": f"https://indiaincharts.com{URL_PATH}data.csv"},
         "isAccessibleForFree": True},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://indiaincharts.com/"},
            {"@type": "ListItem", "position": 2, "name": "Economy", "item": "https://indiaincharts.com/economy/"},
            {"@type": "ListItem", "position": 3, "name": "State GDP", "item": "https://indiaincharts.com/economy/gsdp/ranking/"},
            {"@type": "ListItem", "position": 4, "name": STATE, "item": f"https://indiaincharts.com{URL_PATH}"}]},
    ],
}

others = [s for _, s in gsdp_rank if s != STATE][:4]
related_q = [
    (f"What is the per capita income of {STATE}?", f"₹{facts['pc_latest']} in {latest}: income per person, measured as per-capita NSDP at current prices.", f"/economy/per-capita-income/{SLUG}/"),
    ("Which is the richest state in India?", f"By total GSDP in {rank_year}: {gsdp_rank[0][1]}. By income per person: {pc_rank[0][1]}.", "/economy/richest-state/"),
    (f"How fast is {STATE}'s economy growing?", f"{facts['growth_real_latest']}% in real terms in {latest}.", f"#trend"),
    (f"Why are {STATE}'s figures on the 2011-12 base?", "MoSPI has moved national GDP to a 2022-23 base, but state series on the new base are not yet published.", "#method"),
]
