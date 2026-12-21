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
        self.assertEqual(f["india_m"], 14.96)
        self.assertAlmostEqual(f["lead_over_india_m"], 33.76 / 14.96, places=9)
        self.assertNotIn("sample", self.m)

    def test_formats(self):
        self.assertEqual(self.g["fmt"](4622000), "₹46.22 lakh crore")
        self.assertEqual(self.p["fmt"](646183), "₹6,46,183")
        self.assertEqual(self.m["fmt"](33.76), "33.76%")

    def test_mpi_equals_csv_and_every_name_maps(self):
        import csv
        rows = list(csv.DictReader(open(rm.MPI_CSV, newline="")))
        self.assertEqual(len(rows), 37)
        units = [r for r in rows if r["state_as_printed"] != "India"]
        self.assertEqual(len(units), 36)
        for r in units:
            name = rm.MPI_NAMES.get(r["state_as_printed"], r["state_as_printed"])
            self.assertIn(name, rm.ALL_UNITS, r["state_as_printed"])
            self.assertEqual(self.m["values"][name], float(r["h_2019_21"]))
        self.assertEqual(set(self.m["values"]), set(rm.ALL_UNITS))
        self.assertEqual(self.m["all_india"], 14.96)
        self.assertEqual(len(self.m["ranked"]), 36)

    def test_unmatched_mpi_name_fails_loudly(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
            fh.write("state_as_printed,h_2019_21\nAtlantis,1.0\nIndia,2.0\n")
        with self.assertRaises(ValueError):
            rm.load_mpi(fh.name)


if __name__ == "__main__":
    unittest.main()
