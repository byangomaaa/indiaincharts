# site/prototype/tests/test_cpi_model.py
import json, os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import cpi_model as cm

CASES = json.load(open(os.path.join(HERE, "cpi_cases.json")))


def fixture():
    return cm.from_months(CASES["series"])


class CpiModel(unittest.TestCase):
    def test_ok_cases(self):
        s = fixture()
        for c in CASES["ok"]:
            r = cm.convert(s, c["amount"], c["from"], c["to"])
            self.assertAlmostEqual(r["value"], c["value"], places=2, msg=c)
            if "annual_rate" in c:
                self.assertAlmostEqual(r["annual_rate"], c["annual_rate"], places=1)

    def test_error_cases(self):
        s = fixture()
        for c in CASES["err"]:
            with self.assertRaises(ValueError) as cx:
                cm.convert(s, c["amount"], c["from"], c["to"])
            self.assertEqual(str(cx.exception), c["msg"])

    def test_reverse_is_the_inverse_and_rate_keeps_its_sign(self):
        s = cm.from_months({f"{y}-{m:02d}": v for y, v in ((2013, 100.0), (2014, 90.0), (2015, 81.0)) for m in range(1, 13)})
        fwd, rev = cm.convert(s, 100, "2013", "2015"), cm.convert(s, 100, "2015", "2013")
        self.assertEqual((fwd["value"], fwd["annual_rate"], fwd["reverse"]), (81.0, -10.0, False))
        self.assertEqual((rev["value"], rev["annual_rate"], rev["reverse"]), (123.46, -10.0, True))
        self.assertAlmostEqual(fwd["ratio"] * rev["ratio"], 1.0)

    def test_round_rows(self):   # guards the fixture that calc.js _round must match
        for x, d, expected in CASES["round"]:
            self.assertEqual(round(x, d), expected, msg=(x, d))

    def test_live_data_matches_published_values(self):
        s = cm.load()
        self.assertEqual(s["months"]["2013-01"], 104.6)   # MoSPI CPI Combined General, Jan 2013 (2012=100)
        self.assertEqual(s["months"]["2025-12"], 198.0)   # Dec 2025, as returned by the API on 17 Dec 2026
        self.assertAlmostEqual(s["years"][2013], 1320.4 / 12, places=4)


if __name__ == "__main__":
    unittest.main()
