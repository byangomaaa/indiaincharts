"""Generate pipeline/tests/fixtures/prototype-golden.json from the prototype models.

Run on the owner's Mac (needs the git-ignored data/raw/prototype/ snapshot):
    python3 site/prototype/tests/make_golden.py > pipeline/tests/fixtures/prototype-golden.json
Every value is the exact string the prototype page printed. No source data is written.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROTO))
NAS = os.path.join(ROOT, "data/raw/prototype/nas-state-2011-12.json")
if not os.path.exists(NAS):
    sys.stderr.write("data/raw/prototype/nas-state-2011-12.json is missing; run this on the owner's Mac.\n")
    sys.exit(1)

STATE = "Maharashtra"
sys.argv = ["x", STATE]
sys.path[:0] = [PROTO, os.path.join(PROTO, "options")]

import gsdp_model as gm  # noqa: E402
import rank_model as rm  # noqa: E402
import cpi_model as cm  # noqa: E402


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def state_block():
    table = []
    for y in reversed(gm.years):
        g = gm.growth_real.get(y)
        table.append([y, gm.lakh_crore(gm.gsdp_cur[y]), gm.lakh_crore(gm.gsdp_con[y]),
                      gm.pct(g) if g is not None else "",
                      gm.indian(gm.pc_cur[y]) if gm.pc_cur.get(y) else "—"])
    return {"latest": gm.latest, "rank_year": gm.rank_year, "facts": dict(gm.facts),
            "direct_answer_text": plain(gm.direct_answer),
            "summary_text": [plain(p) for p in gm.summary_paras], "table": table}


def richest_block():
    g, p = rm.gsdp_measure(), rm.pc_measure()
    f = rm.richest_facts(g, p)
    pair_g = lambda s, v: [s, gm.lakh_crore(v)]
    pair_p = lambda s, v: [s, gm.indian(v)]
    return {"lead_g": pair_g(*f["lead_g"]), "lead_p": pair_p(*f["lead_p"]),
            "top3_g": [pair_g(s, v) for s, v in f["top3_g"]], "top3_p": [pair_p(s, v) for s, v in f["top3_p"]],
            "n_ranked_g": f["n_ranked_g"], "n_ranked_p": f["n_ranked_p"], "year_g": g["year"], "year_p": p["year"]}


def poorest_block():
    p, m = rm.pc_measure(), rm.mpi_measure()
    f = rm.poorest_facts(p, m)
    two = lambda s, v: [s, f"{v:.2f}"]
    return {"low_p": [f["low_p"][0], gm.indian(f["low_p"][1])],
            "low3_p": [[s, gm.indian(v)] for s, v in f["low3_p"]],
            "high_m": two(*f["high_m"]), "high3_m": [two(s, v) for s, v in f["high3_m"]],
            "india_m": f"{f['india_m']:.2f}"}


def calc_block():
    s = cm.load()
    cases = []
    for a, b in [("2013", "2025"), ("2015", "2025"), ("2020", "2025"), ("2025", "2013"), ("2025", "2015"), ("2025", "2020")]:
        r = cm.convert(s, 100, a, b)
        cases.append({"amount": 100, "from": a, "to": b, "value": r["value"], "annual_rate": r["annual_rate"]})
    return {"cases": cases, "decade_rows": [[y, v] for y, v in cm.decade_rows(s, "2025")]}


golden = {"note": "Computed strings from the prototype models (gsdp_model, rank_model, cpi_model) on the 2026-10-09 MoSPI snapshot; no source data.",
          "state": {STATE: state_block()}, "richest": richest_block(), "poorest": poorest_block(), "calc": calc_block()}
print(json.dumps(golden, ensure_ascii=False, indent=2))
