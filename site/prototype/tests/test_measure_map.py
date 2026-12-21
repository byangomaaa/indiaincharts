import html, os, re, sys, unittest
sys.argv = ["x", "Maharashtra"]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "options")]
import rank_model as rm
from common import compact_path, ring_area, GEO_JSON, _map_units, measure_map, measure_css, measure_legend, rank_bars, has_real_map


@unittest.skipUnless(has_real_map(), "needs data/geo/india-states.json")
class MeasureMap(unittest.TestCase):
    def setUp(self):
        self.g, self.p = rm.gsdp_measure(), rm.pc_measure()
        self.svg = measure_map([self.g, self.p], "test")

    def test_every_state_has_both_classes(self):
        groups = re.findall(r'<g class="st ([^"]*)">', self.svg)
        real = [c for c in groups if "dispute" not in c]
        self.assertEqual(len(real), 36)
        for c in real:
            self.assertRegex(c, r"\b(g[0-4]|gnd)\b")
            self.assertRegex(c, r"\b(p[0-4]|pnd)\b")

    def test_leaders_marked_once(self):
        self.assertEqual(self.svg.count("lead-g"), 1)
        self.assertEqual(self.svg.count("lead-p"), 1)
        self.assertRegex(self.svg, r'<g class="st [^"]*lead-g[^"]*"><title>Maharashtra')

    def test_leads_min(self):
        svg = measure_map([self.g, dict(self.p, lead="min")], "t")
        self.assertEqual(svg.count("lead-p"), 1)
        self.assertRegex(svg, r'<g class="st [^"]*lead-p[^"]*"><title>Bihar')

    def test_no_data_states(self):
        self.assertRegex(self.svg, r'<g class="st [^"]*gnd[^"]*"><title>Nagaland')

    def test_one_hatch_no_inline_fill_on_states(self):
        self.assertEqual(self.svg.count('id="nd-hatch"'), 1)
        self.assertEqual(self.svg.count('<svg'), 1)
        self.assertIn('class="indiamap mm"', self.svg)

    def test_title_lists_every_measure(self):
        m = re.search(r'<title>(Maharashtra[^<]*)</title>', self.svg).group(1)
        self.assertIn(self.g["fmt"](self.g["values"]["Maharashtra"]), m)
        self.assertIn(self.p["fmt"](self.p["values"]["Maharashtra"]), m)
        self.assertIn(self.g["year"], m)
        self.assertIn("no figure", re.search(r'<title>(Nagaland[^<]*)</title>', self.svg).group(1))

    def test_mpi_title_has_no_sample_flag(self):
        mp = rm.mpi_measure()
        svg = measure_map([self.p, mp], "t")
        self.assertNotIn("sample", svg)
        self.assertIn("33.76% (2019-21)", re.search(r'<title>(Bihar[^<]*)</title>', svg).group(1))

    def test_css_switch(self):
        css = measure_css([self.g, self.p])
        self.assertIn(".rk:has(#m-p:checked) .mm .lead-p path{fill:var(--hl)}", css)
        self.assertIn(".rk:has(#m-g:checked) .mm .g3 path{fill:var(--t3)}", css)
        self.assertIn(".rk:has(#m-g:checked) .mm .gnd path{fill:url(#nd-hatch)}", css)
        self.assertIn('.rk:has(#m-p:checked) [data-m]:not([data-m="p"]){display:none}', css)

    def test_legend(self):
        lg = measure_legend(self.p)
        self.assertIn('<div class="mlegend" data-m="p">', lg)
        self.assertIn("₹", lg)
        self.assertEqual(lg.count("<li>"), 6)

    def test_unit_names_match_map(self):
        from common import TILES
        self.assertEqual(set(rm.ALL_UNITS), set(TILES))

    def test_bars(self):
        html = rank_bars(self.p, top=10)
        self.assertEqual(html.count("<li"), 10)
        self.assertIn('data-m="p"', html)
        self.assertIn("class=mine", html.split("</li>")[0])

    def test_bars_mark_and_all(self):
        html = rank_bars(self.g, top=5, mark="Kerala")
        self.assertEqual(html.count("class=mine"), 1)
        self.assertRegex(html, r'class=mine title="Kerala')
        self.assertEqual(html.count("<li"), 5)
        self.assertGreater(rank_bars(self.g, all_rows=True).count("<li"), 25)
        self.assertIn("rank 1 of ", rank_bars(self.g).split("</li>")[0])

    def test_min_bars_rank_from_descending(self):
        pm = dict(self.p, lead="min")
        out = rank_bars(pm, top=3)
        first = out.split("</li>")[0]
        self.assertIn("class=mine", first)
        self.assertIn("Bihar: ", first)
        n = len(self.p["ranked"])
        self.assertEqual(n, 30)
        self.assertIn("rank 30 of 30", first)

    def test_marker_lead(self):
        # threshold raised so every unit gets a marker: the leader's marker must carry ld-g, once
        svg = measure_map([dict(self.g, lead="min")], "t", marker_below_px2=10**9)
        low = self.g["ranked"][-1][1]
        self.assertEqual(len(re.findall(r'<g class="mk [^"]*ld-g', svg)), 1)
        self.assertRegex(svg, r'<g class="mk [^"]*ld-g[^"]*"><title>' + re.escape(html.escape(low)))

    def test_css_marker_rule(self):
        css = measure_css([self.g])
        self.assertIn(".rk:has(#m-g:checked) .mm .mk.ld-g circle:not(.hit){fill:var(--hl)}", css)
        self.assertIn(".rk:has(#m-g:checked) .mm .mk.g2 circle:not(.hit){fill:var(--t2)}", css)

    def test_legend_ranges(self):
        lg, lp = measure_legend(self.g), measure_legend(self.p)
        self.assertIn("<p>Total GDP, ₹ lakh crore, 2024-25</p>", lg)
        self.assertIn("0.13\u20130.53</li>", lg)
        self.assertNotIn("lakh crore</li>", lg)
        self.assertIn("69,211\u20131,55,398</li>", lp)
        eq = dict(self.p, values={"A": 5.0, "B": 5.0}, fmt_n=lambda v: f"{v:g}")
        self.assertIn("></i>5</li>", measure_legend(eq))




@unittest.skipUnless(has_real_map(), "needs data/geo/india-states.json")
class CompactPath(unittest.TestCase):
    def test_no_ring_lost_or_flattened_and_area_within_5_percent(self):
        import json
        geo = json.load(open(GEO_JSON, encoding="utf-8"))
        for name, u in geo["units"].items():
            before = re.findall(r"M[^Mz]*z", u["d"])
            after = re.findall(r"M[^Mz]*z", compact_path(u["d"]))
            self.assertEqual(len(before), len(after), name)
            for b, a in zip(before, after):
                self.assertGreater(ring_area(a), 0, name)
            tb, ta = sum(map(ring_area, before)), sum(map(ring_area, after))
            self.assertLessEqual(abs(ta - tb), 0.05 * tb, name)
            for b, a in zip(before, after):
                self.assertLessEqual(abs(ring_area(a) - ring_area(b)), 0.05 * ring_area(b), name)


if __name__ == "__main__":
    unittest.main()
