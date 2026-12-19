"""Figure labels inside the map's states: only where they fit, the right numbers, clear of markers and the brand."""
import os, re, sys, unittest
from decimal import Decimal, ROUND_HALF_UP
sys.argv = ["x", "Maharashtra"]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "options")]
import rank_model as rm
import maplabels as ml
from common import _map_units, measure_map, measure_legend, has_real_map, india_map, rank_year, gsdp_rank
from palettes import INK


def rings(d):  # an independent reading of the path text (the build uses maplabels.parse_rings)
    out = []
    for sub in re.findall(r"M[^Mz]*z", d):
        head, _, body = sub[1:-1].partition("l")
        x, y = map(float, re.findall(r"-?\d*\.?\d+", head))
        pts, n = [(x, y)], list(map(float, re.findall(r"-?\d*\.?\d+", body)))
        for dx, dy in zip(n[::2], n[1::2]):
            x, y = x + dx, y + dy
            pts.append((x, y))
        out.append(pts)
    return out


def inside(rs, px, py):
    c = False
    for r in rs:
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
                c = not c
    return c


def box_points(x, y, w, h, n=12):
    """Corners, edge samples and a few interior points of the text box centred on (x, y)."""
    pts = []
    for i in range(n + 1):
        for j in range(n + 1):
            if i in (0, n) or j in (0, n) or (i % 4 == 0 and j % 4 == 0):
                pts.append((x - w / 2 + w * i / n, y - h / 2 + h * j / n))
    return pts


def rhu(v, key):  # half-up rounding of the model value to one decimal, in the label's unit
    q = Decimal(str(v)) / (100000 if key in ("g", "p") else 1)
    return str(q.quantize(Decimal("0.1"), ROUND_HALF_UP)) + ("L" if key == "p" else "")


@unittest.skipUnless(has_real_map(), "needs data/geo/india-states.json")
class MapLabels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g, cls.p, cls.m = rm.gsdp_measure(), rm.pc_measure(), rm.mpi_measure()
        cls.units, cls.disp, cls.W, cls.H = _map_units()
        cls.shapes = {n: rings(u["d"]) for n, u in cls.units.items()}
        cls.dshapes = [rings(u["d"]) for _, u in cls.disp]
        cls.marker_units = [n for n, u in cls.units.items() if u["area_px"] < 60]
        cls.svg = measure_map([cls.g, dict(cls.p, lead="min"), cls.m], "t")

    def labels(self, svg, key):
        """[(level, x, y, text, class)] of one measure's label groups."""
        out = []
        for g in re.finditer(r'<g class="lb( x\d)?" data-m="%s">(.*?)</g>' % key, svg):
            lv = {None: 1, " x2": 2, " x3": 3}[g.group(1)]
            for c, x, y, t in re.findall(r'<text class="(\w+)" x="(-?\d+)" y="(-?\d+)">([^<]*)</text>', g.group(2)):
                out.append((lv, int(x), int(y), t, c))
        return out

    def unit_at(self, x, y):
        hit = [n for n, rs in self.shapes.items() if inside(rs, x, y)]
        self.assertEqual(len(hit), 1, (x, y, hit))
        return hit[0]

    def test_labels_exist_for_every_measure(self):
        for m in (self.g, self.p, self.m):
            labs = self.labels(self.svg, m["key"])
            self.assertGreaterEqual(len(labs), 15, m["key"])
            self.assertGreaterEqual(len([l for l in labs if l[0] == 1]), 12, m["key"])

    def test_label_equals_model_value_rounded(self):
        for m in (self.g, self.p, self.m):
            seen = set()
            for lv, x, y, t, c in self.labels(self.svg, m["key"]):
                unit = self.unit_at(x, y)
                self.assertNotIn(unit, seen)
                seen.add(unit)
                self.assertEqual(t, rhu(m["values"][unit], m["key"]), (m["key"], unit))

    def test_known_values(self):
        by = lambda key: {self.unit_at(x, y): t for _, x, y, t, _ in self.labels(self.svg, key)}
        self.assertEqual(by("g")["Maharashtra"], "46.2")
        self.assertEqual(by("p")["Maharashtra"], rhu(self.p["values"]["Maharashtra"], "p"))
        self.assertTrue(by("p")["Maharashtra"].endswith("L"))
        self.assertEqual(by("m")["Bihar"], "33.8")

    def test_every_label_fits_inside_its_state(self):
        fs = {1: 21.0, 2: 19.0, 3: 13.7}
        for key in "gpm":
            for lv, x, y, t, c in self.labels(self.svg, key):
                w = sum(ml.ADV[ch] for ch in t) * fs[lv]
                h = 0.68 * fs[lv]
                unit = self.unit_at(x, y)
                for px, py in box_points(x, y, w + 2, h + 2):  # a 1-unit margin each side, checked by sampling
                    self.assertTrue(inside(self.shapes[unit], px, py), (key, unit, t, px, py))
                    self.assertFalse(any(inside(d, px, py) for d in self.dshapes), (key, unit, "disputed area"))

    def test_clear_of_markers_and_brand_and_never_on_a_marker_unit(self):
        mk = [tuple(self.units[n]["c"]) for n in self.marker_units]
        self.assertTrue(mk)
        for key in "gpm":
            for lv, x, y, t, c in self.labels(self.svg, key):
                self.assertNotIn(self.unit_at(x, y), self.marker_units)
                fs = {1: 21.0, 2: 19.0, 3: 13.7}[lv]
                w, h = sum(ml.ADV[ch] for ch in t) * fs, 0.68 * fs
                for mx, my in mk:  # nearest point of the box to each marker's dot
                    nx, ny = min(max(mx, x - w / 2), x + w / 2), min(max(my, y - h / 2), y + h / 2)
                    self.assertGreater(((nx - mx) ** 2 + (ny - my) ** 2) ** 0.5, 5, (key, t, mx, my))
                self.assertFalse(x - w / 2 < 125 and y + h / 2 > self.H - 26, (key, t, "brand"))

    def test_only_units_that_fit_are_labelled(self):
        """Every unit without a label really has no room at the smallest size (brute force, 1-unit grid, sampled box)."""
        fs = ml.LEVELS[-1][1]
        for m in (self.g, self.p, self.m):
            labelled = {self.unit_at(x, y) for _, x, y, _, _ in self.labels(self.svg, m["key"])}
            for unit, v in m["values"].items():
                if unit in labelled:
                    continue
                if unit in self.marker_units:
                    continue
                t = ml.fmt_label(m["key"], v)
                w, h = sum(ml.ADV[ch] for ch in t) * fs + 2 * ml.MARGIN, 0.68 * fs + 2 * ml.MARGIN
                xs = [p[0] for r in self.shapes[unit] for p in r]
                ys = [p[1] for r in self.shapes[unit] for p in r]
                found = None
                x = min(xs) + w / 2
                while x < max(xs) - w / 2 and not found:
                    y = min(ys) + h / 2
                    while y < max(ys) - h / 2:
                        if all(inside(self.shapes[unit], px, py) for px, py in box_points(x, y, w, h, 8)):
                            found = (x, y); break
                        y += 1
                    x += 1
                self.assertIsNone(found, f"{m['key']} {unit}: a {t} label would fit at {found}")

    def test_marker_units_have_no_labels(self):
        for key in "gpm":
            names = {self.unit_at(x, y) for _, x, y, _, _ in self.labels(self.svg, key)}
            self.assertFalse(names & set(self.marker_units))

    def test_leader_label_is_marked_and_others_use_shade_classes(self):
        labs = self.labels(self.svg, "g")
        lead = [l for l in labs if l[4] == "hl"]
        self.assertEqual(len(lead), 1)
        self.assertEqual(self.unit_at(lead[0][1], lead[0][2]), "Maharashtra")
        p_lead = [self.unit_at(x, y) for _, x, y, _, c in self.labels(self.svg, "p") if c == "hl"]
        low = min(self.p["values"], key=self.p["values"].get)  # the map was built with lead="min" for income per person
        self.assertEqual(p_lead, [low])
        for _, _, _, _, c in labs:
            self.assertRegex(c, r"^(hl|b[0-4])$")

    def test_groups_carry_the_measure_so_the_switch_hides_them(self):
        self.assertEqual(len(re.findall(r'<g class="lb[^"]*"(?! data-m)', self.svg)), 0)
        css = __import__("common").measure_css([self.g, self.p])
        self.assertIn('.rk:has(#m-p:checked) [data-m]:not([data-m="p"]){display:none}', css)

    def test_legend_names_the_label_unit(self):
        self.assertIn("labels in ₹ lakh", measure_legend(self.p))
        self.assertNotIn("labels in", measure_legend(self.g))

    def test_atlas_map_labels(self):
        svg = india_map(mine_word="shown in red")
        vals = {s: v for v, s in gsdp_rank}
        groups = re.findall(r'<g class="lb[^"]*">(.*?)</g>', svg)
        texts = re.findall(r'<text class="(\w+)" x="(-?\d+)" y="(-?\d+)">([^<]*)</text>', "".join(groups))
        self.assertGreaterEqual(len(texts), 15)
        for c, x, y, t in texts:
            unit = self.unit_at(int(x), int(y))
            self.assertEqual(t, rhu(vals[unit], "g"), unit)
            self.assertEqual(c == "hl", unit == "Maharashtra")

    def test_contrast_on_every_shade_in_both_themes(self):
        from atlas_shell import atlas_css
        css = atlas_css(INK) + ml.label_css(INK)
        for mode, mark in (("light", ":root{--bg"), ("dark", ":root[data-theme=dark]{--bg")):
            block = css[css.index(mark):]
            block = block[:block.index("}")]
            tok = dict(re.findall(r"--(t\d|ti\d|hl):(#[0-9a-f]{6})", block))
            for n in range(5):
                self.assertGreaterEqual(ml.contrast(tok[f"ti{n}"], tok[f"t{n}"]), 4.5, (mode, n))
            tih = re.search(r":root\[data-theme=dark\]\{--tih:(#\w+)\}" if mode == "dark" else r":root\{--tih:(#\w+)\}", css).group(1)
            self.assertGreaterEqual(ml.contrast(tih, tok["hl"]), 4.5, (mode, "highlighted state"))

    def test_styles(self):
        css = ml.label_css(INK)
        for needle in ("pointer-events:none", "tabular-nums", "font-size:21px", "@media (min-width:640px)", "@media (min-width:800px)"):
            self.assertIn(needle, css)

    def test_share_image_script_keeps_only_the_selected_measure(self):
        from common import COMMON_JS
        self.assertIn('g.getAttribute("data-m") !== on.id.slice(2)', COMMON_JS)
        self.assertIn("font-variant-numeric", COMMON_JS)

    def test_page_sizes(self):
        import a_atlas
        self.assertLess(len(a_atlas.page().encode()), 100_000)


if __name__ == "__main__":
    unittest.main()
