import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "options"))
from textstd import source_line, notes_html, method_html, citation, banned_phrases


class TextStd(unittest.TestCase):
    def test_source_line(self):
        self.assertEqual(source_line("MoSPI", "National Accounts Statistics, state series", "2011-12 base", "fetched 9 Oct 2026"),
                         "Source: MoSPI, National Accounts Statistics, state series (2011-12 base), fetched 9 Oct 2026.")
        self.assertEqual(source_line("NITI Aayog", "National Multidimensional Poverty Index", "2023", ""),
                         "Source: NITI Aayog, National Multidimensional Poverty Index (2023).")

    def test_notes(self):
        self.assertIn("<li>Note: 2025-26 figures cover 15 states.</li>", notes_html(["2025-26 figures cover 15 states."]))
        with self.assertRaises(ValueError):
            notes_html(["a.", "b.", "c.", "d."])
        with self.assertRaises(ValueError):
            notes_html(["no full stop"])

    def test_method_links_methodology(self):
        self.assertIn('href="/methodology/"', method_html([("Base year", "2011-12.")]))

    def test_citation(self):
        self.assertEqual(citation("GDP of Maharashtra", "/economy/gsdp/maharashtra/", 2026, "17 December 2026", "MoSPI"),
                         "IndiaInCharts (2026). GDP of Maharashtra. https://indiaincharts.com/economy/gsdp/maharashtra/ (accessed 17 December 2026). Data: MoSPI.")

    def test_banned(self):
        self.assertEqual(banned_phrases("<p>Figures you may see</p>"), ["you may see"])
        self.assertEqual(banned_phrases("<summary>What is GSDP?</summary><p>Plain fact.</p>"), [])

    def test_banned_word_bounded(self):
        self.assertEqual(banned_phrases("<p>adjust the figures</p>"), [])
        self.assertEqual(banned_phrases("<p>Just so</p>"), ["just"])
        self.assertEqual(banned_phrases("We publish"), ["we"])
        self.assertEqual(banned_phrases("<p>Is it?</p>"), ["?"])
        self.assertEqual(banned_phrases("<p>Our data, not ours</p>"), ["our"])

    def test_notes_escape(self):
        self.assertIn("&lt;b&gt;", notes_html(["a <b> b."]))
        self.assertNotIn("<b>", notes_html(["a <b> b."]))


if __name__ == "__main__":
    unittest.main()
