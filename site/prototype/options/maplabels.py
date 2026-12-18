"""Figure labels inside the states of the India maps (owner approved 2026-12-18; docs/design-system.md, "Map labels").

A label is drawn only where its text box fits fully inside the state's shape. Build time, plain Python:
  1. a distance field over the shape (grid, 2 map units): how far each point is from the boundary, inside the shape only;
  2. candidates are tried deepest first (an approximate pole of inaccessibility); the first whose text box, grown by a
     margin, crosses no boundary edge, keeps clear of the small-unit markers, the disputed-area shapes and the in-map
     brand, is the label's place.
Fit does not depend on how large the map is drawn, only on the font size in map units, so each label is placed at the
largest of three font sizes it fits (LEVELS): level 1 shows on every screen, 2 and 3 only where the map is drawn wider.
"""
import re

# Anek Latin 600, tabular figures, measured in the browser at 100 px (advance widths in em; digits are 0.65 em tall)
ADV = {**{str(i): 0.5734 for i in range(10)}, ".": 0.2211, "L": 0.4992, "%": 0.7733}
CAP = 0.68          # text box height in em (digit height plus overshoot)
MARGIN = 2.5        # clear space between the text box and the boundary, in map units
STEP = 2.0          # grid step of the distance field, in map units (1.0 for shapes whose bounding box is under SMALL_BBOX)
SMALL_BBOX = 4000
MARKER_CLEAR = 7.0  # keep this far from the centre of a small-unit marker (dot 3.5 plus outline plus air)
BRAND = (0.0, 26.0)  # the in-map "IndiaInCharts": from x=0, this tall above the bottom edge (it is about 125 units wide)
BRAND_W = 130.0
# (CSS class of the group, font size in map units); rendered size is about 10.5 px at the widths in LABEL_CSS
LEVELS = (("", 21.0), ("x2", 19.0), ("x3", 13.7))
LABEL_NOTE = {"p": "; labels in ₹ lakh"}  # added to a legend heading when the label unit differs from the legend's
SIZES = ",".join(f"{fs:g}" for _, fs in LEVELS)  # written to the SVG for the share-image maker


def text_box(text, fs):
    return sum(ADV[c] for c in text) * fs, CAP * fs


def parse_rings(d):
    """Rings of a path 'M x y l dx dy ... z' (relative moves) as lists of absolute points."""
    rings = []
    if re.search(r"[A-DF-KN-Za-df-km-y]|\d[eE][-+]?\d", d):  # only M, l, z and plain numbers are parsed
        raise ValueError("parse_rings: unsupported path command or exponent in map path")
    for sub in re.findall(r"M[^Mz]*z", d):
        head, _, body = sub[1:-1].partition("l")
        x, y = (float(t) for t in re.findall(r"-?\d*\.?\d+", head))
        pts = [(x, y)]
        n = [float(t) for t in re.findall(r"-?\d*\.?\d+", body)]
        for dx, dy in zip(n[::2], n[1::2]):
            x, y = x + dx, y + dy
            pts.append((x, y))
        rings.append(pts)
    return rings


def edges_of(rings):
    out = []
    for r in rings:
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            out.append((x1, y1, x2, y2, min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)))
    return out


def inside(edges, px, py):
    """Even-odd containment (the map fills with fill-rule evenodd)."""
    c = False
    for x1, y1, x2, y2, *_ in edges:
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def _seg_hits(x1, y1, x2, y2, rx0, rx1, ry0, ry1):
    """Does the segment touch the closed rectangle? (Liang-Barsky clip)"""
    t0, t1, dx, dy = 0.0, 1.0, x2 - x1, y2 - y1
    for p, q in ((-dx, x1 - rx0), (dx, rx1 - x1), (-dy, y1 - ry0), (dy, ry1 - y1)):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return False
                t0 = max(t0, t)
            else:
                if t < t0:
                    return False
                t1 = min(t1, t)
    return True


def _seg_dist2(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L))
    ex, ey = x1 + t * dx - px, y1 + t * dy - py
    return ex * ex + ey * ey


def distance_field(edges):
    """[(distance to the boundary, x, y)] for grid points inside the shape, deepest first."""
    xs = [e[4] for e in edges] + [e[5] for e in edges]
    ys = [e[6] for e in edges] + [e[7] for e in edges]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    step = STEP if (x1 - x0) * (y1 - y0) >= SMALL_BBOX else STEP / 2  # small shapes are cheap: search them finer
    pts = []
    gx = x0 + step / 2
    while gx < x1:
        gy = y0 + step / 2
        while gy < y1:
            if inside(edges, gx, gy):
                best = 1e18
                for ax, ay, bx, by, lx, hx, ly, hy in edges:
                    # lower bound from the edge's bounding box: skip edges that cannot beat the best so far
                    ddx = lx - gx if gx < lx else (gx - hx if gx > hx else 0.0)
                    ddy = ly - gy if gy < ly else (gy - hy if gy > hy else 0.0)
                    if ddx * ddx + ddy * ddy >= best:
                        continue
                    d2 = _seg_dist2(gx, gy, ax, ay, bx, by)
                    if d2 < best:
                        best = d2
                pts.append((best ** 0.5, gx, gy))
            gy += step
        gx += step
    pts.sort(reverse=True)
    return pts


def box_fits(edges, cx, cy, w, h, obstacles=(), markers=(), brand=None, margin=MARGIN):
    """True when the text box (w x h, centred on cx, cy) grown by `margin` lies wholly inside the shape described by
    `edges`, and clear of `obstacles` (edge lists of other shapes), `markers` (centres) and `brand` (x0, y0, x1, y1)."""
    rx0, rx1, ry0, ry1 = cx - w / 2 - margin, cx + w / 2 + margin, cy - h / 2 - margin, cy + h / 2 + margin
    if not inside(edges, cx, cy):
        return False
    for ax, ay, bx, by, lx, hx, ly, hy in edges:
        if hx < rx0 or lx > rx1 or hy < ry0 or ly > ry1:
            continue
        if _seg_hits(ax, ay, bx, by, rx0, rx1, ry0, ry1):
            return False
    for ob in obstacles:
        if inside(ob, cx, cy):
            return False
        for ax, ay, bx, by, lx, hx, ly, hy in ob:
            if not (hx < rx0 or lx > rx1 or hy < ry0 or ly > ry1) and _seg_hits(ax, ay, bx, by, rx0, rx1, ry0, ry1):
                return False
    for mx, my in markers:
        nx, ny = min(max(mx, rx0), rx1), min(max(my, ry0), ry1)
        if (nx - mx) ** 2 + (ny - my) ** 2 < MARKER_CLEAR ** 2:
            return False
    if brand and not (rx1 < brand[0] or rx0 > brand[2] or ry1 < brand[1] or ry0 > brand[3]):
        return False
    return True


class Shapes:
    """The map's geometry for the fit test: every unit's edges, its distance field, and the things a label must avoid."""

    def __init__(self, units, disputed, W, H, marker_units):
        self.edges = {n: edges_of(parse_rings(u["d"])) for n, u in units.items()}
        self.obstacles = [edges_of(parse_rings(u["d"])) for _, u in disputed]
        self.markers = [tuple(units[n]["c"]) for n in marker_units]
        self.marker_units = set(marker_units)
        self.brand = (BRAND[0], H - BRAND[1], BRAND_W, H)
        self._field = {}

    def field(self, name):
        if name not in self._field:
            self._field[name] = distance_field(self.edges[name])
        return self._field[name]

    def place(self, name, text, fs):
        """(x, y) in whole map units, or None when the text does not fit at font size fs. The box is checked again
        after rounding, so the rounded place is the one that is proven to fit."""
        if name in self.marker_units:
            return None
        w, h = text_box(text, fs)
        need = min(w, h) / 2 + MARGIN
        for dist, gx, gy in self.field(name):
            if dist < need:
                break
            for cx, cy in ((round(gx), round(gy)),):
                if box_fits(self.edges[name], cx, cy, w, h, self.obstacles, self.markers, self.brand):
                    return int(cx), int(cy)
        return None


_CACHE = {}


def shapes_for(units, disputed, W, H, marker_units):
    key = (tuple(sorted((n, u["d"]) for n, u in units.items())), tuple(sorted(marker_units)), W, H)
    if key not in _CACHE:
        _CACHE[key] = Shapes(units, disputed, W, H, marker_units)
    return _CACHE[key]


def fmt_label(key, v):
    """Short label for a model value: g = GDP in rupee lakh crore (model value is in crore), p = income per person in
    rupee lakh with an L, m = poverty share in per cent. One decimal, halves rounded up."""
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal("0.1")
    d = Decimal(repr(float(v)))
    if key == "g":
        return str((d / 100000).quantize(q, ROUND_HALF_UP))
    if key == "p":
        return str((d / 100000).quantize(q, ROUND_HALF_UP)) + "L"
    if key == "m":
        return str(d.quantize(q, ROUND_HALF_UP))
    raise ValueError(key)


def label_markup(shapes, key, labels, bins, lead, group_attr=""):
    """SVG groups for one measure. labels: {unit: text}, bins: {unit: 0-4}, lead: the highlighted unit (or None).
    Level 1 labels (fit at the phone size) go in `<g class="lb">`, levels 2 and 3 in `<g class="lb x2">` and `x3`.
    Returns (markup, placed) with placed = {unit: (level, x, y, text)}."""
    groups = {cls: [] for cls, _ in LEVELS}
    placed = {}
    for name in sorted(labels):
        text = labels[name]
        for lv, (cls, fs) in enumerate(LEVELS, 1):
            pos = shapes.place(name, text, fs)
            if pos:
                c = "hl" if name == lead else f"b{bins[name]}"
                groups[cls].append(f'<text class="{c}" x="{pos[0]}" y="{pos[1]}">{text}</text>')
                placed[name] = (lv, pos[0], pos[1], text)
                break
    out = ""
    for cls, _ in LEVELS:
        if groups[cls]:
            out += f'<g class="lb{" " + cls if cls else ""}"{group_attr}>' + "".join(groups[cls]) + "</g>"
    return out, placed


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def on_colour(bg, light="#ffffff", dark="#111111"):
    """Label colour for a fill: whichever of white or near-black has the higher contrast."""
    return light if contrast(light, bg) >= contrast(dark, bg) else dark


def label_css(p):
    """CSS for labels. Size is set so text draws at about 10.5 px: the map is 300 px wide below 640 px, 460 px from 640,
    about 306 to 354 px from 800 (measured). Tablet width gets the most labels (level 3 is shown only there)."""
    out = ["text.hl{fill:var(--tih)}",
           ".lb{font-weight:600;font-size:%gpx;font-variant-numeric:tabular-nums;text-anchor:middle;pointer-events:none}" % LEVELS[0][1],
           ".lb text{transform:translateY(.34em)}",
           ".lb.x2,.lb.x3{display:none}"]
    out += [f".lb .b{n}{{fill:var(--ti{n})}}" for n in range(5)]
    out.append("@media (min-width:640px){.lb{font-size:%gpx}.lb.x2,.lb.x3{display:inline}}" % LEVELS[2][1])
    out.append("@media (min-width:800px){.lb{font-size:%gpx}.lb.x3{display:none}}" % LEVELS[1][1])
    hl_l, hl_d = on_colour(p["light"]["hl"]), on_colour(p["dark"]["hl"])
    out.append(f":root{{--tih:{hl_l}}}@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{--tih:{hl_d}}}}}:root[data-theme=dark]{{--tih:{hl_d}}}")
    return "".join(out)
