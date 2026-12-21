"""Turn an official state/UT boundary file into compact SVG paths for the site's India map.

Standard library only. Steps:
1. read polygons (GeoJSON, or an ESRI shapefile + .dbf),
2. project with a Lambert conformal conic fitted to India,
3. snap to a fine grid, cut every ring into arcs wherever the set of units sharing a point changes,
4. simplify each arc once (Douglas-Peucker), so a border shared by two states stays identical in both,
5. write one SVG path per unit, plus a small marker point for units too small to see.

The boundary file decides what the map shows; this code never invents or moves a boundary.
Every unit keeps at least its largest ring, however small.
Usage: python pipeline/geo/india_map.py <boundary file> <name field> <out.json> [tolerance_px]
"""
import json
import math
import re
import os
import struct
import sys

# ---------- reading ----------

def read_geojson(path, name_field):
    """GeoJSON FeatureCollection, or GeoJSON Lines (.geojsonl: one feature per line)."""
    if path.lower().endswith((".geojsonl", ".jsonl", ".ndjson")):
        features = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    else:
        features = json.load(open(path, encoding="utf-8"))["features"]
    out = []
    for f in features:
        g, name = f["geometry"], f["properties"][name_field]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        out.append((name, [[[(float(x), float(y)) for x, y, *_ in ring] for ring in poly] for poly in polys]))
    return out


def read_dbf(path):
    with open(path, "rb") as f:
        _, _, _, _, n, hlen, rlen = struct.unpack("<BBBBIHH", f.read(12))
        f.seek(32)
        fields = []
        while True:
            d = f.read(32)
            if d[0] == 0x0D:
                break
            fields.append((d[:11].split(b"\0")[0].decode("latin-1"), d[11:12].decode(), d[16]))
        f.seek(hlen)
        rows = []
        for _ in range(n):
            rec = f.read(rlen)
            pos, row = 1, {}
            for name, _, size in fields:
                row[name] = rec[pos:pos + size].decode("utf-8", "replace").strip()
                pos += size
            rows.append(row)
    return rows


def read_shp(path, name_field):
    attrs = read_dbf(path[:-4] + ".dbf")
    out = []
    with open(path, "rb") as f:
        f.seek(100)
        i = 0
        while True:
            head = f.read(8)
            if len(head) < 8:
                break
            _, clen = struct.unpack(">ii", head)
            rec = f.read(clen * 2)
            stype = struct.unpack("<i", rec[:4])[0]
            if stype in (5, 15, 25):  # polygon (Z/M variants share the 2-D part)
                nparts, npts = struct.unpack("<ii", rec[36:44])
                parts = list(struct.unpack(f"<{nparts}i", rec[44:44 + 4 * nparts])) + [npts]
                base = 44 + 4 * nparts
                pts = [struct.unpack("<dd", rec[base + 16 * k: base + 16 * k + 16]) for k in range(npts)]
                rings = [pts[parts[k]:parts[k + 1]] for k in range(nparts)]
                out.append((attrs[i][name_field], [[r] for r in rings]))  # each ring as its own polygon; fill-rule evenodd handles holes
            i += 1
    return out


# ---------- projection: Lambert conformal conic for India (standard parallels 12.47 N, 35.17 N) ----------

def lcc(lat1=12.472944, lat2=35.172806, lat0=24.0, lon0=80.0):
    r = math.radians
    p1, p2, p0 = r(lat1), r(lat2), r(lat0)
    n = math.log(math.cos(p1) / math.cos(p2)) / math.log(math.tan(math.pi / 4 + p2 / 2) / math.tan(math.pi / 4 + p1 / 2))
    F = math.cos(p1) * math.tan(math.pi / 4 + p1 / 2) ** n / n
    rho0 = F / math.tan(math.pi / 4 + p0 / 2) ** n

    def proj(lon, lat):
        rho = F / math.tan(math.pi / 4 + r(lat) / 2) ** n
        t = n * (r(lon) - r(lon0))
        return rho * math.sin(t), -(rho0 - rho * math.cos(t))  # y grows downwards (SVG)
    return proj


# ---------- simplification ----------

def dp(pts, tol):
    """Douglas-Peucker, iterative; keeps both ends."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = pts[a], pts[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1e-12
        best, bi = -1.0, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L if (dx or dy) else math.hypot(px - ax, py - ay)
            if d > best:
                best, bi = d, i
        if best > tol and bi > 0:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def ring_area(ring):
    return 0.5 * sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]))


def rel_path(ring, grid):
    """SVG path with relative moves at 0.1 px: 'M12.3 4.5l1.2-0.4...z' (about a third smaller than absolute)."""
    tenth = lambda v: round(v * grid * 10)  # integer tenths of a pixel; deltas summed exactly, so no drift
    pts = [(tenth(x), tenth(y)) for x, y in ring]
    def num(t):  # 12 -> "1.2", 5 -> ".5", -5 -> "-.5", 100 -> "10", 0 -> "0"
        v = f"{abs(t) / 10:.1f}".rstrip("0").rstrip(".") or "0"
        v = v[1:] if v.startswith("0.") else v
        return ("-" if t < 0 else "") + v
    out = [f"M{num(pts[0][0])} {num(pts[0][1])}l"]
    prev = pts[0]
    for x, y in pts[1:]:
        dx, dy = x - prev[0], y - prev[1]
        if dx or dy:
            a, b = num(dx), num(dy)
            out.append((a if not out[-1] or out[-1][-1] == "l" or a.startswith("-") else " " + a) + (b if b.startswith("-") else " " + b))
            prev = (x, y)
    return "".join(out) + "z"


def build(units, width=600, tol_px=0.6, min_ring_px2=2.0, grid=0.05):
    # Geographic (lon/lat) input is projected here; already-projected input (metres) is only flipped to SVG's y-down.
    sample = [p for _, polys in units for poly in polys for ring in poly for p in ring[:1]]
    geographic = all(-180 <= x <= 180 and -90 <= y <= 90 for x, y in sample)
    proj = lcc() if geographic else (lambda x, y: (x, -y))
    projected = [(name, [[[proj(x, y) for x, y in ring] for ring in poly] for poly in polys]) for name, polys in units]
    xs = [p[0] for _, polys in projected for poly in polys for ring in poly for p in ring]
    ys = [p[1] for _, polys in projected for poly in polys for ring in poly for p in ring]
    minx, miny = min(xs), min(ys)
    s = width / (max(xs) - minx)
    height = (max(ys) - miny) * s
    q = lambda p: (round((p[0] - minx) * s / grid), round((p[1] - miny) * s / grid))  # integer grid, grid px per step

    rings = []  # (unit index, [grid points]) with closing point dropped and consecutive duplicates removed
    for ui, (_, polys) in enumerate(projected):
        for poly in polys:
            for ring in poly:
                pts = []
                for p in ring:
                    g = q(p)
                    if not pts or pts[-1] != g:
                        pts.append(g)
                if len(pts) > 1 and pts[0] == pts[-1]:
                    pts.pop()
                if len(pts) >= 3:
                    rings.append((ui, pts))

    users = {}
    for ui, pts in rings:
        for p in pts:
            users.setdefault(p, set()).add(ui)

    cache = {}

    def simp(run):
        n = len(run)
        key = (run[0], run[n // 2], run[-1], n)
        rkey = (run[-1], run[n - 1 - n // 2], run[0], n)  # the same arc seen from the neighbouring unit
        if key in cache:
            return cache[key]
        if rkey in cache:
            return cache[rkey][::-1]
        out = dp(run, tol_px / grid)
        cache[key] = out
        return out

    paths = {i: [] for i in range(len(units))}
    fallback = {}  # largest simplified ring per unit, so no unit ever vanishes (e.g. Lakshadweep)
    for ui, pts in rings:
        n = len(pts)
        sig = [frozenset(users[p]) for p in pts]
        cuts = [i for i in range(n) if sig[i] != sig[i - 1] or sig[i] != sig[(i + 1) % n] or len(sig[i]) > 2]
        if not cuts:
            out = dp(pts + [pts[0]], tol_px / grid)[:-1]
        else:
            start = cuts[0]
            order = pts[start:] + pts[:start] + [pts[start]]
            cidx = sorted((c - start) % n for c in cuts) + [n]
            out = []
            for a, b in zip(cidx, cidx[1:]):
                out += simp(order[a:b + 1])[:-1]
        if len(out) < 3:
            out = pts if len(pts) <= 8 else pts[::max(1, len(pts) // 8)]
        if abs(ring_area(out)) * grid * grid >= min_ring_px2:
            paths[ui].append(out)
        elif ui not in fallback or abs(ring_area(out)) > abs(ring_area(fallback[ui])):
            fallback[ui] = out
    for ui, ring in fallback.items():
        if not paths[ui]:
            paths[ui].append(ring)

    f = lambda v: f"{v * grid:.1f}".rstrip("0").rstrip(".")
    result = {}
    for ui, (name, _) in enumerate(units):
        d = "".join(rel_path(r, grid) for r in paths[ui])
        # label/marker point: centroid of the largest ring (in px)
        biggest = max(paths[ui], key=lambda r: abs(ring_area(r)), default=None)
        if biggest:
            A = ring_area(biggest) or 1e-9
            cx = sum((x1 + x2) * (x1 * y2 - x2 * y1) for (x1, y1), (x2, y2) in zip(biggest, biggest[1:] + biggest[:1])) / (6 * A)
            cy = sum((y1 + y2) * (x1 * y2 - x2 * y1) for (x1, y1), (x2, y2) in zip(biggest, biggest[1:] + biggest[:1])) / (6 * A)
            area_px = sum(abs(ring_area(r)) for r in paths[ui]) * grid * grid
        else:
            cx = cy = area_px = 0
        result[name] = {"d": d, "c": [round(cx * grid, 1), round(cy * grid, 1)], "area_px": round(area_px, 1)}
    return {"width": width, "height": round(height, 1), "units": result}


if __name__ == "__main__":
    src, field, out = sys.argv[1:4]
    tol = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6
    units = read_shp(src, field) if src.lower().endswith(".shp") else read_geojson(src, field)
    res = build(units, tol_px=tol)
    json.dump(res, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"{len(res['units'])} units, {os.path.getsize(out) / 1024:.1f} KB, {res['width']}x{res['height']}")
    for k, v in sorted(res["units"].items(), key=lambda kv: kv[1]["area_px"]):
        print(f"  {k}: {v['area_px']} px², {len(v['d'])} chars")
