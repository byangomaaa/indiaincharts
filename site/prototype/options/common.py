"""Shared pieces for the design options of the "GDP of {state}" prototype.

Every number comes from ../gsdp_model.py (MoSPI NAS, base 2011-12). The options differ in
layout, type and colour only; content blocks, charts and scripts are built here once.
"""
import json
import math
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gsdp_model import *  # noqa: E402,F401,F403

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------- extra facts used by the new blocks (all computed or explicitly labelled) ----------
gsdp_prev_lc = lakh_crore(gsdp_cur[prev])
# State budget projection: cited by PRS from Maharashtra's budget documents; NOT yet verified
# against the state's own PDF (docs/licences/state-budgets.md). Prototype only.
BUDGET = {"Maharashtra": {"year": "2026-27", "crore": 5408594}}.get(STATE)
my_share = gsdp_cur[rank_year] / sum(v for v, _ in gsdp_rank) * 100

# ---------- tile-grid map (abstract layout, NOT a boundary map; no official boundaries needed) ----------
# (col, row, code) per state/UT; names match the MoSPI dataset where it reports.
TILES = {
    "Jammu & Kashmir": (2, 0, "JK"), "Ladakh": (3, 0, "LA"),
    "Punjab": (2, 1, "PB"), "Himachal Pradesh": (3, 1, "HP"),
    "Chandigarh": (1, 2, "CH"), "Haryana": (2, 2, "HR"), "Delhi": (3, 2, "DL"), "Uttarakhand": (4, 2, "UK"),
    "Rajasthan": (2, 3, "RJ"), "Uttar Pradesh": (3, 3, "UP"), "Bihar": (4, 3, "BR"), "Sikkim": (5, 3, "SK"),
    "Arunachal Pradesh": (7, 3, "AR"),
    "Gujarat": (1, 4, "GJ"), "Madhya Pradesh": (2, 4, "MP"), "Chhattisgarh": (3, 4, "CG"), "Jharkhand": (4, 4, "JH"),
    "West Bengal": (5, 4, "WB"), "Assam": (6, 4, "AS"), "Nagaland": (7, 4, "NL"),
    "Dadra & Nagar Haveli and Daman & Diu": (0, 5, "DD"), "Maharashtra": (2, 5, "MH"), "Telangana": (3, 5, "TS"),
    "Odisha": (4, 5, "OD"), "Meghalaya": (6, 5, "ML"), "Manipur": (7, 5, "MN"),
    "Goa": (1, 6, "GA"), "Karnataka": (2, 6, "KA"), "Andhra Pradesh": (3, 6, "AP"), "Tripura": (6, 6, "TR"),
    "Mizoram": (7, 6, "MZ"),
    "Lakshadweep": (0, 7, "LD"), "Kerala": (2, 7, "KL"), "Tamil Nadu": (3, 7, "TN"), "Puducherry": (4, 7, "PY"),
    "Andaman & Nicobar Islands": (6, 7, "AN"),
}
RAMP = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]  # dataviz default sequential blue
RAMP_INK = ["#0e2a4d", "#0e2a4d", "#ffffff", "#ffffff", "#ffffff"]


def tile_map(cell=44, gap=4, show_legend=True, label_values=False):
    vals = {s: v for v, s in gsdp_rank}
    ordered = sorted(vals.values())
    # quintile bins by rank, so each colour step holds ~6 states
    def step(v):
        return min(4, int(ordered.index(v) * 5 / len(ordered)))
    cols, rows = 8, 8
    W, H = cols * (cell + gap), rows * (cell + gap)
    out = []
    for name, (c, r, code) in TILES.items():
        x, y = c * (cell + gap), r * (cell + gap)
        v = vals.get(name)
        mine = name == STATE
        if v is None:
            out.append(f'<g class="tile nodata"><title>{e(name)}: no {rank_year} GSDP in the MoSPI state series</title>'
                       f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="4"/>'
                       f'<text x="{x + cell / 2}" y="{y + cell / 2 + 4}" text-anchor="middle">{code}</text></g>')
            continue
        s = step(v)
        rk = [st for _, st in gsdp_rank].index(name) + 1
        out.append(f'<g class="tile{" mine" if mine else ""}"><title>{e(name)}: ₹{lakh_crore(v)} lakh crore, rank {rk} ({rank_year})</title>'
                   f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="4" style="fill:var(--t{s},{RAMP[s]})"/>'
                   f'<text x="{x + cell / 2}" y="{y + cell / 2 + 4}" text-anchor="middle" style="fill:var(--ti{s},{RAMP_INK[s]})">{code}</text></g>')
    legend = ""
    if show_legend:
        lo, hi = lakh_crore(ordered[0], 1), lakh_crore(ordered[-1], 1)
        sw = "".join(f'<rect x="{i * 26}" y="0" width="24" height="10" rx="2" style="fill:var(--t{i},{c})"/>' for i, c in enumerate(RAMP))
        legend = (f'<g class="tlegend" transform="translate(0,{H + 6})">{sw}'
                  f'<text x="0" y="26">₹{lo}</text><text x="{5 * 26 - 2}" y="26" text-anchor="end">₹{hi} lakh cr</text>'
                  f'<rect x="150" y="0" width="10" height="10" rx="2" class="nd"/><text x="166" y="10">no data</text></g>')
    return (f'<svg viewBox="0 0 {W} {H + (34 if show_legend else 0)}" class="tilemap" role="img" '
            f'aria-label="Tile map of Indian states and UTs shaded by GSDP, {rank_year}. {e(STATE)} is outlined. '
            f'Grey tiles have no figure in the MoSPI state series.">' + "".join(out) + legend + "</svg>")


# ---------- India map from official boundaries (data/geo/india-states.json, built by pipeline/geo/india_map.py) ----------
GEO_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(OUT_DIR))), "data/geo/india-states.json")
ALIASES = {"nct of delhi": "delhi", "national capital territory of delhi": "delhi", "pondicherry": "puducherry",
           "orissa": "odisha", "uttaranchal": "uttarakhand", "andaman and nicobar": "andaman and nicobar islands",
           "the dadra and nagar haveli and daman and diu": "dadra and nagar haveli and daman and diu"}


def _norm(name):
    name = "".join(ch for ch in unicodedata.normalize("NFKD", name) if not unicodedata.combining(ch))  # ARUNĀCHAL -> ARUNACHAL
    n = re.sub(r"[^a-z ]", " ", name.lower().replace("&", " and "))
    n = re.sub(r"\s+", " ", n).strip()
    return ALIASES.get(n, n)


CANON = {_norm(k): k for k in TILES}  # 36 states/UTs, MoSPI spellings where MoSPI reports


def has_real_map():
    return os.path.exists(GEO_JSON)


def india_map(marker_below_px2=60):
    geo = json.load(open(GEO_JSON, encoding="utf-8"))
    units, disputed = {}, []
    for raw, u in geo["units"].items():
        key = _norm(raw)
        if key.startswith("disputed"):
            disputed.append((raw, u))
            continue
        if key not in CANON:
            raise SystemExit(f"Boundary unit '{raw}' does not match any state/UT name; add an alias (geography rule: fail loudly)")
        units[CANON[key]] = u
    missing = set(TILES) - set(units)
    if missing:
        raise SystemExit(f"Boundary file lacks: {sorted(missing)}")
    vals = {s: v for v, s in gsdp_rank}
    ordered = sorted(vals.values())
    step = lambda v: min(4, int(ordered.index(v) * 5 / len(ordered)))
    shapes, marks, mine = [], [], ""
    for name, u in sorted(units.items(), key=lambda kv: -kv[1]["area_px"]):
        v = vals.get(name)
        if v is None:
            tip, fill, cls = f"{e(name)}: no {rank_year} GSDP in the MoSPI state series", "var(--nd)", "nodata"
        else:
            rk = [st for _, st in gsdp_rank].index(name) + 1
            s_ = step(v)
            tip, fill, cls = f"{e(name)}: ₹{lakh_crore(v)} lakh crore, rank {rk} ({rank_year})", f"var(--t{s_},{RAMP[s_]})", ""
        path = f'<path d="{u["d"]}" style="fill:{fill}"/>'
        if name == STATE:  # halo underneath, then the outline, so the selected state shows on any shade
            mine = (f'<g class="st mine"><title>{tip}</title><path d="{u["d"]}" class="halo"/>{path}'
                    f'<path d="{u["d"]}" class="ring"/></g>')
        else:
            shapes.append(f'<g class="st {cls}"><title>{tip}</title>{path}</g>')
        if u["area_px"] < marker_below_px2:
            cx, cy = u["c"]
            marks.append(f'<g class="mk"><title>{tip}</title><circle cx="{cx}" cy="{cy}" r="12" class="hit"/>'
                         f'<circle cx="{cx}" cy="{cy}" r="3.5" style="fill:{fill}"/></g>')
    for raw, u in disputed:  # inter-state boundary disputes are still India: neutral fill, named in the tooltip
        between = raw[raw.find("(") + 1:raw.rfind(")")] if "(" in raw else raw
        between = "".join(ch for ch in unicodedata.normalize("NFKD", between) if not unicodedata.combining(ch)).title()
        shapes.append(f'<g class="st dispute"><title>Area under inter-state boundary dispute ({e(between)}), as shown by Survey of India</title>'
                      f'<path d="{u["d"]}" style="fill:var(--nd)"/></g>')
    W, H = geo["width"], geo["height"]
    lo, hi = lakh_crore(ordered[0], 1), lakh_crore(ordered[-1], 1)
    sw = "".join(f'<rect x="{i * 34}" y="0" width="32" height="12" rx="2" style="fill:var(--t{i},{c})"/>' for i, c in enumerate(RAMP))
    legend = (f'<g class="mlegend" transform="translate(8,{H + 14})">{sw}<text x="0" y="32">₹{lo}</text>'
              f'<text x="{5 * 34 - 2}" y="32" text-anchor="end">₹{hi} lakh cr</text>'
              f'<rect x="196" y="0" width="12" height="12" rx="2" style="fill:var(--nd)"/><text x="214" y="11">no data</text></g>')
    return (f'<svg viewBox="0 0 {W} {H + 52}" class="indiamap" role="img" aria-label="Map of India by state and UT, shaded by GSDP in '
            f'{rank_year}. {e(STATE)} is outlined. Grey: no figure in the MoSPI state series.">'
            + "".join(shapes) + mine + "".join(marks) + legend + "</svg>")


MAP_CREDIT = "Boundaries: Survey of India (Administrative Boundary Database, 1:1M), simplified by IndiaInCharts."


def hero_map():
    """Real map when the processed boundary file exists, else the tile map."""
    if has_real_map():
        return (india_map(), f"Shade = GSDP, {rank_year}; grey = no figure. {MAP_CREDIT}")
    return (tile_map(), f"Each square is a state or UT, placed roughly where it sits. Shade = GSDP, {rank_year}.")


# ---------- charts ----------
def nice_max(v):
    mag = 10 ** math.floor(math.log10(v))
    return next((m * mag for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10) if v <= m * mag), 10 * mag)


def nice_step(ymax):
    """Largest 'nice' step (1, 2, 2.5, 5 x 10^k) that splits ymax into at most 6 equal parts."""
    mag = 10 ** math.floor(math.log10(ymax / 5))
    for m in (1, 2, 2.5, 5, 10):
        st = m * mag
        if ymax / st <= 6 and abs(ymax / st - round(ymax / st)) < 1e-9:
            return st, round(ymax / st)
    return ymax / 5, 5


def line_chart(W=720, H=340, L=56, R=128, T=24, B=40, every=2, fs=13, idp="d"):
    cur = [gsdp_cur[y] / 1e5 for y in years]
    con = [gsdp_con[y] / 1e5 for y in years]
    ymax = nice_max(max(cur))
    stepv, ticks = nice_step(ymax)
    n = len(years)
    x = lambda i: L + i * (W - L - R) / (n - 1)
    yv = lambda v: T + (H - T - B) * (1 - v / ymax)
    grid = "".join(
        f'<line class="grid" x1="{L}" x2="{W - R}" y1="{yv(k * stepv):.1f}" y2="{yv(k * stepv):.1f}"/>'
        f'<text class="tick" x="{L - 8}" y="{yv(k * stepv) + 4:.1f}" text-anchor="end">{k * stepv:g}</text>' for k in range(ticks + 1))
    xt = "".join(f'<text class="tick" x="{x(i):.1f}" y="{H - B + 20}" text-anchor="middle">{y[:4]}–{y[-2:]}</text>'
                 for i, y in enumerate(years) if (i % every == 0 and n - 1 - i >= every * 0.6) or i == n - 1)
    path = lambda vals: "M" + " L".join(f"{x(i):.1f},{yv(v):.1f}" for i, v in enumerate(vals))
    colw = (W - L - R) / (n - 1)
    hits = "".join(
        f'<rect class="hit" x="{x(i) - colw / 2:.1f}" y="{T}" width="{colw:.1f}" height="{H - T - B}" '
        f'data-year="{y}" data-cur="{lakh_crore(gsdp_cur[y])}" data-con="{lakh_crore(gsdp_con[y])}" '
        f'data-g="{pct(growth_real[y]) if growth_real.get(y) is not None else "—"}" '
        f'data-x="{x(i):.1f}" data-ycur="{yv(cur[i]):.1f}" data-ycon="{yv(con[i]):.1f}"/>' for i, y in enumerate(years))
    xe = x(n - 1)
    return f'''<svg viewBox="0 0 {W} {H}" class="chart line" role="img" aria-labelledby="tt-{idp} td-{idp}" data-w="{W}" style="--fs:{fs}px">
<title id="tt-{idp}">{e(STATE)} GSDP, {first} to {latest}</title>
<desc id="td-{idp}">Line chart in lakh crore rupees. At current prices GSDP rose from {lakh_crore(gsdp_cur[first])} to {facts["gsdp_latest_lc"]}; at 2011-12 prices from {lakh_crore(gsdp_con[first])} to {lakh_crore(gsdp_con[latest])}.</desc>
{grid}<line class="axis" x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}"/>{xt}
<text class="unit" x="{L}" y="{T - 8}">₹ lakh crore</text>
<path class="ln s1" d="{path(cur)}"/><path class="ln s2" d="{path(con)}"/>
<circle class="dot s1f" cx="{xe:.1f}" cy="{yv(cur[-1]):.1f}" r="4"/><circle class="dot s2f" cx="{xe:.1f}" cy="{yv(con[-1]):.1f}" r="4"/>
<text class="lbl" x="{xe + 10:.1f}" y="{yv(cur[-1]) + 4:.1f}">Current prices</text>
<text class="lbl" x="{xe + 10:.1f}" y="{yv(con[-1]) + 4:.1f}">2011-12 prices</text>
<line class="xhair" x1="0" x2="0" y1="{T}" y2="{H - B}" visibility="hidden"/>
<circle class="dot s1f hcur" r="5" visibility="hidden"/><circle class="dot s2f hcon" r="5" visibility="hidden"/>
{hits}</svg>'''


def bar_chart(top=10, W=720, rowh=30, L=150, R=96, fs=14):
    rows = gsdp_rank[:top]
    if STATE not in [s for _, s in rows]:
        rows = rows[:top - 1] + [(gsdp_cur[rank_year], STATE)]
    H = rowh * len(rows) + 8
    vmax = rows[0][0] / 1e5
    out = []
    for i, (v, s) in enumerate(rows):
        w = (W - L - R) * (v / 1e5) / vmax
        y = 4 + i * rowh
        rk = [st for _, st in gsdp_rank].index(s) + 1
        out.append(f'<g class="bar{" mine" if s == STATE else ""}"><title>{e(s)}: ₹{lakh_crore(v)} lakh crore ({rank_year}), rank {rk}</title>'
                   f'<text class="blabel" x="{L - 10}" y="{y + rowh / 2 + 4:.1f}" text-anchor="end">{e(s)}</text>'
                   f'<rect x="{L}" y="{y + 6}" width="{max(w, 2):.1f}" height="{rowh - 12}" rx="3"/>'
                   f'<text class="bval" x="{L + w + 8:.1f}" y="{y + rowh / 2 + 4:.1f}">₹{lakh_crore(v, 1)}</text></g>')
    return (f'<svg viewBox="0 0 {W} {H}" class="chart bars" style="--fs:{fs}px" role="img" aria-label="Top {len(rows)} states and UTs by GSDP, '
            f'{rank_year}, lakh crore rupees">' + "".join(out) + "</svg>")


def trend_block():
    """Phone and desktop versions of the trend chart; CSS shows one (.m / .d)."""
    return (f'<div class="chartbox m">{line_chart(W=400, H=300, L=34, R=92, T=22, B=34, every=4, fs=12, idp="m")}<div class="tip" hidden></div></div>'
            f'<div class="chartbox d">{line_chart()}<div class="tip" hidden></div></div>')


def bars_block(top=10):
    return (f'<div class="m">{bar_chart(top, W=400, rowh=30, L=112, R=52, fs=13)}</div>'
            f'<div class="d">{bar_chart(top)}</div>')


RESP_CSS = ".chartbox{position:relative}.m{display:block}.d{display:none}@media (min-width:640px){.m{display:none}.d{display:block}}" \
           ".chart .tick,.chart .unit,.chart .lbl,.bars .blabel,.bars .bval{font-size:var(--fs)}"


def infographic(c):
    """1200x675 share image. c = colours/fonts dict for the option's brand."""
    top5 = gsdp_rank[:5]
    vmax = top5[0][0]
    bars = ""
    for i, (v, s) in enumerate(top5):
        w = 440 * v / vmax
        y = 292 + i * 54
        hi = s == STATE
        bars += (f'<rect x="680" y="{y}" width="{w:.0f}" height="40" rx="4" fill="{c["hi"] if hi else c["bar"]}"/>'
                 f'<text x="694" y="{y + 27}" font-size="20" font-weight="600" fill="{c["hi_ink"] if hi else c["bar_ink"]}" font-family="{c["body"]}">{e(s)}</text>'
                 f'<text x="{680 + w + 10:.0f}" y="{y + 27}" font-size="18" fill="{c["muted"]}" font-family="{c["body"]}">{lakh_crore(v, 1)}</text>')
    headline = f"{STATE} is India's largest state economy" if my_rank == 1 else f"{STATE} ranks {facts['rank']} by state GDP"
    return f'''<svg viewBox="0 0 1200 675" class="info" role="img" aria-label="Infographic: {e(headline)}. GSDP ₹{facts["gsdp_latest_lc"]} lakh crore in {latest}.">
<rect width="1200" height="675" fill="{c["bg"]}"/>{c.get("deco", "")}
<text x="64" y="100" font-size="28" font-weight="600" fill="{c["muted"]}" font-family="{c["body"]}">GDP of {e(STATE)}, {latest}</text>
<text x="64" y="160" font-size="44" font-weight="700" fill="{c["ink"]}" font-family="{c["display"]}">{e(headline)}</text>
<text x="60" y="330" font-size="{c.get("num_size", 128)}" font-weight="700" fill="{c["ink"]}" font-family="{c["display"]}">₹{facts["gsdp_latest_lc"]}</text>
<text x="66" y="384" font-size="32" fill="{c["ink"]}" font-family="{c["body"]}">lakh crore, current prices</text>
<text x="66" y="446" font-size="26" font-weight="600" fill="{c["accent"]}" font-family="{c["body"]}">Real growth {facts["growth_real_latest"]}% in {latest}</text>
<text x="680" y="272" font-size="20" fill="{c["muted"]}" font-family="{c["body"]}">Top 5 by GSDP, {rank_year}, ₹ lakh crore</text>
{bars}
<text x="64" y="612" font-size="18" fill="{c["muted"]}" font-family="{c["body"]}">Source: MoSPI (eSankhyiki), state GSDP, 2011-12 base. Chart: IndiaInCharts, CC BY 4.0</text>
<text x="64" y="644" font-size="20" font-weight="600" fill="{c["ink"]}" font-family="{c["body"]}">indiaincharts.com{URL_PATH}</text>
<text x="1136" y="644" font-size="24" font-weight="700" fill="{c["accent"]}" text-anchor="end" font-family="{c["display"]}">IndiaInCharts</text>
</svg>'''


# ---------- text blocks ----------
def summary_html():
    return "".join(f"<p>{p}</p>" for p in summary_paras)


def table_html(spark=False):
    vmax = max(gsdp_cur[y] for y in years)
    rows = []
    for y in reversed(years):
        bar = (f'<td class="spark" aria-hidden="true"><span style="--w:{gsdp_cur[y] / vmax * 100:.1f}%"></span></td>' if spark else "")
        rows.append(f"<tr><th scope=\"row\">{y}</th><td>{lakh_crore(gsdp_cur[y])}</td>{bar}<td>{lakh_crore(gsdp_con[y])}</td>"
                    f"<td>{pct(growth_real[y]) if growth_real.get(y) is not None else '—'}</td>"
                    f"<td>{indian(pc_cur[y]) if pc_cur.get(y) else '—'}</td></tr>")
    spark_th = '<td class="spark" aria-hidden="true"></td>' if spark else ""
    return (f'<table id="data-table"><caption>{e(STATE)} GSDP by year. GSDP in ₹ lakh crore; per-capita NSDP in ₹. '
            f'Source: MoSPI.</caption><thead><tr><th scope="col" tabindex="0">Year</th><th scope="col" tabindex="0">GSDP, current prices</th>'
            f'{spark_th}<th scope="col" tabindex="0">GSDP, 2011-12 prices</th><th scope="col" tabindex="0">Real growth</th>'
            f'<th scope="col" tabindex="0">Income per person</th></tr></thead><tbody>{"".join(rows)}</tbody></table>')


def why_differ_items():
    items = [(f"₹{facts['gsdp_latest_lc']} lakh crore", f"{latest}, MoSPI estimate at current prices. This page's headline."),
             (f"₹{gsdp_prev_lc} lakh crore", f"{prev}, MoSPI. Many sites still quote the previous year.")]
    if BUDGET:
        items.append((f"₹{lakh_crore(BUDGET['crore'])} lakh crore",
                      f"{BUDGET['year']}, the state budget's projection: a target set before the year ends, not a measurement."))
    items.append(("Older or rounder numbers", "Earlier MoSPI releases before revisions, or figures converted to US dollars at different exchange rates."))
    return items


def budget_note():
    if not BUDGET:
        return None
    return (f"₹{lakh_crore(BUDGET['crore'])} lakh crore",
            f"{STATE}'s budget projects GSDP of ₹{lakh_crore(BUDGET['crore'])} lakh crore for {BUDGET['year']}. "
            "This is the state government's estimate, not a statistical one, so it is not used in ranks or the table.",
            "Prototype: figure cited by PRS from the budget documents, not yet checked against the state's own PDF.")


method_rows = [
    ("Dataset", "National Accounts Statistics: state GSDP, NSDP and per-capita NSDP (MoSPI, eSankhyiki)."),
    ("Base year", "2011-12. MoSPI has moved national GDP to a 2022-23 base; state series on the new base are not yet published."),
    ("Prices", "“Current prices” are in each year’s rupees. “2011-12 prices” remove inflation and give real growth."),
    ("Coverage", f"{n_rank} states and UTs report. Ranks use {rank_year}, the latest year with all of them; {latest} has {latest_reporting} so far."),
    ("Units", "1 lakh crore rupees = 1 trillion rupees = 10¹² rupees."),
    ("Revisions", "Recent years are revised in later releases. We keep every release and log changes on the corrections page."),
]

COMMON_JS = r"""
(function () {
  var root = document.documentElement, tb = document.getElementById("theme-toggle");
  if (tb) {
    var eff = function () { var t = root.getAttribute("data-theme"); return t || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"); };
    var label = function () { var next = eff() === "dark" ? "light" : "dark"; tb.textContent = next === "dark" ? "Dark theme" : "Light theme"; tb.setAttribute("aria-label", "Switch to " + next + " theme"); };
    try { var s = localStorage.getItem("iic-theme"); if (s === "light" || s === "dark") root.setAttribute("data-theme", s); } catch (e) {}
    label();
    tb.addEventListener("click", function () { var n = eff() === "dark" ? "light" : "dark"; root.setAttribute("data-theme", n); label(); try { localStorage.setItem("iic-theme", n); } catch (e) {} });
  }
  document.querySelectorAll(".chartbox").forEach(function (box) {
    var svg = box.querySelector("svg.line"), tip = box.querySelector(".tip");
    if (!svg || !tip) return;
    var W = +svg.dataset.w, xh = svg.querySelector(".xhair"), hc = svg.querySelector(".hcur"), hk = svg.querySelector(".hcon");
    var show = function (r) {
      var s = svg.getBoundingClientRect().width / W;
      xh.setAttribute("x1", r.dataset.x); xh.setAttribute("x2", r.dataset.x);
      hc.setAttribute("cx", r.dataset.x); hc.setAttribute("cy", r.dataset.ycur);
      hk.setAttribute("cx", r.dataset.x); hk.setAttribute("cy", r.dataset.ycon);
      [xh, hc, hk].forEach(function (n) { n.setAttribute("visibility", "visible"); });
      tip.innerHTML = "<strong>" + r.dataset.year + "</strong><br>Current prices: ₹" + r.dataset.cur + " lakh cr<br>2011-12 prices: ₹" + r.dataset.con + " lakh cr<br>Real growth: " + r.dataset.g;
      tip.style.left = Math.min(Math.max(r.dataset.x * s, 96), box.clientWidth - 96) + "px";
      tip.style.top = (r.dataset.ycur * s) + "px"; tip.hidden = false;
    };
    svg.querySelectorAll(".hit").forEach(function (r) { r.addEventListener("mouseenter", function () { show(r); }); r.addEventListener("touchstart", function () { show(r); }, { passive: true }); });
    svg.addEventListener("mouseleave", function () { tip.hidden = true; [xh, hc, hk].forEach(function (n) { n.setAttribute("visibility", "hidden"); }); });
  });
  var eb = document.getElementById("embed-btn"), ec = document.getElementById("embed-code");
  if (eb && ec) eb.addEventListener("click", function () { ec.hidden = !ec.hidden; eb.setAttribute("aria-expanded", !ec.hidden); });
  var cb = document.getElementById("csv-btn");
  if (cb) cb.addEventListener("click", function () {
    var t = cb.textContent;
    if (navigator.clipboard) navigator.clipboard.writeText(window.IIC_CSV).then(function () { cb.textContent = "Copied"; setTimeout(function () { cb.textContent = t; }, 1500); });
  });
  var table = document.getElementById("data-table");
  if (table) table.querySelectorAll("thead th").forEach(function (th) {
    var col = th.cellIndex;
    var sort = function () {
      var dir = th.getAttribute("aria-sort") === "descending" ? "ascending" : "descending";
      table.querySelectorAll("thead th").forEach(function (h) { h.removeAttribute("aria-sort"); });
      th.setAttribute("aria-sort", dir);
      var rows = Array.prototype.slice.call(table.tBodies[0].rows);
      var key = function (tr) { var t = tr.cells[col].textContent.replace(/[,%₹+]/g, "").replace("−", "-"); var n = parseFloat(t); return isNaN(n) ? t : n; };
      rows.sort(function (a, b) { var x = key(a), y = key(b); return (x > y ? 1 : x < y ? -1 : 0) * (dir === "ascending" ? 1 : -1); });
      rows.forEach(function (r) { table.tBodies[0].appendChild(r); });
    };
    th.addEventListener("click", sort);
    th.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); sort(); } });
  });
})();
"""


def head(title_suffix, fonts_href, css, theme_color):
    fonts = (f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             f'<link rel="stylesheet" href="{fonts_href}">' if fonts_href else "")
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta name="theme-color" content="{theme_color}">
<title>GDP of {e(STATE)} {latest}: ₹{facts["gsdp_latest_lc"]} lakh crore{title_suffix}</title>
<meta name="description" content="{e(STATE)} GDP (GSDP) is ₹{facts["gsdp_latest_lc"]} lakh crore in {latest}. Trend since {first}, real growth, rank among states and income per person, from MoSPI data.">
<link rel="canonical" href="https://indiaincharts.com{URL_PATH}">
{fonts}
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
<style>{css}</style>
</head>'''


def proto_bar(name, cls="proto"):
    return (f'<div class="{cls}" role="note">Design option {e(name)}. Prototype for review: real MoSPI data (fetched {FETCHED}); '
            f'buttons are placeholders. <a href="index.html">All options</a></div>')


def tail():
    return f"<script>window.IIC_CSV = {json.dumps(csv_text)};{COMMON_JS}</script>\n</body>\n</html>\n"


def write(fname, page):
    path = os.path.join(OUT_DIR, fname)
    open(path, "w").write(page)
    return path, len(page.encode())
