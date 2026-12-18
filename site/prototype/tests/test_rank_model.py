# site/prototype/tests/test_rank_model.py
import os, sys, unittest
sys.argv = ["x", "Maharashtra"]
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rank_model as rm


class RankModel(unittest.TestCase):
    def setUp(self):
        self.g, self.p, self.m = rm.gsdp_measure(), rm.pc_measure(), rm.mpi_measure()

    def test_leaders_2024_25(self):
        f = rm.richest_facts(self.g, self.p)
        self.assertEqual(self.g["year"], "2024-25")
        self.assertEqual(f["lead_g"][0], "Maharashtra")
        self.assertEqual(f["lead_p"][0], "Sikkim")
        self.assertEqual(f["lead_p"][1], 646183)

    def test_ratio_and_ranks(self):
        f = rm.richest_facts(self.g, self.p)
        self.assertAlmostEqual(f["ratio_top_bottom_p"], 646183 / 69211, places=6)
        self.assertEqual(f["up_rank_g"], 3)
        self.assertEqual(f["n_ranked_g"], 30)

    def test_missing_never_ranked(self):
        f = rm.richest_facts(self.g, self.p)
        for name in ("Nagaland", "Ladakh", "Lakshadweep", "Assam", "Haryana"):
            self.assertIn(name, f["missing"])
            self.assertNotIn(name, [s for _, s in self.g["ranked"]])

    def test_poorest(self):
        f = rm.poorest_facts(self.p, self.m)
        self.assertEqual(f["low_p"][0], "Bihar")
        self.assertEqual(f["high_m"][0], "Bihar")
        self.assertTrue(self.m["sample"])

    def test_formats(self):
        self.assertEqual(self.g["fmt"](4622000), "₹46.22 lakh crore")
        self.assertEqual(self.p["fmt"](646183), "₹6,46,183")
        self.assertEqual(self.m["fmt"](33.76), "33.76%")


if __name__ == "__main__":
    unittest.main()
