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
RANK_TOP = 10  # bars shown in the ranking chart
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


def _tenths(t):
    return round(float(t) * 10)


def _fmt_tenths(n):
    whole, frac = divmod(abs(n), 10)
    t = (str(whole) if whole or not frac else "") + (f".{frac}" if frac else "")
    return ("-" if n < 0 else "") + (t or "0")


def ring_area(sub):
    """Absolute area of one ring 'M x y l dx dy ... z' in map units squared (shoelace)."""
    head, _, body = sub[1:-1].partition("l")
    x, y = (float(t) for t in head.replace("-", " -").split())
    pts, n = [(x, y)], [float(t) for t in body.replace("-", " -").split()]
    for dx, dy in zip(n[::2], n[1::2]):
        x, y = x + dx, y + dy
        pts.append((x, y))
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))) / 2


MIN_RING_AREA = 30  # rings smaller than this (islands, slivers; about 30 px² at map scale) are never simplified


def compact_path(d, min_l1=5):
    """Shorten a boundary path 'M x y l dx dy ... z' (one decimal, relative moves): vertices closer than min_l1 tenths of a
    map unit (about 0.5 px on screen) to the previous kept vertex are folded into the next move. Every kept vertex is an
    original vertex, so the outline moves by well under a pixel and every ring closes exactly where it did."""
    out = []
    for sub in re.findall(r"M[^Mz]*z", d):
        if ring_area(sub) < MIN_RING_AREA:  # boundaries are never cropped: small rings keep every vertex
            out.append(sub)
            continue
        head, _, body = sub[1:-1].partition("l")
        x0, y0 = (_tenths(t) for t in head.replace("-", " -").split())
        nums = [_tenths(t) for t in body.replace("-", " -").split()]
        segs, ax, ay = [], 0, 0
        for dx, dy in zip(nums[::2], nums[1::2]):
            ax, ay = ax + dx, ay + dy
            if abs(ax) + abs(ay) >= min_l1:
                segs.append([ax, ay]); ax = ay = 0
        if ax or ay:
            if segs:
                segs[-1][0] += ax; segs[-1][1] += ay
            else:
                segs.append([ax, ay])
        toks = [_fmt_tenths(v) for sg in segs for v in sg]
        txt = "".join((" " if i and not t.startswith("-") else "") + t for i, t in enumerate(toks))
        out.append(f"M{_fmt_tenths(x0)} {_fmt_tenths(y0)}l{txt}z")
    return "".join(out)


import maplabels as ML  # noqa: E402


def _map_units():
    """Load the boundary file. Returns (units {canonical name: unit}, disputed [(raw name, unit)], width, height).
    Fails loudly on an unknown or missing state name (geography rule)."""
    geo = json.load(open(GEO_JSON, encoding="utf-8"))
    units, disputed = {}, []
    for raw, u in geo["units"].items():
        u = dict(u, d=compact_path(u["d"]))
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
    return units, disputed, geo["width"], geo["height"]


_HATCH = ('<defs><pattern id="nd-hatch" patternUnits="userSpaceOnUse" width="5" height="5" patternTransform="rotate(45)">'
          '<rect width="5" height="5" style="fill:var(--nd)"/><line x1="0" y1="0" x2="0" y2="5" style="stroke:var(--muted);stroke-width:1.1"/>'
          '</pattern></defs>')


def _dispute_shape(raw, u):
    """Inter-state boundary disputes are still India: neutral fill, named in the tooltip."""
    between = raw[raw.find("(") + 1:raw.rfind(")")] if "(" in raw else raw
    between = "".join(ch for ch in unicodedata.normalize("NFKD", between) if not unicodedata.combining(ch)).title()
    return (f'<g class="st dispute"><title>Area under inter-state boundary dispute ({e(between)}), as shown by Survey of India</title>'
            f'<path d="{u["d"]}" style="fill:var(--nd)"/></g>')


def india_map(marker_below_px2=60, mine_word="outlined"):
    units, disputed, W, H = _map_units()
    vals = {s: v for v, s in gsdp_rank}
    ordered = sorted(vals.values())
    step = lambda v: min(4, int(ordered.index(v) * 5 / len(ordered)))
    shapes, marks, mine = [], [], ""
    for name, u in sorted(units.items(), key=lambda kv: -kv[1]["area_px"]):
        v = vals.get(name)
        if v is None:
            tip, fill, cls = f"{e(name)}: no {rank_year} GSDP in the MoSPI state series", "url(#nd-hatch)", "nodata"
        else:
            rk = [st for _, st in gsdp_rank].index(name) + 1
            s_ = step(v)
            tip, fill, cls = f"{e(name)}: ₹{lakh_crore(v)} lakh crore, rank {rk} ({rank_year})", f"var(--t{s_})", ""
        path = f'<path d="{u["d"]}" style="fill:{fill}"/>'
        if name == STATE:  # one shape drawn three times: halo underneath, the fill, then the outline
            mine = (f'<g class="st mine"><title>{tip}</title><defs><path id="mine-shape" d="{u["d"]}" fill-rule="evenodd"/></defs>'
                    f'<use href="#mine-shape" class="halo"/><use href="#mine-shape" class="shape" style="fill:{fill}"/>'
                    f'<use href="#mine-shape" class="ring"/></g>')
        else:
            shapes.append(f'<g class="{("st " + cls).strip()}"><title>{tip}</title>{path}</g>')
        if u["area_px"] < marker_below_px2:
            cx, cy = u["c"]
            marks.append(f'<g class="mk"><title>{tip}</title><circle cx="{cx}" cy="{cy}" r="12" class="hit"/>'
                         f'<circle cx="{cx}" cy="{cy}" r="3.5" style="fill:{fill}"/></g>')
    for raw, u in disputed:
        shapes.append(_dispute_shape(raw, u))
    hatch = _HATCH
    sh = ML.shapes_for(units, disputed, W, H, [n for n, u in units.items() if u["area_px"] < marker_below_px2])
    bins = {s: step(v) for s, v in vals.items()}
    labels, _ = ML.label_markup(sh, "g", {s: ML.fmt_label("g", v) for s, v in vals.items()}, bins,
                                STATE if mine_word != "outlined" else None)  # shown in red: the label is on the red fill
    return (f'<svg viewBox="0 0 {W} {H}" class="indiamap" data-lf="{ML.SIZES}" role="img" aria-label="Map of India by state and UT, shaded by GSDP in '
            f'{rank_year}, darker is larger. {e(STATE)} is {mine_word}. Hatched: no figure in the MoSPI state series.">'
            + hatch + "".join(shapes) + mine + "".join(marks) + labels + f'<text class="wm" x="0" y="{H - 6}">IndiaInCharts</text></svg>')


def map_legend():
    """HTML legend for the map: five shades with the GSDP range each covers, plus hatched 'no data'."""
    ordered = sorted(v for v, _ in gsdp_rank)
    groups = [[] for _ in range(5)]
    for i, v in enumerate(ordered):
        groups[min(4, int(i * 5 / len(ordered)))].append(v)
    items = "".join(f'<li><i style="background:var(--t{k})"></i>₹{lakh_crore(g[0], 1)}–{lakh_crore(g[-1], 1)}</li>' for k, g in enumerate(groups))
    return (f'<div class="mlegend"><p>GSDP, {rank_year}, ₹ lakh crore</p>'
            f'<ul>{items}<li><i class="hatch"></i>No data</li></ul></div>')


# ---------- two-measure map and bar lists (ranking pages) ----------
# One SVG carries every measure as classes; the checked radio (#m-{key}) picks the colouring through :has() in measure_css.

def _bins(m):
    """Quintile bin 0-4 per state, over the states that have a value (same rule as india_map)."""
    ordered = sorted(m["values"].values())
    return {s: min(4, int(ordered.index(v) * 5 / len(ordered))) for s, v in m["values"].items()}


def _leader(m):
    """The state shown in red: highest value, or lowest when the measure has lead="min" (m.get("lead", "max"))."""
    return (m["ranked"][-1] if m.get("lead", "max") == "min" else m["ranked"][0])[1]


def measure_map(measures, aria, marker_below_px2=60):
    """One <svg class="indiamap mm"> for all `measures` (dicts from rank_model).
    Each state group gets: `st`, `{key}{bin}` or `{key}nd` per measure, and `lead-{key}` on the measure's leader.
    The leader is the highest value unless the measure dict has lead="min" (the one place the choice is stored;
    rank_bars reads it too), e.g. measure_map([g, dict(p, lead="min")], aria) marks the lowest income. Small units also get a marker (classes `mk`, `{key}{bin}`, `ld-{key}`).
    No fill is set inline: measure_css colours the map by the checked switch."""
    units, disputed, W, H = _map_units()
    bins = {m["key"]: _bins(m) for m in measures}
    lead_of = {m["key"]: _leader(m) for m in measures}
    shapes, marks = [], []
    for name, u in sorted(units.items(), key=lambda kv: -kv[1]["area_px"]):
        cls, tips = [], []
        for m in measures:
            k, v = m["key"], m["values"].get(name)
            if v is None:
                cls.append(f"{k}nd")
                tips.append(f'{m["label"]}: no figure')
            else:
                cls.append(f"{k}{bins[k][name]}")
                tips.append(f'{m["label"]}: {m["fmt"](v)} ({m["year"]})')
        tip = f"{e(name)}. " + "; ".join(e(t) for t in tips)
        mk_cls = " ".join(cls)
        lead = "".join(f" lead-{k}" for k, n in lead_of.items() if n == name)
        shapes.append(f'<g class="st {mk_cls}{lead}"><title>{tip}</title><path d="{u["d"]}"/></g>')
        if u["area_px"] < marker_below_px2:
            cx, cy = u["c"]
            ld = "".join(f" ld-{k}" for k, n in lead_of.items() if n == name)
            marks.append(f'<g class="mk {mk_cls}{ld}"><title>{tip}</title><circle cx="{cx}" cy="{cy}" r="12" class="hit"/>'
                         f'<circle cx="{cx}" cy="{cy}" r="3.5"/></g>')
    for raw, u in disputed:
        shapes.append(_dispute_shape(raw, u))
    sh = ML.shapes_for(units, disputed, W, H, [n for n, u in units.items() if u["area_px"] < marker_below_px2])
    labels = "".join(ML.label_markup(sh, m["key"], {s: ML.fmt_label(m["key"], v) for s, v in m["values"].items()},
                                     bins[m["key"]], lead_of[m["key"]], f' data-m="{m["key"]}"')[0] for m in measures)
    return (f'<svg viewBox="0 0 {W} {H}" class="indiamap mm" data-lf="{ML.SIZES}" role="img" aria-label="{e(aria)}">'
            + _HATCH + "".join(shapes) + "".join(marks) + labels + f'<text class="wm" x="0" y="{H - 6}">IndiaInCharts</text></svg>')


def measure_css(measures):
    """CSS for the switch: radios #m-{key} inside .rk. Colours map paths and markers, and hides every
    [data-m] block (bars, legend) that belongs to another measure."""
    out = []
    for m in measures:
        k = m["key"]
        sw = f".rk:has(#m-{k}:checked)"
        for n in range(5):
            out.append(f"{sw} .mm .{k}{n} path{{fill:var(--t{n})}}{sw} .mm .mk.{k}{n} circle:not(.hit){{fill:var(--t{n})}}")
        out.append(f"{sw} .mm .{k}nd path{{fill:url(#nd-hatch)}}{sw} .mm .mk.{k}nd circle:not(.hit){{fill:url(#nd-hatch)}}")
        out.append(f"{sw} .mm .lead-{k} path{{fill:var(--hl)}}{sw} .mm .mk.ld-{k} circle:not(.hit){{fill:var(--hl)}}")
        out.append(f'{sw} [data-m]:not([data-m="{k}"]){{display:none}}')
    return "".join(out)


def measure_legend(m):
    """Legend for one measure: five shades with the range each covers (number-only via m["fmt_n"], else m["fmt"]),
    plus hatched 'no figure'. The unit is in the heading."""
    f = m.get("fmt_n", m["fmt"])
    ordered = sorted(m["values"].values())
    groups = [[] for _ in range(5)]
    for i, v in enumerate(ordered):
        groups[min(4, int(i * 5 / len(ordered)))].append(v)
    rng = lambda g: e(f(g[0])) if f(g[0]) == f(g[-1]) else f"{e(f(g[0]))}\u2013{e(f(g[-1]))}"
    items = "".join(f'<li><i style="background:var(--t{n})"></i>{rng(g)}</li>' for n, g in enumerate(groups) if g)
    return (f'<div class="mlegend" data-m="{m["key"]}"><p>{e(m["label"])}, {e(m["unit"])}, {e(m["year"])}{ML.LABEL_NOTE.get(m["key"], "")}</p>'
            f'<ul>{items}<li><i class="hatch"></i>No figure</li></ul></div>')


def rank_bars(m, top=10, mark=None, all_rows=False):
    """Bar list for one measure, same markup as html_bars. Lists highest first, or lowest first when the measure
    has lead="min" (same key as measure_map). The leader gets class=mine, or `mark` if given (added in place of
    the last row when outside the list). The title rank always comes from m["ranked"] (descending): "rank r of n"."""
    ranked = m["ranked"][::-1] if m.get("lead", "max") == "min" else m["ranked"]
    rk = {s: i + 1 for i, (_, s) in enumerate(m["ranked"])}
    n = len(m["ranked"])
    rows = list(ranked) if all_rows else ranked[:top]
    if mark and mark not in [s for _, s in rows]:
        rows = rows[:-1] + [(m["values"][mark], mark)]
    hot = mark or ranked[0][1]
    vmax = max(v for v, _ in rows)
    li = "".join(f'<li{" class=mine" if s == hot else ""} title="{e(s)}: {e(m["fmt"](v))} ({e(m["year"])}), rank {rk[s]} of {n}">'
                 f'<span class="hn">{e(s)}</span><span class="hb"><i style="--w:{v / vmax * 100:.1f}%"></i><b>{e(m["fmt"](v))}</b></span></li>'
                 for v, s in rows)
    return f'<ol class="hbars" data-m="{m["key"]}" aria-label="{e(m["label"])} by state and UT, {e(m["year"])}">{li}</ol>'


MAP_CREDIT = "Boundaries: Survey of India (Administrative Boundary Database, 1:1M), simplified by IndiaInCharts."


def hero_map(mine_word="outlined"):
    """Real map when the processed boundary file exists, else the tile map."""
    if has_real_map():
        return (india_map(mine_word=mine_word), MAP_CREDIT)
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
    span = n - 1  # label first and last year, evenly spaced: the smallest step that divides the span and fits
    step = next((d for d in range(every, span + 1) if span % d == 0), span)
    xt = "".join(f'<text class="tick" x="{x(i):.1f}" y="{H - B + 20}" text-anchor="middle">{y[:4]}–{y[-2:]}</text>'
                 for i, y in enumerate(years) if i % step == 0)
    path = lambda vals: "M" + " L".join(f"{x(i):.1f},{yv(v):.1f}" for i, v in enumerate(vals))
    colw = (W - L - R) / (n - 1)
    hits = "".join(
        f'<rect class="hit" x="{x(i) - colw / 2:.1f}" y="{T}" width="{colw:.1f}" height="{H - T - B}" '
        f'data-year="{y}" data-cur="{lakh_crore(gsdp_cur[y])}" data-con="{lakh_crore(gsdp_con[y])}" '
        f'data-g="{pct(growth_real[y]) if growth_real.get(y) is not None else "—"}" '
        f'data-ycur="{yv(cur[i]):.1f}" data-ycon="{yv(con[i]):.1f}"/>' for i, y in enumerate(years))
    xe = x(n - 1)
    # line ends carry their value and name; labels pushed apart if the two ends are close
    y1, y2 = yv(cur[-1]) + 4, yv(con[-1]) + 4
    if y2 - y1 < 2.4 * fs:
        y2 = y1 + 2.4 * fs
    end_labels = "".join(
        f'<text class="lbl" x="{xe + 10:.1f}" y="{yy:.1f}"><tspan class="lv">₹{lakh_crore(v)}</tspan>'
        f'<tspan x="{xe + 10:.1f}" dy="{fs * 1.15:.1f}">{name}</tspan></text>'
        for yy, v, name in ((y1, gsdp_cur[latest], "current prices"), (y2, gsdp_con[latest], "2011-12 prices")))
    dip = ""
    falls = [i for i, yr in enumerate(years) if growth_real.get(yr) is not None and growth_real[yr] < 0]
    if len(falls) == 1:  # one year of real contraction: mark it on the inflation-adjusted line
        i = falls[0]
        dip = (f'<circle class="dipm" cx="{x(i):.1f}" cy="{yv(con[i]):.1f}" r="4"/>'
               f'<text class="dipl" x="{x(i):.1f}" y="{yv(con[i]) + fs * 1.7:.1f}" text-anchor="middle">{pct(growth_real[years[i]])} in {years[i]}</text>')
    return f'''<svg viewBox="0 0 {W} {H}" class="chart line" role="img" aria-labelledby="tt-{idp} td-{idp}" data-w="{W}" style="--fs:{fs}px">
<title id="tt-{idp}">{e(STATE)} GSDP, {first} to {latest}</title>
<desc id="td-{idp}">Line chart in lakh crore rupees. At current prices GSDP rose from {lakh_crore(gsdp_cur[first])} to {facts["gsdp_latest_lc"]}; at 2011-12 prices from {lakh_crore(gsdp_con[first])} to {lakh_crore(gsdp_con[latest])}.</desc>
{grid}<line class="axis" x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}"/>{xt}
<text class="unit" x="{L}" y="{T - 8}">₹ lakh crore</text><text class="wm" x="{L + 10}" y="{T + 18}">IndiaInCharts</text>
<path class="ln s1" d="{path(cur)}"/><path class="ln s2" d="{path(con)}"/>
<circle class="dot s1f" cx="{xe:.1f}" cy="{yv(cur[-1]):.1f}" r="4"/><circle class="dot s2f" cx="{xe:.1f}" cy="{yv(con[-1]):.1f}" r="4"/>
{end_labels}{dip}
<line class="xhair" x1="0" x2="0" y1="{T}" y2="{H - B}" visibility="hidden"/>
<circle class="dot s1f hcur" r="5" visibility="hidden"/><circle class="dot s2f hcon" r="5" visibility="hidden"/>
{hits}</svg>'''


def bar_chart(top=RANK_TOP, W=720, rowh=30, L=150, R=96, fs=14):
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
    return (f'<div class="chartbox m">{line_chart(W=400, H=300, L=34, R=96, T=22, B=34, every=4, fs=12, idp="m")}<div class="tip" hidden></div></div>'
            f'<div class="chartbox d">{line_chart()}<div class="tip" hidden></div></div>')


def html_bars(top=RANK_TOP):
    """Ranking as an HTML list: one copy for every screen width, readable as text by search engines and screen readers.
    The image maker draws it on canvas from the same list."""
    rows = gsdp_rank[:top]
    if STATE not in [s for _, s in rows]:
        rows = rows[:top - 1] + [(gsdp_cur[rank_year], STATE)]
    vmax = rows[0][0]
    names = [st for _, st in gsdp_rank]
    li = "".join(f'<li{" class=mine" if s == STATE else ""} title="{e(s)}: ₹{lakh_crore(v)} lakh crore ({rank_year}), rank {names.index(s) + 1}">'
                 f'<span class="hn">{e(s)}</span><span class="hb"><i style="--w:{v / vmax * 100:.1f}%"></i><b>₹{lakh_crore(v, 1)}</b></span></li>'
                 for v, s in rows)
    return f'<ol class="hbars" aria-label="Top {len(rows)} states and UTs by GSDP, {rank_year}, ₹ lakh crore">{li}</ol>'


def bars_block(top=RANK_TOP):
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


def poster_card(orient, c):
    """Share card in the Poster layout. orient: 'land' (1200x675, X/links) or 'port' (1080x1350, LinkedIn/Instagram).
    c: field, on, on2, hi (red), bar, font. The site address sits directly under the number, so cropping it off
    also crops the figure."""
    claim_hi = f"{facts['ratio_next']} times" if my_rank == 1 else ""
    claim = ([("India’s largest state economy:", ""), ("", claim_hi), (f" the size of {facts['runner_up']}", ""), (f"in {rank_year}", "")]
             if my_rank == 1 else [(f"{facts['rank']} largest state economy", ""), (f"in India in {rank_year}", "")])
    top5 = gsdp_rank[:5]
    if STATE not in [st for _, st in top5]:
        top5 = top5[:4] + [(gsdp_cur[rank_year], STATE)]
    vmax = top5[0][0]
    if orient == "land":
        W, H, m = 1200, 675, 64
        T = dict(title=(96, 30), num=(278, 196), unit=(334, 34), url=(382, 28), claim=(470, 42, 50), cap=(214, 22),
                 bars=(700, 236, 64, 44, 24, 420), foot=(626, 20, 28))
    else:
        W, H, m = 1080, 1350, 72
        T = dict(title=(124, 46), num=(404, 280), unit=(480, 50), url=(540, 38), claim=(650, 62, 70), cap=(870, 36),
                 bars=(m, 900, 62, 48, 36, 760), foot=(1310, 28, 44))
    f = c["font"]
    def t(x, y, size, txt, fill, weight=400, anchor="start", stretch="100%"):  # defaults are left out to keep the page light
        extra = (f' font-weight="{weight}"' if weight != 400 else "") + (f' text-anchor="{anchor}"' if anchor != "start" else "") \
            + (f' font-stretch="{stretch}"' if stretch != "100%" else "")
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{extra}>{txt}</text>'

    out = [f'<rect width="{W}" height="{H}" fill="{c["field"]}"/>',
           t(m, T["title"][0], T["title"][1], f"GDP of {e(STATE)}, {latest}", c["on2"], 600),
           t(m - 6, T["num"][0], T["num"][1], f"₹{facts['gsdp_latest_lc']}", c["on"], 700, stretch="75%"),
           t(m, T["unit"][0], T["unit"][1], "lakh crore at current prices", c["on"]),
           t(m, T["url"][0], T["url"][1], f"indiaincharts.com{URL_PATH}", c["on2"], 600)]
    y0, size, lh = T["claim"]
    line, y = "", y0
    for k, (txt, hi) in enumerate(claim):  # a highlighted phrase starts a line and carries on with the next part
        if hi:
            line = f'<tspan fill="{c["hi"]}">{e(hi)}</tspan>'
            continue
        out.append(f'<text x="{m}" y="{y}" font-size="{size}" font-weight="700" fill="{c["on"]}" font-stretch="80%">{line}{e(txt)}</text>')
        line, y = "", y + lh
    bx, by, rh, bh, fs, bw = T["bars"]
    out.append(t(bx, T["cap"][0], T["cap"][1], f"Five largest state economies, {rank_year}, ₹ lakh crore", c["on2"]))
    for i, (v, st) in enumerate(top5):
        w = max(bw * v / vmax, 8)
        yy = by + i * rh
        me = st == STATE
        out.append(f'<rect x="{bx}" y="{yy}" width="{w:.0f}" height="{bh}" rx="3" fill="{c["hi"] if me else c["bar"]}"/>'
                   + t(bx + 12, yy + bh / 2 + fs * .36, fs, e(st), c["on"], 700 if me else 500)
                   # the state's own bar carries its rank, not a second GDP figure (one figure per image, 2026-12-17)
                   + t(bx + w + 12, yy + bh / 2 + fs * .36, fs, ordinal(my_rank) if me else lakh_crore(v, 1), c["on" if me else "on2"], 700 if me else 400))
    fy, fs1, fs2 = T["foot"]
    src = "Source: MoSPI (eSankhyiki), state GSDP, 2011-12 base."
    lic = "Chart: IndiaInCharts, CC BY 4.0"
    if orient == "land":
        out.append(f'<line x1="{m}" x2="{W - m}" y1="{fy - fs2 - 14}" y2="{fy - fs2 - 14}" stroke="{c["bar"]}" stroke-width="1.5"/>')
        out.append(t(m, fy, fs1, f"{src} {lic}", c["on2"]))
    else:  # portrait is narrower: credit on two lines, brand mark beside the short second line
        out.append(f'<line x1="{m}" x2="{W - m}" y1="{fy - 2 * fs1 - 34}" y2="{fy - 2 * fs1 - 34}" stroke="{c["bar"]}" stroke-width="1.5"/>')
        out.append(t(m, fy - fs1 - 10, fs1, src, c["on2"]))
        out.append(t(m, fy, fs1, lic, c["on2"]))
    out.append(t(W - m, fy, fs2, "IndiaInCharts", c["on"], 700, "end", "75%"))
    label = (f"Share card: GDP of {e(STATE)} {latest}, ₹{facts['gsdp_latest_lc']} lakh crore at current prices. "
             + (f"India’s largest state economy, {facts['ratio_next']} times the size of {e(facts['runner_up'])} in {rank_year}." if my_rank == 1 else ""))
    return f'<svg viewBox="0 0 {W} {H}" class="card {orient}" role="img" aria-label="{label}" font-family="{f}">' + "".join(out) + "</svg>"


SHARE_SIZES = [("1080x1350", "Portrait, 1080 × 1350", "LinkedIn and Instagram posts"),
               ("1200x675", "Landscape, 1200 × 675", "X, WhatsApp and link previews"),
               ("1080x1920", "Story, 1080 × 1920", "Instagram and WhatsApp status")]



# Platform logos: Simple Icons (simpleicons.org, CC0), 24 x 24, drawn once and reused with <use>.
# The brands' own guidelines allow their logo on a share button; shown in ink, like the rest of the page.
ICON_PATHS = {'wa': 'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z', 'ig': 'M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077', 'li': 'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z', 'x': 'M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z', 'fb': 'M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z'}
def _tidy_path(d, nd=2):
    """Round path numbers (icons are drawn at ~19 px, so 0.01 units is far below a pixel). Arc flags are single
    characters that may be packed together ("01"), so arcs are read seven parameters at a time."""
    num_re = re.compile(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE]-?\d+)?")
    out, prev_num, i, cmd, k = [], False, 0, "", 0

    def emit(s):
        nonlocal prev_num
        if prev_num and not s.startswith("-"):
            out.append(" ")
        out.append(s)
        prev_num = True
    while i < len(d):
        ch = d[i]
        if ch.isalpha():
            cmd, k = ch, 0
            out.append(ch); prev_num = False; i += 1
        elif ch in " ,\n\t":
            i += 1
        elif cmd in "aA" and k % 7 in (3, 4):  # large-arc and sweep flags: exactly one character each
            emit(ch); k += 1; i += 1
        else:
            m = num_re.match(d, i)
            v = round(float(m.group()), nd)
            s = f"{v:.{nd}f}".rstrip("0").rstrip(".")
            s = "0" if s in ("", "-0", "-") else s.replace("-0.", "-.", 1) if s.startswith("-0.") else s[1:] if s.startswith("0.") else s
            emit(s); k += 1; i = m.end()
    return "".join(out)




def icon_sprite():
    syms = "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24"><path d="{_tidy_path(d)}"/></symbol>' for k, d in ICON_PATHS.items())
    stroke = 'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
    syms += (f'<symbol id="i-dl" viewBox="0 0 24 24"><path d="M12 3.5v11.5m-5-5 5 5 5-5M4.5 19.5h15" {stroke}/></symbol>'
             f'<symbol id="i-link" viewBox="0 0 24 24"><path d="M10 14a4.5 4.5 0 0 0 6.4 0l3.2-3.2a4.5 4.5 0 0 0-6.4-6.4L12 5.6'
             f'M14 10a4.5 4.5 0 0 0-6.4 0l-3.2 3.2a4.5 4.5 0 0 0 6.4 6.4L12 18.4" {stroke}/></symbol>')
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{syms}</svg>'


SHARE_NETS = [("wa", "WhatsApp"), ("ig", "Instagram"), ("li", "LinkedIn"), ("x", "X")]  # Facebook sits in the download menu


def share_bar(fig, what, title, sub, extras=(), credit="", link_path=None, source=""):
    """The share strip under a picture, inside its frame: on the left the address that travels with the picture
    (tap to copy) and plain-text actions; on the right four platform logos and a download menu.
    source: this picture's own source line for the downloaded image (data-source); empty means the page's default.
    link_path: where the link shares point (option C, 2026-12-17): the map and the ranking share the ranking page,
    whose own card is the right preview; everything else shares this page, opened at the picture."""
    url = f"https://indiaincharts.com{link_path}" if link_path else f"https://indiaincharts.com{URL_PATH}#{fig}"
    acts = [f'<button type="button" class="tl" data-act="copy" aria-label="Copy link"><svg aria-hidden="true"><use href="#i-link"/></svg>'
            f'<span class="addr">{e(url[8:])}</span><span class="short">Copy link</span></button>']
    if "embed" in extras:
        acts.append('<button type="button" class="tl" data-act="embed" aria-expanded="false" aria-controls="embed-code">Embed</button>')
    if "csvdl" in extras:
        acts.append('<button type="button" class="tl" data-act="csvdl">Download CSV</button>')
    icons = []  # the platforms' share addresses are built by the script from data-link and data-title
    for k, name in SHARE_NETS:
        ico = f'<svg aria-hidden="true"><use href="#i-{k}"/></svg>'
        menu = f' aria-expanded="false" aria-controls="m-{fig}"' if k == "ig" else ""
        icons.append(f'<button type="button" class="si" data-net="{k}" aria-label="{name}"{menu}>{ico}</button>')
    icons.append(f'<button type="button" class="si" data-net="dl" aria-expanded="false" aria-controls="m-{fig}" aria-label="Download or more">'
                 f'<svg aria-hidden="true"><use href="#i-dl"/></svg></button>')
    data = (f'data-fig="{fig}" data-title="{e(title)}" data-sub="{e(sub)}" data-link="{e(url)}" data-what="{e(what)}" data-x="{",".join(extras)}"'
            + (f' data-credit="{e(credit)}"' if credit else "") + (f' data-source="{e(source)}"' if source else ""))
    return (f'<div class="sfoot" role="group" aria-label="Share {e(what)}" {data}><div class="sacts">{"".join(acts)}</div>'
            f'<div class="sicons">{"".join(icons)}<div class="sharemenu" id="m-{fig}" hidden></div></div></div>')


def share_template():
    sizes = "".join(f'<button type="button" data-act="img" data-size="{k}">{a}<small>{b}</small></button>' for k, a, b in SHARE_SIZES)
    return (f'<template id="share-tpl"><p class="smh">Download as an image</p>{sizes}<p class="smh">More</p>'
            '<a data-act="fb" href="#" rel="nofollow">Share on Facebook<small>Shares the link; Facebook shows the page’s card</small></a>'
            '<button type="button" data-act="csv" data-extra>Copy CSV<small>Paste into a spreadsheet</small></button></template>')


def ad_slot(kind="in"):
    """Reserved ad space with a fixed height (no layout shift), labelled as AdSense requires. kind: 'in' (reading
    column), 'side' (desktop sidebar, 300 x 600, sticky) or 'anchor' (phones: AdSense's overlay format at the
    bottom of the screen, which the reader can close; it covers no content because the page leaves room for it)."""
    box = {"in": "Ad slot: responsive, reserved 280 px", "side": "Ad slot: 300 × 600, stays on screen while scrolling",
           "anchor": "Anchor ad (phones): AdSense overlay format, the reader can close it"}[kind]
    return f'<div class="ad {kind}"><span class="adl">Advertisement</span><div class="adbox" aria-hidden="true">{box}</div></div>'


# ---------- text blocks ----------
def summary_html():
    return "".join(f"<p>{p}</p>" for p in summary_paras)


def table_html(spark=False):
    """Four columns so the table never scrolls sideways: year, GSDP at current prices, GSDP at 2011-12 prices with its
    real growth beside it (small, muted), income per person. The CSV keeps every value in its own column."""
    vmax = max(gsdp_cur[y] for y in years)
    rows = []
    for y in reversed(years):
        bar = (f'<td class="spark" aria-hidden="true"><span style="--w:{gsdp_cur[y] / vmax * 100:.1f}%"></span></td>' if spark else "")
        g = f'<span class="rn"> {pct(growth_real[y])}</span>' if growth_real.get(y) is not None else ""
        rows.append(f"<tr><th scope=\"row\">{y}</th><td>{lakh_crore(gsdp_cur[y])}</td>{bar}<td>{lakh_crore(gsdp_con[y])}{g}</td>"
                    f"<td>{indian(pc_cur[y]) if pc_cur.get(y) else '—'}</td></tr>")
    spark_th = '<td class="spark" aria-hidden="true"></td>' if spark else ""
    th = lambda t: f'<th scope="col" tabindex="0">{t}</th>'
    return (f'<table id="data-table" class="gt"><caption>{e(STATE)} GSDP by year. Small figure under the 2011-12 prices value: real growth on the previous year. '
            f'1 lakh crore = ₹1 trillion. Income per person is per-capita NSDP. A dash marks a figure not available. Source: MoSPI.</caption>'
            f'<thead><tr>{th("Year")}{th("GSDP, current (₹ lakh crore)")}{spark_th}{th("GSDP, 2011-12 prices (₹ lakh crore), growth")}'
            f'{th("Income per person (₹)")}</tr></thead><tbody>{"".join(rows)}</tbody></table>')


def why_differ_items():
    items = [(f"₹{facts['gsdp_latest_lc']} lakh crore", f"{latest}, MoSPI, current prices. Figure used on this page."),
             (f"₹{gsdp_prev_lc} lakh crore", f"{prev}, MoSPI, current prices.")]
    if BUDGET:
        items.append((f"₹{lakh_crore(BUDGET['crore'])} lakh crore",
                      f"{BUDGET['year']}, state budget estimate. Not a statistical estimate."))
    items.append(("Revised figures", "Figures for recent years are revised in later MoSPI releases."))
    return items


def budget_note():
    if not BUDGET:
        return None
    return (f"₹{lakh_crore(BUDGET['crore'])} lakh crore",
            f"Budget estimate {BUDGET['year']}: ₹{lakh_crore(BUDGET['crore'])} lakh crore (state budget; not ranked).",
            "Prototype: figure cited by PRS from the budget documents, not yet checked against the state's own PDF.")


method_rows = [
    ("Coverage", f"{len(ALL_UNITS)} states and UTs; {n_rank} have a {rank_year} figure and {latest_reporting} have a {latest} figure. Rankings use {rank_year}, the latest year with a figure for every reporting state and UT."),
    ("Base year", "2011-12. State series on the 2022-23 base are not yet published."),
    ("Prices", "Current prices: each year's rupees. 2011-12 prices: inflation removed."),
    ("Revisions", "Recent years are revised in later releases. Each release is archived; changes are listed on the corrections page."),
    ("Gaps", "A dash marks a value that does not apply or is not published. No values are imputed."),
]

COMMON_JS = r"""
(function () {
  var root = document.documentElement, tb = document.getElementById("theme-toggle");
  if (tb) {
    var eff = function () { var t = root.getAttribute("data-theme"); return t || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"); };
    var label = function () { var next = eff() === "dark" ? "light" : "dark"; if (!tb.dataset.icon) tb.textContent = next === "dark" ? "Dark theme" : "Light theme"; tb.setAttribute("aria-label", "Switch to " + next + " theme"); tb.title = "Switch to " + next + " theme"; };
    var h = location.hash.match(/theme=(light|dark)/);  // #theme=dark forces a theme (comparison pages, screenshots)
    if (h) root.setAttribute("data-theme", h[1]);
    else try { var s = localStorage.getItem("iic-theme"); if (s === "light" || s === "dark") root.setAttribute("data-theme", s); } catch (e) {}
    label();
    tb.addEventListener("click", function () { var n = eff() === "dark" ? "light" : "dark"; root.setAttribute("data-theme", n); label(); try { localStorage.setItem("iic-theme", n); } catch (e) {} });
  }
  document.querySelectorAll(".chartbox").forEach(function (box) {
    var svg = box.querySelector("svg.line"), tip = box.querySelector(".tip");
    if (!svg || !tip) return;
    var W = +svg.dataset.w, xh = svg.querySelector(".xhair"), hc = svg.querySelector(".hcur"), hk = svg.querySelector(".hcon");
    var show = function (r) {
      var s = svg.getBoundingClientRect().width / W, cx = +r.getAttribute("x") + r.getAttribute("width") / 2;  // the bar's centre
      xh.setAttribute("x1", cx); xh.setAttribute("x2", cx);
      hc.setAttribute("cx", cx); hc.setAttribute("cy", r.dataset.ycur);
      hk.setAttribute("cx", cx); hk.setAttribute("cy", r.dataset.ycon);
      [xh, hc, hk].forEach(function (n) { n.setAttribute("visibility", "visible"); });
      tip.innerHTML = "<strong>" + r.dataset.year + "</strong><br>Current prices: ₹" + r.dataset.cur + " lakh cr<br>2011-12 prices: ₹" + r.dataset.con + " lakh cr<br>Real growth: " + r.dataset.g;
      tip.style.left = Math.min(Math.max(cx * s, 96), box.clientWidth - 96) + "px";
      tip.style.top = (r.dataset.ycur * s) + "px"; tip.hidden = false;
    };
    svg.querySelectorAll(".hit").forEach(function (r) { r.addEventListener("mouseenter", function () { show(r); }); r.addEventListener("touchstart", function () { show(r); }, { passive: true }); });
    svg.addEventListener("mouseleave", function () { tip.hidden = true; [xh, hc, hk].forEach(function (n) { n.setAttribute("visibility", "hidden"); }); });
  });
  var toast = function (msg, ms) {
    var t = document.getElementById("toast");
    if (!t) { t = document.createElement("div"); t.id = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = msg; t.classList.add("on"); clearTimeout(t._h);
    t._h = setTimeout(function () { t.classList.remove("on"); }, ms || Math.min(8000, 2000 + msg.length * 55));
  };
  // ---------- share strip under every picture ----------
  // Hybrid plan (2026-12-17): the 1200 x 675 card is made at build time for link previews; every other image is
  // drawn here, on demand, from the page's own SVG and table, with the page address on it.
  var phone = matchMedia("(pointer: coarse)").matches, canFiles = false;
  try { canFiles = !!(navigator.canShare && navigator.canShare({ files: [new File(["x"], "t.png", { type: "image/png" })] })); } catch (e) {}
  var SIZES = { "1080x1350": [1080, 1350], "1200x675": [1200, 675], "1080x1920": [1080, 1920] };
  var made = {}, blobs = {}, fontCss = null;
  var canon = (document.querySelector('link[rel="canonical"]') || location).href.split("#")[0];
  var addr = canon.replace(/^https?:\/\//, "");
  var linkOf = function (sb) { return sb.dataset.link || canon + "#" + sb.dataset.fig; };
  // a picture whose text depends on the checked measure switch (ranking pages) has data-title-g, data-sub-p ...; others use data-title
  var cacheKey = function (sb, size) { var c = document.querySelector("input[name=m]:checked"); return sb.dataset.fig + "|" + size + "|" + (c ? c.id : ""); };  // a finished picture depends on the checked measure
  var ds = function (sb, k) { var c = document.querySelector("input[name=m]:checked"); return (c && sb.dataset[k + c.id.slice(2).toUpperCase()]) || sb.dataset[k]; };
  var copy = function (text, ok) {  // confirm only when the copy really happened
    var fail = function () { toast("Couldn’t copy. Select and copy this instead: " + text, 9000); };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(function () { toast(ok); }, fail);
    else { var ta = document.createElement("textarea"); ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0"; document.body.appendChild(ta); ta.select();
      var done = false; try { done = document.execCommand("copy"); } catch (e) {} ta.remove(); if (done) toast(ok); else fail(); }
  };
  var withLight = function (fn) {  // images are always drawn in the light palette, whatever theme the reader uses
    var r = root.getAttribute("data-theme"); root.setAttribute("data-theme", "light");
    try { return fn(); } finally { if (r === null) root.removeAttribute("data-theme"); else root.setAttribute("data-theme", r); }
  };
  var pal = function () { return withLight(function () { var cs = getComputedStyle(root), g = function (v) { return cs.getPropertyValue(v).trim(); };
    return { bg: g("--bg"), ink: g("--ink"), ink2: g("--ink2"), muted: g("--muted"), line: g("--line"), nd: g("--nd") }; }); };
  var FF = getComputedStyle(document.body).fontFamily;
  var font = function (ctx, w, px, cond) { ctx.font = w + " " + Math.round(px) + "px " + FF; if ("fontStretch" in ctx) ctx.fontStretch = cond ? "condensed" : "normal"; };
  var wrap = function (ctx, txt, maxW, balance) {  // a non-breaking space (U+00A0) keeps words together; balance: never leave one word alone on the last line
    var out = [], line = "";
    txt.split(" ").forEach(function (w) { var t = line ? line + " " + w : w; if (ctx.measureText(t).width > maxW && line) { out.push(line); line = w; } else line = t; });
    if (line) out.push(line);
    var n = out.length;
    if (balance && n > 1 && out[n - 1].indexOf(" ") < 0) {
      var prev = out[n - 2].split(" ");
      if (prev.length > 2 && ctx.measureText(prev[prev.length - 1] + " " + out[n - 1]).width <= maxW) { out[n - 1] = prev.pop() + " " + out[n - 1]; out[n - 2] = prev.join(" "); }
    }
    return out;
  };
  var fontFaces = function () {  // the page's own font files, embedded so text inside the pictures keeps the typeface
    if (fontCss) return fontCss;
    var srcs = [];
    [].forEach.call(document.styleSheets, function (s) { try { [].forEach.call(s.cssRules, function (r) {
      if (r.type === 5) { var m = r.cssText.match(/url\(["']?([^"')]+)["']?\)/); if (m) srcs.push([r.cssText, new URL(m[1], s.href || location.href).href, m[0]]); }
    }); } catch (e) {} });
    if (!srcs.length || !window.fetch) return (fontCss = Promise.resolve(""));
    return (fontCss = Promise.all(srcs.map(function (f) {
      return fetch(f[1]).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) {
        return new Promise(function (ok) { var fr = new FileReader(); fr.onload = function () { ok(f[0].replace(f[2], "url(" + fr.result + ")")); }; fr.readAsDataURL(b); });
      });
    })).then(function (rules) { return rules.join("\n"); }).catch(function () { return ""; }));
  };
  if ("requestIdleCallback" in window) requestIdleCallback(function () { fontFaces(); }, { timeout: 4000 });  // ready before the first tap
  var PROPS = ["fill", "stroke", "stroke-width", "stroke-dasharray", "stroke-linejoin", "stroke-linecap", "opacity", "font-family",
               "font-size", "font-weight", "font-stretch", "font-variant-numeric", "text-anchor", "visibility"];
  var svgXml = function (svg, w, h, css) {  // copy a chart with its computed (light) styles written in, so it draws on its own
    return withLight(function () {
      var c = svg.cloneNode(true), a = svg.querySelectorAll("*"), b = c.querySelectorAll("*");
      var put = function (s, d) { var cs = getComputedStyle(s), v = ""; PROPS.forEach(function (p) { var x = cs.getPropertyValue(p); if (x) v += p + ":" + x + ";"; }); d.setAttribute("style", v); };
      put(svg, c);
      for (var i = 0; i < a.length; i++) if (!(a[i].closest("defs") && !a[i].closest("pattern"))) put(a[i], b[i]);
      c.querySelectorAll(".hit,.xhair,.hcur,.hcon,.wm,title,desc").forEach(function (n) { n.remove(); });
      var rk = svg.closest(".rk"), on = rk && rk.querySelector("input[name=m]:checked"), lv = (svg.getAttribute("data-lf") || "").split(",").map(Number);
      if (lv.length === 3) {  // figures: the selected measure only, about 11 px in the picture (never below the smallest size, where every label fits)
        var f = Math.max(lv[2], Math.min(lv[0], 11 * svg.viewBox.baseVal.width / w));
        c.querySelectorAll("g.lb").forEach(function (g) {
          var i = g.classList.contains("x3") ? 2 : g.classList.contains("x2") ? 1 : 0;
          if ((on && g.getAttribute("data-m") !== on.id.slice(2)) || lv[i] < f) { g.remove(); return; }
          [].forEach.call(g.children, function (t) { t.style.fontSize = f + "px"; t.setAttribute("dy", (f * 0.34).toFixed(1)); });
        });
      }
      if (css) { var st = document.createElementNS("http://www.w3.org/2000/svg", "style"); st.textContent = css; c.insertBefore(st, c.firstChild); }
      c.setAttribute("xmlns", "http://www.w3.org/2000/svg"); c.setAttribute("width", w); c.setAttribute("height", h); c.removeAttribute("class");
      return new XMLSerializer().serializeToString(c);
    });
  };
  var loadImg = function (xml) {
    return new Promise(function (ok, no) {
      var i = new Image(), u = URL.createObjectURL(new Blob([xml], { type: "image/svg+xml" }));
      i.onload = function () { setTimeout(function () { ok(i); URL.revokeObjectURL(u); }, 60); }; i.onerror = no; i.src = u;
    });
  };
  var drawSvg = function (ctx, svg, box, css, center) {
    var vb = svg.viewBox.baseVal, ar = vb.width / vb.height, w = box.w, h = w / ar;
    if (h > box.h) { h = box.h; w = h * ar; }
    var x = box.x + (box.w - w) / 2, y = center ? box.y + (box.h - h) / 2 : box.y;
    return loadImg(svgXml(svg, w, h, css)).then(function (img) { ctx.drawImage(img, x, y, w, h); });
  };
  var pick = function (shot, box) {  // phone (.m) or desktop (.d) version of a chart, whichever suits the image's shape
    var best = null, d = 1e9;
    shot.querySelectorAll("svg.chart,svg.indiamap,svg.tilemap").forEach(function (s) {
      var vb = s.viewBox.baseVal, k = Math.abs(Math.log((vb.width / vb.height) / (box.w / box.h)));
      if (k < d) { d = k; best = s; }
    });
    return best;
  };
  var visible = function (el) { return el.offsetParent !== null && !el.closest("[hidden]"); };  // not hidden, not display:none (a hidden bar list or table is never drawn)
  var inShot = function (shot, sel) { return [].filter.call(shot.querySelectorAll(sel), visible)[0] || null; };
  var drawTable = function (ctx, P, box, u, shot) {
    var t = inShot(shot, "table"), heads = [].map.call(t.tHead.rows[0].cells, function (c) { return c.textContent; }), asis = t.hasAttribute("data-asis");
    var rows = [].map.call(t.tBodies[0].rows, function (r) { return [].map.call(r.cells, function (c) { return c.textContent; }); });
    if (!asis) rows.sort(function (a, b) { return a[0] < b[0] ? 1 : -1; });  // year tables: latest year first
    var fs = Math.max(18, Math.min(34 * u, box.h / (rows.length * 1.9 + 4.2))), hh = fs * (asis ? 3.7 : 2.6), room = box.h - hh - fs * 1.6;
    var rh = Math.min(fs * 2.6, Math.max(fs * 1.75, room / rows.length)), n = Math.min(rows.length, Math.floor(room / rh));
    var cw0 = box.w * (asis ? 0.29 : 0.17), cw = (box.w - cw0) / (heads.length - 1);
    var xr = function (j) { return j === 0 ? box.x : box.x + cw0 + cw * j - 4; };
    font(ctx, 600, fs * 0.86); ctx.fillStyle = P.muted;
    heads.forEach(function (h, j) { ctx.textAlign = j ? "right" : "left"; wrap(ctx, h, (j ? cw : cw0) - 10).slice(0, asis ? 3 : 2).forEach(function (l, k) { ctx.fillText(l, xr(j), box.y + fs + k * fs); }); });
    ctx.fillStyle = P.ink; ctx.fillRect(box.x, box.y + hh, box.w, 2);
    rows.slice(0, n).forEach(function (r, i) {
      var y = box.y + hh + rh * (i + 1) - rh * 0.32;
      r.forEach(function (v, j) { font(ctx, j ? 400 : 600, fs); ctx.fillStyle = P.ink; ctx.textAlign = j ? "right" : "left"; ctx.fillText(v, xr(j), y); });
      ctx.fillStyle = P.line; ctx.fillRect(box.x, box.y + hh + rh * (i + 1), box.w, 1);
    });
    ctx.textAlign = "left";
    if (n < rows.length) { font(ctx, 400, fs * 0.8); ctx.fillStyle = P.muted; ctx.fillText(asis ? "First " + n + " of " + rows.length + " states and UTs. Every one at the address above." : "Latest " + n + " of " + rows.length + " years. Every year at the address above.", box.x, box.y + hh + rh * n + fs * 1.4); }
  };
  var drawBars = function (ctx, P, box, u, shot) {
    var items = [].map.call(inShot(shot, ".hbars").querySelectorAll("li"), function (li) {
      return [li.querySelector(".hn").textContent, li.querySelector("b").textContent, parseFloat(li.querySelector("i").style.getPropertyValue("--w")) / 100, li.classList.contains("mine")]; });
    var hl = withLight(function () { return getComputedStyle(root).getPropertyValue("--hl").trim(); }), bar = withLight(function () { return getComputedStyle(root).getPropertyValue("--bar").trim(); });
    var rh = Math.min(box.h / items.length, (box.tall ? 104 : 64) * u), fs = Math.max(16, Math.min((box.tall ? 34 : 26) * u, rh * 0.42)), lw = box.w * 0.3, vw = fs * 4;
    font(ctx, 700, fs); items.forEach(function (it) { vw = Math.max(vw, ctx.measureText(it[1]).width + 6 * u); });  // the widest value label always fits
    var y0 = box.tall ? box.y + (box.h - rh * items.length) / 2 : box.y;  // a story centres the bars in the free space
    items.forEach(function (it, i) {
      var y = y0 + i * rh, bw = Math.max(2, (box.w - lw - vw - 16 * u) * it[2]);
      font(ctx, it[3] ? 700 : 400, fs); ctx.fillStyle = it[3] ? P.ink : P.ink2; ctx.textAlign = "right"; ctx.fillText(it[0], box.x + lw - 12 * u, y + rh / 2 + fs * 0.35);
      ctx.textAlign = "left"; ctx.fillStyle = it[3] ? hl : bar; ctx.fillRect(box.x + lw, y + rh * 0.22, bw, rh * 0.56);
      font(ctx, it[3] ? 700 : 500, fs); ctx.fillStyle = it[3] ? P.ink : P.ink2; ctx.fillText(it[1], box.x + lw + bw + 8 * u, y + rh / 2 + fs * 0.35);
    });
  };
  var drawLegend = function (ctx, P, box, u, shot) {  // the map's HTML legend, redrawn above the map, with its unit
    var lgEl = inShot(shot, ".mlegend");
    var lg = withLight(function () { return { head: (lgEl.querySelector("p") || {}).textContent || "",
      items: [].map.call(lgEl.querySelectorAll("li"), function (li) { var i = li.querySelector("i"); return [getComputedStyle(i).backgroundColor, li.textContent, i.classList.contains("hatch")]; }) }; });
    var fs = 22 * u, x = box.x, y = box.y + fs, sw = fs * 0.9;
    font(ctx, 400, fs); ctx.fillStyle = P.muted; ctx.fillText(lg.head, x, y); y += fs * 1.7;
    lg.items.forEach(function (it) {
      var w = sw + 8 * u + ctx.measureText(it[1]).width + 22 * u;
      if (x + w > box.x + box.w) { x = box.x; y += fs * 1.6; }
      if (it[2]) { ctx.fillStyle = P.nd; ctx.fillRect(x, y - sw + 2, sw, sw); ctx.save(); ctx.beginPath(); ctx.rect(x, y - sw + 2, sw, sw); ctx.clip(); ctx.strokeStyle = P.muted; ctx.lineWidth = 1.5 * u; for (var k = -sw; k < sw; k += 5 * u) { ctx.moveTo(x + k, y + 2); ctx.lineTo(x + k + sw, y - sw + 2); } ctx.stroke(); ctx.restore(); }
      else { ctx.fillStyle = it[0]; ctx.fillRect(x, y - sw + 2, sw, sw); }
      ctx.fillStyle = P.ink2; ctx.fillText(it[1], x + sw + 8 * u, y); x += w;
    });
    return y - box.y + fs * 0.6;
  };
  var drawImage = function (sb, size) {
    var wh = SIZES[size], W = wh[0], H = wh[1], fig = sb.dataset.fig, shot = sb.closest(".shot");
    var cv = document.createElement("canvas"); cv.width = W; cv.height = H;
    var ctx = cv.getContext("2d");
    return Promise.all([fontFaces(), document.fonts ? document.fonts.ready : 0]).then(function (r) {
      var css = r[0], P = pal();
      if (fig === "card") {  // the card is already a finished image in two shapes; the story puts the portrait on a tall field
        if (size === "1200x675") return drawSvg(ctx, shot.querySelector(".d svg.card"), { x: 0, y: 0, w: W, h: H }, css);
        var port = shot.querySelector(".m svg.card");
        if (size === "1080x1350") return drawSvg(ctx, port, { x: 0, y: 0, w: W, h: H }, css);
        ctx.fillStyle = port.querySelector("rect").getAttribute("fill"); ctx.fillRect(0, 0, W, H);
        return drawSvg(ctx, port, { x: 0, y: (H - 1350) / 2, w: 1080, h: 1350 }, css);
      }
      var land = W / H > 1.4, tall = H / W > 1.6, u = land ? H / 760 : W / 1080, pad = Math.round(64 * u);
      // a story keeps clear of Instagram's own top bar (~220 px) and reply bar (~250 px)
      var colW = land ? Math.round(W * 0.34) : W - 2 * pad, y = tall ? 220 * u : pad, foot = tall ? 250 * u : pad;
      ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H);
      var put = function (txt, wt, sz, col, cond, lh, max) { font(ctx, wt, sz, cond); ctx.fillStyle = col; wrap(ctx, txt, colW, true).slice(0, max).forEach(function (l) { y += sz * lh; ctx.fillText(l, pad, y); }); };
      put("IndiaInCharts", 700, 32 * u, P.ink, true, 1, 1);
      y += 30 * u; put(ds(sb, "title"), 700, 60 * u, P.ink, true, 1.02, 4);
      y += 8 * u; put(ds(sb, "sub"), 400, 26 * u, P.ink2, false, 1.35, 4);
      var link = linkOf(sb).replace(/^https?:\/\//, ""), as = 26 * u; font(ctx, 600, as);
      while (ctx.measureText(link).width > colW && as > 14) { as -= 1; font(ctx, 600, as); }
      y += 10 * u; put(link, 600, as, P.ink, false, 1.3, 1);  // the address sits right under the title, sized to fit
      var credit = (ds(sb, "source") || "Source: MoSPI (eSankhyiki), state GSDP, 2011-12 base.") + (sb.dataset.credit ? " " + sb.dataset.credit : "") + " Chart:\u00A0IndiaInCharts,\u00A0CC\u00A0BY\u00A04.0";
      font(ctx, 400, 21 * u); var fl = wrap(ctx, credit, colW), lh = 21 * u * 1.4, fy = H - foot - (fl.length - 1) * lh;
      ctx.fillStyle = P.muted; fl.forEach(function (l, i) { ctx.fillText(l, pad, fy + i * lh); });
      ctx.fillStyle = P.line; ctx.fillRect(pad, fy - 21 * u - 18 * u, colW, 2 * u);
      var box = land ? { x: pad + colW + 56 * u, y: pad, w: W - pad * 2 - colW - 56 * u, h: H - pad * 2 }
                     : { x: pad, y: y + 44 * u, w: W - pad * 2, h: fy - 21 * u - 18 * u - 40 * u - (y + 44 * u), tall: tall };
      if (fig === "table") return drawTable(ctx, P, box, u, shot);
      if (fig === "rank") return drawBars(ctx, P, box, u, shot);
      if (fig === "map" && inShot(shot, ".mlegend")) { var lgh = drawLegend(ctx, P, box, u, shot) + 18 * u; box.y += lgh; box.h -= lgh; }
      return drawSvg(ctx, pick(shot, box), box, css, fig === "map" || land || tall);
    }).then(function () { return new Promise(function (ok, no) { cv.toBlob(function (b) { if (b) ok(b); else no(new Error("toBlob")); }, "image/png"); }); });
  };
  var make = function (sb, size) {
    var k = cacheKey(sb, size);
    if (!made[k]) made[k] = drawImage(sb, size).then(function (b) { blobs[k] = b; return b; }, function (err) { delete made[k]; throw err; });
    return made[k];
  };
  var failed = function () { toast("Couldn’t make the picture on this device. Try another size, or take a screenshot: the page address is on it.", 7000); };
  var fname = function (sb, size) { return canon.replace(/^https?:\/\/[^/]+\//, "").replace(/\/$/, "").replace(/\//g, "-") + "-" + sb.dataset.fig + "-" + size + ".png"; };
  var save = function (blob, name) { var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 4000); };
  var shareFile = function (sb, size) {
    var k = cacheKey(sb, size);
    var go = function (b) {
      var f = new File([b], fname(sb, size), { type: "image/png" });
      navigator.share({ files: [f], title: ds(sb, "title"), text: ds(sb, "title") + " " + linkOf(sb) }).catch(function (err) {
        if (err && err.name === "NotAllowedError") toast("The picture is ready: tap the icon again to share it");
      });
    };
    if (blobs[k]) go(blobs[k]); else { toast("Preparing the picture…"); make(sb, size).then(go, failed); }
  };
  // ---- the menu: one per picture, filled for "download" or for the Instagram note ----
  var tpl = document.getElementById("share-tpl"), openBtn = null;
  var place = function (m, btn) {  // open below the strip, or above it when there is no room (the phone anchor ad counts) or an in-content ad is below
    m.classList.remove("up");
    var anc = document.querySelector(".ad.anchor"), ah = anc && getComputedStyle(anc).display !== "none" ? anc.offsetHeight : 0;
    var r = btn.getBoundingClientRect(), h = m.offsetHeight, d = r.bottom + 6, u = r.top - 6 - h;
    var ad = function (a, z) { return [].some.call(document.querySelectorAll(".ad.in"), function (x) { var q = x.getBoundingClientRect(); return q.top < z && q.bottom > a; }); };
    var hide = ad(d, d + h);
    if ((d + h > innerHeight - ah || hide) && !ad(u, u + h) && (u > 0 || hide)) { m.classList.add("up"); if (u < 0) scrollBy(0, u - 8); }
    else if (d + h > innerHeight - ah) m.scrollIntoView({ block: "nearest" });
  };
  var closeMenu = function (refocus) {
    if (!openBtn) return;
    var m = document.getElementById(openBtn.getAttribute("aria-controls")); m.hidden = true; openBtn.setAttribute("aria-expanded", "false");
    if (refocus) openBtn.focus();
    openBtn = null;
  };
  var openMenu = function (btn, mode) {
    var sb = btn.closest(".sfoot"), m = document.getElementById(btn.getAttribute("aria-controls"));
    m.innerHTML = "";
    if (mode === "ig") {
      m.insertAdjacentHTML("beforeend", '<p class="smh">Instagram takes posts only from its phone app. Save the picture, then post it from your phone.</p>' +
        '<button type="button" data-act="img" data-size="1080x1350">Save for Instagram<small>Portrait, 1080 × 1350</small></button>' +
        '<button type="button" data-act="img" data-size="1080x1920">Save for a story<small>1080 × 1920</small></button>');
    } else if (tpl) {
      m.appendChild(tpl.content.cloneNode(true));
      if ((sb.dataset.x || "").split(",").indexOf("csv") < 0) m.querySelector('[data-act="csv"]').remove();
      m.querySelector(".smh").textContent = "Download " + sb.dataset.what + " as an image";
      m.querySelector('[data-act="fb"]').href = "https://www.facebook.com/sharer/sharer.php?u=" + encodeURIComponent(linkOf(sb));
    }
    m.hidden = false; btn.setAttribute("aria-expanded", "true"); openBtn = btn; place(m, btn);
    var first = m.querySelector("button,a"); if (first && !phone) first.focus();
  };
  // ---- tap-to-show values: map states and the trend chart ----
  var mapTip = document.querySelector(".maptip");
  var hideTips = function () { if (mapTip) mapTip.hidden = true; document.querySelectorAll(".chartbox .tip").forEach(function (t) { t.hidden = true; }); };
  addEventListener("scroll", function () { if (mapTip && !mapTip.hidden) mapTip.hidden = true; }, { passive: true });
  document.addEventListener("pointerdown", function (ev) {  // start drawing on touch, so the share sheet opens without a wait
    var si = ev.target.closest && ev.target.closest(".si");
    if (si && phone && canFiles && (si.dataset.net === "wa" || si.dataset.net === "ig")) make(si.closest(".sfoot"), si.dataset.net === "ig" ? "1080x1350" : "1200x675").catch(function () {});
  });
  document.addEventListener("click", function (ev) {
    var t = ev.target, si = t.closest && t.closest(".si"), tl = t.closest && t.closest(".tl"), it = t.closest && t.closest(".sharemenu [data-act]");
    var st = t.closest && t.closest(".indiamap .st, .indiamap .mk");
    if (!t.closest || !t.closest(".chartbox")) hideTips();
    if (st && mapTip) {  // phones have no hover: a tap shows the state's figure
      var tt = st.querySelector("title"), box = mapTip.parentNode.getBoundingClientRect();
      mapTip.textContent = tt ? tt.textContent : ""; mapTip.hidden = false;
      mapTip.style.left = Math.min(Math.max(ev.clientX - box.left, 90), box.width - 90) + "px"; mapTip.style.top = (ev.clientY - box.top) + "px";
    }
    if (si) {
      var sb = si.closest(".sfoot"), net = si.dataset.net, was = openBtn;
      if ((net === "wa" || net === "ig") && phone && canFiles) { ev.preventDefault(); closeMenu(); shareFile(sb, net === "ig" ? "1080x1350" : "1200x675"); return; }
      var enc = encodeURIComponent, lk = linkOf(sb), ti = ds(sb, "title");
      var web = { wa: "https://wa.me/?text=" + enc(ti + " " + lk), li: "https://www.linkedin.com/sharing/share-offsite/?url=" + enc(lk),
                  x: "https://x.com/intent/post?text=" + enc(ti) + "&url=" + enc(lk) }[net];
      if (web) { closeMenu(); window.open(web, "_blank", "noopener"); return; }
      closeMenu();
      if (was !== si || (net === "ig") !== (si.dataset.mode === "ig")) { si.dataset.mode = net === "ig" ? "ig" : "dl"; openMenu(si, si.dataset.mode); }
      return;
    }
    if (tl) {
      var sb1 = tl.closest(".sfoot"), a1 = tl.dataset.act;
      if (a1 === "copy") { if (tl.dataset.text) copy(tl.dataset.text, "Citation copied"); else copy(linkOf(sb1), "Link copied"); }
      else if (a1 === "embed") { var ec = document.getElementById("embed-code"); if (ec) { ec.hidden = !ec.hidden; tl.setAttribute("aria-expanded", !ec.hidden); } }
      else if (a1 === "csvdl") save(new Blob([window.IIC_CSV], { type: "text/csv" }), fname(sb1, "data").replace(".png", ".csv").replace("-table-data", ""));
      closeMenu(); return;
    }
    if (it) {
      var sb2 = it.closest(".sfoot"), act = it.dataset.act;
      if (act === "img") { toast("Preparing the picture…"); make(sb2, it.dataset.size).then(function (b) { save(b, fname(sb2, it.dataset.size)); toast("Picture saved"); }, failed); }
      else if (act === "csv") copy(window.IIC_CSV, "CSV copied: paste it into a spreadsheet");
      else if (act === "fb") { ev.preventDefault(); window.open(it.href, "_blank", "noopener"); }
      closeMenu(true); return;
    }
    if (!t.closest || !t.closest(".sharemenu")) closeMenu();
  });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") { closeMenu(true); hideTips(); } });
  // ---- contents list: mark the section in view ----
  var toc = document.querySelectorAll('.rail ol a[href^="#"]');
  if (toc.length && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting) toc.forEach(function (a) {
      if (a.getAttribute("href") === "#" + en.target.id) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); }); }); }, { rootMargin: "-20% 0px -70% 0px" });
    toc.forEach(function (a) { var s = document.getElementById(a.getAttribute("href").slice(1)); if (s) io.observe(s); });
  }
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
      var gap = function (tr) { return tr.cells[col].textContent.trim().charAt(0) === "\u2014"; };  // a dash: no figure
      rows.sort(function (a, b) { if (gap(a) || gap(b)) return gap(a) - gap(b);  // gaps last, in both directions
        var x = key(a), y = key(b); return (x > y ? 1 : x < y ? -1 : 0) * (dir === "ascending" ? 1 : -1); });
      rows.forEach(function (r) { table.tBodies[0].appendChild(r); });
    };
    th.addEventListener("click", sort);
    th.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); sort(); } });
  });
})();
"""


def gdp_meta():
    t = f"GDP of {STATE} {latest}: ₹{facts['gsdp_latest_lc']} lakh crore"
    return dict(title=t, description=f"{STATE} GDP (GSDP) is ₹{facts['gsdp_latest_lc']} lakh crore in {latest}. Trend since {first}, real growth, rank among states and income per person, from MoSPI data.",
                path=URL_PATH, og_title=t, og_description=f"{STATE} GSDP, trend since {first}, rank among states and income per person. Data: MoSPI.",
                og_image=OG_IMAGE, og_alt=f"GDP of {STATE} {latest}: ₹{facts['gsdp_latest_lc']} lakh crore at current prices", jsonld=jsonld)


def head(title_suffix, fonts_href, css, theme_color, extra="", meta=None):
    """meta: dict(title, description, path, og_title, og_description, og_image, og_alt, jsonld); None = the GDP page."""
    m = meta or gdp_meta()
    fonts = (f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             f'<link rel="stylesheet" href="{fonts_href}">' if fonts_href else "")
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta name="theme-color" content="{theme_color}">
<title>{e(m["title"])}{title_suffix}</title>
<meta name="description" content="{e(m["description"])}">
<link rel="canonical" href="https://indiaincharts.com{m["path"]}">
<meta property="og:type" content="website"><meta property="og:url" content="https://indiaincharts.com{m["path"]}">
<meta property="og:title" content="{e(m["og_title"])}">
<meta property="og:description" content="{e(m["og_description"])}">
<meta property="og:image" content="{m["og_image"]}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="675">
<meta property="og:image:alt" content="{e(m["og_alt"])}">
<meta name="twitter:card" content="summary_large_image">
{fonts}{extra}
<script type="application/ld+json">{json.dumps(m["jsonld"], ensure_ascii=False)}</script>
<style>{css}</style>
</head>'''


# Hybrid share images (decision 2026-12-17): the 1200 x 675 card is the one image made at build time, stored on R2.
OG_IMAGE = f"https://media.indiaincharts.com{URL_PATH}card-1200x675.png"
RANKING_PATH = "/economy/gsdp/ranking/"


def proto_bar(name, cls="proto"):
    return (f'<div class="{cls}" role="note">Design option {e(name)}. Prototype for review: real MoSPI data (fetched {FETCHED}); '
            f'buttons are placeholders. <a href="index.html">All options</a></div>')


def tail(js_file=None, csv=None, extra_js=()):
    """js_file: write the page script to this file (cached once for every page) instead of inlining it.
    csv: text for window.IIC_CSV (default: the GDP table). extra_js: more script file names, each loaded with defer."""
    csv_json = json.dumps(csv_text if csv is None else csv)
    extra = "".join(f'<script src="{f}" defer></script>' for f in extra_js)
    if js_file:
        open(os.path.join(OUT_DIR, js_file), "w").write(COMMON_JS)
        return f'<script>window.IIC_CSV = {csv_json};</script><script src="{js_file}" defer></script>{extra}\n</body>\n</html>\n'
    return f"<script>window.IIC_CSV = {csv_json};{COMMON_JS}</script>{extra}\n</body>\n</html>\n"


def write(fname, page):
    path = os.path.join(OUT_DIR, fname)
    open(path, "w").write(page)
    return path, len(page.encode())
