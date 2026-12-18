import os, re, subprocess, sys, unittest
OPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "options")
sys.path.insert(0, OPT)
from textstd import banned_phrases


class CalcPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, "t_calc.py"], cwd=OPT, check=True, capture_output=True)
        cls.html = open(os.path.join(OPT, "inflation-calculator.html")).read()

    def test_size(self):
        self.assertLess(len(self.html.encode()), 100_000)
        self.assertLess(os.path.getsize(os.path.join(OPT, "calc.js")) + os.path.getsize(os.path.join(OPT, "iic.js")), 50_000)

    def test_answer_without_javascript(self):
        m = re.search(r'<output id="c-result">₹([\d,]+\.\d\d)</output>', self.html)
        self.assertIsNotNone(m)
        self.assertGreater(float(m.group(1).replace(",", "")), 100)

    def test_form_labels(self):
        for i in ("c-amount", "c-from", "c-to", "c-index"):
            self.assertIn(f'<label for="{i}">', self.html)

    def test_both_dates_offer_the_same_options_and_swap(self):
        sel = lambda i: re.search(r'<select id="%s">(.*?)</select>' % i, self.html, re.S).group(1)
        strip = lambda x: re.sub(r' selected', '', x)
        self.assertEqual(strip(sel("c-from")), strip(sel("c-to")))
        self.assertRegex(self.html, r'<button type="button" class="swap" id="c-swap" aria-label="Swap dates">')
        self.assertIn('<option value="2013" selected>2013</option>', sel("c-from"))

    def test_captions_are_short(self):
        self.assertIn('<p class="cap">Data: 2013 to 2025. Source: MoSPI.</p>', self.html)
        body = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[^>]*>.*?</\\1>", "", re.sub(r'<div class="proto".*?</div>', "", self.html, flags=re.S), flags=re.S))
        self.assertNotIn("fetched", body.split("Source and method")[0])

    def test_text_standard(self):
        self.assertEqual(banned_phrases(self.html), [])

    def test_no_negative_zero_rate(self):
        self.assertNotIn("-0.0%", self.html)


if __name__ == "__main__":
    unittest.main()
