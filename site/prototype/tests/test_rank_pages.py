import os, re, subprocess, sys, unittest
OPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "options")
sys.path.insert(0, OPT)
from textstd import banned_phrases


class RankPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, "r_rank.py"], cwd=OPT, check=True, capture_output=True)
        cls.rich = open(os.path.join(OPT, "richest-state.html")).read()
        cls.poor = open(os.path.join(OPT, "poorest-state.html")).read()

    def test_sizes(self):
        for name in ("richest-state.html", "poorest-state.html"):
            self.assertLess(os.path.getsize(os.path.join(OPT, name)), 100_000, name)

    def test_answer_names_both_leaders(self):
        ans = re.search(r'<p class="answer">(.*?)</p>', self.rich, re.S).group(1)
        self.assertIn("Maharashtra", ans)
        self.assertIn("Sikkim", ans)
        self.assertIn("₹46.22 lakh crore", ans)
        self.assertIn("₹6,46,183", ans)

    def test_poorest_wording_neutral(self):
        low = self.poor.lower()
        self.assertNotIn("worst", low)
        self.assertNotIn("best", low)
        self.assertNotIn("sample", low)

    def test_mpi_real_data_no_sample_wording(self):
        self.assertIn("Poverty share (MPI)</label>", self.poor)
        self.assertRegex(self.poor, r"<th[^>]*>Poverty share, 2019-21 \(%\)")
        self.assertIn("rank_mpi", self.poor)
        self.assertNotIn("rank_mpi_sample", self.poor)
        self.assertIn("NITI Aayog, National Multidimensional Poverty Index: A Progress Review 2023 (NFHS-5, 2019-21)", self.poor)
        for page in (self.rich, self.poor):
            self.assertNotIn("sample", re.sub(r'<div class="proto".*?</div>', "", page, flags=re.S).lower().replace("sample states", ""))
        self.assertRegex(self.poor, r"Bihar</th><td>[\d,]+<span class=\"rn\"> \u00b7 \d+</span></td><td>33\.76<span class=\"rn\"> \u00b7 1</span>")
        self.assertIn("14.96%", self.poor)

    def test_text_standard(self):
        for page in (self.rich, self.poor):
            self.assertEqual(banned_phrases(page), [])
            self.assertEqual(page.count("<li>Note:"), 2)

    def test_prototype_facts_only_in_banner(self):
        for page in (self.rich, self.poor):
            self.assertNotIn("RBI Handbook", re.sub(r'<div class="proto".*?</div>', "", page, flags=re.S))

    def test_switch_and_scope(self):
        self.assertIn('<div class="page rk">', self.rich)
        self.assertIn('id="m-g" checked', self.rich)
        self.assertIn('id="m-p" checked', self.poor)
        self.assertIn('id="m-m"', self.poor)
        self.assertEqual(len(re.findall(r"<tr><th scope=\"row\">", self.rich)), 36)

    def test_per_measure_share_titles(self):
        for page in (self.rich, self.poor):
            for fig in ("map", "rank"):
                tag = re.search(r'<div class="sfoot"[^>]*data-fig="%s"[^>]*>' % fig, page).group(0)
                self.assertEqual(len(re.findall(r"data-title-\w=", tag)), 2, fig)

    def _lead(self, page, cls):
        return re.search(r'<g class="st [^"]*%s[^"]*"><title>([^.<]*)' % cls, page).group(1)

    def test_leaders_on_map_and_bars(self):
        self.assertEqual(self._lead(self.rich, "lead-g"), "Maharashtra")
        self.assertEqual(self._lead(self.rich, "lead-p"), "Sikkim")
        self.assertEqual(self._lead(self.poor, "lead-p"), "Bihar")
        first = re.search(r'<ol class="hbars" data-m="p".*?<span class="hn">([^<]*)</span>', self.poor, re.S).group(1)
        self.assertEqual(first, "Bihar")

    def test_table_headers_years_and_sources(self):
        for page in (self.rich, self.poor):
            self.assertNotIn("Newest year", page)
            self.assertIn("2024-25", re.search(r"<thead>(.*?)</thead>", page, re.S).group(1))
        self.assertIn("2019-21", re.search(r"<thead>(.*?)</thead>", self.poor, re.S).group(1))
        cap = re.search(r"<caption>(.*?)</caption>", self.poor, re.S).group(1)
        self.assertIn("NITI Aayog", cap)
        self.assertIn("MoSPI", cap)

    def test_table_has_three_columns_with_rank_in_the_value(self):
        for page in (self.rich, self.poor):
            t = re.search(r"<table id=\"data-table\".*?</table>", page, re.S).group(0)
            self.assertEqual(len(re.findall(r"<th scope=\"col\"", t)), 3)
            for row in re.findall(r"<tr><th scope=\"row\">.*?</tr>", t):
                self.assertEqual(row.count("<td>"), 2)
        self.assertRegex(self.rich, r'Maharashtra</th><td>46\.22<span class="rn"> \u00b7 1</span></td>')
        self.assertIn("rank_gsdp", self.rich)  # the CSV keeps separate rank columns

    def test_captions_short(self):
        self.assertIn('<p class="mcredit" data-m="g">Data: 2024-25. Source: MoSPI. Boundaries: Survey of India.</p>', self.rich)
        self.assertIn('<p class="mcredit" data-m="m">Data: 2019-21. Source: NITI Aayog. Boundaries: Survey of India.</p>', self.poor)
        for page in (self.rich, self.poor):
            self.assertNotIn('class="updated"', page)
            self.assertNotIn("Next update:", page)

    def test_poorest_answer_no_nested_brackets(self):
        ans = re.search(r'<p class="answer">(.*?)</p>', self.poor, re.S).group(1)
        self.assertIn("has both the lowest income", ans)
        self.assertNotRegex(ans, r"\([^)]*\([^)]*\)")

    def test_faq_cites_niti_no_dead_link(self):
        self.assertIn("Definition: NITI Aayog", self.poor)
        self.assertNotIn("/economy/poverty/", self.poor)

    def test_missing_shown_as_dash(self):
        row = re.search(r"<tr><th[^>]*>Nagaland</th>(.*?)</tr>", self.rich, re.S).group(1)
        self.assertIn("—", row)


if __name__ == "__main__":
    unittest.main()
