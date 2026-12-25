"""The India map as data: units by LGD id, quintile shading classes, fitted value labels, tooltips.

Ported from site/prototype/options/common.py (_norm, ALIASES, compact_path, _map_units, _dispute_shape, bins, _leader,
measure_map). The output holds no markup: positions, classes and text only. The site draws it.
"""
import json
import re
import unicodedata
from collections.abc import Callable
from itertools import pairwise
from pathlib import Path

from .. import tables
from . import maplabels as ml
from .load import Inputs

# Survey of India spellings that differ from the LGD names (after _norm).
ALIASES = {"nct of delhi": "delhi", "national capital territory of delhi": "delhi", "pondicherry": "puducherry",
           "orissa": "odisha", "uttaranchal": "uttarakhand", "andaman and nicobar": "andaman and nicobar islands",
           "the dadra and nagar haveli and daman and diu": "dadra and nagar haveli and daman and diu"}
MIN_RING_AREA = 30  # rings smaller than this (islands, slivers; about 30 px² at map scale) are never simplified


def _strip(name: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", name) if not unicodedata.combining(ch))  # ARUNĀCHAL -> ARUNACHAL


def _norm(name: str) -> str:
    n = re.sub(r"[^a-z ]", " ", _strip(name).lower().replace("&", " and "))
    n = re.sub(r"\s+", " ", n).strip()
    return ALIASES.get(n, n)


def _tenths(t) -> int:
    return round(float(t) * 10)


def _fmt_tenths(n: int) -> str:
    whole, frac = divmod(abs(n), 10)
    t = (str(whole) if whole or not frac else "") + (f".{frac}" if frac else "")
    return ("-" if n < 0 else "") + (t or "0")


def ring_area(sub: str) -> float:
    """Absolute area of one ring 'M x y l dx dy ... z' in map units squared (shoelace)."""
    head, _, body = sub[1:-1].partition("l")
    x, y = (float(t) for t in head.replace("-", " -").split())
    pts, n = [(x, y)], [float(t) for t in body.replace("-", " -").split()]
    for dx, dy in zip(n[::2], n[1::2]):
        x, y = x + dx, y + dy
        pts.append((x, y))
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))) / 2


def compact_path(d: str, min_l1: int = 5) -> str:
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
                segs.append([ax, ay])
                ax = ay = 0
        if ax or ay:
            if segs:
                segs[-1][0] += ax
                segs[-1][1] += ay
            else:
                segs.append([ax, ay])
        toks = [_fmt_tenths(v) for sg in segs for v in sg]
        txt = "".join((" " if i and not t.startswith("-") else "") + t for i, t in enumerate(toks))
        out.append(f"M{_fmt_tenths(x0)} {_fmt_tenths(y0)}l{txt}z")
    return "".join(out)


def round_path(d: str) -> str:
    """Vertices to whole map units (the 600-wide display grid; on screen at most 0.38 px at 460 px wide), for the byte
    budget. Each absolute vertex is rounded by one function, so a border two neighbours share stays identical; steps
    that become zero are dropped, then the moves are written relative again. A ring that would collapse (fewer than
    3 distinct points or no area once rounded: small islands) keeps its one-decimal original, so no subpath is lost."""
    out = []
    for sub in re.findall(r"M[^Mz]*z", d):
        head, _, body = sub[1:-1].partition("l")
        x, y = (_tenths(t) for t in head.replace("-", " -").split())
        pts, nums = [(x, y)], [_tenths(t) for t in body.replace("-", " -").split()]
        for dx, dy in zip(nums[::2], nums[1::2]):
            x, y = x + dx, y + dy
            pts.append((x, y))
        whole: list[tuple[int, int]] = []
        for px, py in pts:
            q = ((px + 5) // 10, (py + 5) // 10)   # coordinates are positive: half up
            if not whole or q != whole[-1]:
                whole.append(q)
        while len(whole) > 1 and whole[-1] == whole[0]:   # "z" closes the ring
            whole.pop()
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(whole, whole[1:] + whole[:1]))
        if len(whole) < 3 or area == 0:
            out.append(sub)
            continue
        steps = [str(v) for p, q in pairwise(whole) for v in (q[0] - p[0], q[1] - p[1])]
        txt = "".join((" " if i and not t.startswith("-") else "") + t for i, t in enumerate(steps))
        out.append(f"M{whole[0][0]} {whole[0][1]}l{txt}z")
    return "".join(out)


def _name_index(inp: Inputs, geography: Path | None) -> dict[str, str]:
    """normalised name or alias -> geo id, for states and UTs."""
    index = {_norm(n): g for g, n in inp.names.items() if inp.types.get(g) != "country"}
    for row in tables.read(geography) if geography else []:
        if row["type"] == "country":
            continue
        for a in filter(None, row["aliases"].split("|")):
            index.setdefault(_norm(a), row["id"])
    return index


def map_units(geo_json: Path, inp: Inputs, *, geography: Path | None = None
              ) -> tuple[dict[str, dict], list[dict], float, float]:
    """({geo_id: {"d", "c", "area_px", "soi_name"}}, [disputed {"d", "between"}], W, H).
    Aliases come from `geography` (default: geography.csv two folders above the boundary file, when it exists).
    An unknown boundary name raises ValueError naming it (geography rule: fail loudly)."""
    if geography is None:
        guess = geo_json.resolve().parent.parent / "geography.csv"
        geography = guess if guess.exists() else None
    index = _name_index(inp, geography)
    geo = json.loads(geo_json.read_text(encoding="utf-8"))
    units: dict[str, dict] = {}
    disputed: list[dict] = []
    for raw, u in geo["units"].items():
        d = round_path(compact_path(u["d"]))
        if _norm(raw).startswith("disputed"):
            between = raw[raw.find("(") + 1:raw.rfind(")")] if "(" in raw else raw
            disputed.append({"d": d, "between": _strip(between).title()})
            continue
        g = index.get(_norm(raw))
        if g is None:
            raise ValueError(f"map unit '{raw}' matches no geography row")
        units[g] = {"d": d, "c": u["c"], "area_px": u["area_px"], "soi_name": raw}
    return units, disputed, geo["width"], geo["height"]


def bins(values: dict[str, float]) -> dict[str, int]:
    """Quintile bin 0-4 per unit, over the units that have a value."""
    ordered = sorted(values.values())
    return {g: min(4, int(ordered.index(v) * 5 / len(ordered))) for g, v in values.items()}


def measure_layer(units: dict[str, dict], values: dict[str, float], key: str, lead: str, label_fmt: str, *,
                  names: dict[str, str] | None = None, disputed: list[dict] = (), size: tuple[float, float] = (600, 689.3),
                  marker_below_px2: float = 60,
                  tip: Callable[[str, float, int], str] | None = None,
                  no_figure: Callable[[str], str] | None = None) -> dict:
    """One measure on the map. `lead` is "max" (highest value leads) or "min". `label_fmt` is a maplabels.fmt_label key.
    `tip(name, value, rank)` and `no_figure(name)` write the tooltips (names default to the geo id)."""
    names = names or {}
    name = lambda g: names.get(g, g)
    shade = bins(values)
    order = sorted(values, key=lambda g: (-values[g], name(g)))
    lead_geo = order[-1] if lead == "min" else order[0]
    groups: list[list[float]] = [[] for _ in range(5)]
    for v in sorted(values.values()):
        groups[min(4, int(sorted(values.values()).index(v) * 5 / len(values)))].append(v)
    legend = [{"lo": ml.fmt_label(label_fmt, g[0]), "hi": ml.fmt_label(label_fmt, g[-1])} for g in groups if g]
    marker_units = [g for g, u in units.items() if u["area_px"] < marker_below_px2]
    shapes = ml.shapes_for(units, [(None, d) for d in disputed], size[0], size[1], marker_units)
    labels = {}
    for g in sorted(values):
        text = ml.fmt_label(label_fmt, values[g])
        for _, fs in ml.LEVELS:
            pos = shapes.place(g, text, fs)
            if pos:
                labels[g] = {"x": pos[0], "y": pos[1], "text": text, "size": fs}
                break
    tips = {}
    for g in units:
        if g in values and tip:
            tips[g] = tip(name(g), values[g], order.index(g) + 1)
        elif g not in values and no_figure:
            tips[g] = no_figure(name(g))
    return {"key": key, "bins": shade, "lead": lead_geo, "legend": legend, "labels": labels, "tips": tips}


def map_facts(geo_json: Path, inp: Inputs, layers: list[dict], marker_below_px2: float = 60, *,
              geography: Path | None = None, mapped: tuple[dict, list, float, float] | None = None) -> dict:
    """Everything the site needs to draw the map: units largest first, each with its class and tooltip per layer.
    `layers` come from measure_layer, which must have been given the same marker_below_px2. `mapped` is a map_units
    result already parsed from `geo_json`; without it the outlines are read again."""
    units, disputed, w, h = mapped or map_units(geo_json, inp, geography=geography)
    out = []
    for g, u in sorted(units.items(), key=lambda kv: -kv[1]["area_px"]):
        classes = {L["key"]: (f'{L["key"]}{L["bins"][g]}' if g in L["bins"] else f'{L["key"]}nd') for L in layers}
        out.append({"geo": g, "name": inp.names[g], "d": u["d"],
                    "marker": list(u["c"]) if u["area_px"] < marker_below_px2 else None,
                    "classes": classes, "tips": {L["key"]: L["tips"][g] for L in layers if g in L["tips"]}})
    return {"w": w, "h": h, "units": out,
            "disputed": [{"d": d["d"], "title": f'Area under inter-state boundary dispute ({d["between"]}), as shown by Survey of India'}
                         for d in disputed],
            "layers": layers}
