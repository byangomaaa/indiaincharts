"""Summary number-match test (CLAUDE.md 6.3): every number in the answer sentence and the summary of the GDP page and the
two ranking pages must equal a number formatted from the model data. A summary number that is edited, or a fact that
changes without the text following, fails here."""
import html
import os
import re
import sys
import unittest

OPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "options")
PROTO = os.path.dirname(OPT)
sys.argv = ["x", "Maharashtra"]  # gsdp_model reads the state from argv[1] at import
sys.path[:0] = [OPT, PROTO]

TOKEN = re.compile(r"\d{4}-\d{2}|\d+(?:st|nd|rd|th)\b|\d+(?:,\d+)*(?:\.\d+)?")  # years 2024-25, ordinals, Indian-grouped numbers and decimals


def section_text(page, pattern):
    m = re.search(pattern, page, re.S)
    assert m, pattern
    return html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))


def page_numbers(page):
    """Numbers (sign, %, x and rupee marks dropped) in the .answer paragraph and the summary section."""
    text = section_text(page, r'<p class="answer">(.*?)</p>') + " " + section_text(page, r'<section[^>]*class="summary"[^>]*>(.*?)</section>')
    return TOKEN.findall(text)


def unmatched(page, allowed):
    return sorted({n for n in page_numbers(page) if n not in allowed})


def _gdp_allowed():
    import gsdp_model as g
    cr = lambda v: f"{v / 1e5:.2f}"
    runner = g.gsdp_rank[1] if g.my_rank == 1 else g.gsdp_rank[0]
    ok = {g.latest, g.prev, g.first, g.rank_year, "2011-12", *g.contractions,
          cr(g.gsdp_cur[g.latest]), cr(runner[0]),
          f"{g.growth_real[g.latest]:.1f}", f"{g.growth_real[g.prev]:.1f}",
          f"{g.nominal_multiple:.1f}", f"{g.real_multiple:.2f}", f"{g.real_cagr:.1f}",
          f"{g.gsdp_cur[g.rank_year] / runner[0]:.2f}", g.indian(g.pc_cur[g.latest]),
          g.ordinal(g.my_rank), g.ordinal(g.my_pc_rank), str(g.n_rank), str(len(g.ALL_UNITS)), str(g.latest_reporting)}
    ok |= {f"{abs(g.growth_real[y]):.1f}" for y in g.contractions}
    return ok


def _rank_allowed(kind):
    import rank_model as rm
    from gsdp_model import ordinal
    g, p, m = rm.gsdp_measure(), rm.pc_measure(), rm.mpi_measure()
    ok = {g["year"], p["year"], m["year"], "2011-12", str(len(rm.ALL_UNITS))}
    if kind == "richest":
        f = rm.richest_facts(g, p)
        ok |= {g["fmt_n"](v) for _, v in f["top3_g"]} | {p["fmt_n"](v) for _, v in f["top3_p"]} | {p["fmt_n"](p["ranked"][-1][0])}
        ok |= {f"{f['ratio_top_bottom_p']:.1f}", ordinal(f["up_rank_g"]), ordinal(f["up_rank_p"]), str(f["n_ranked_g"]), str(f["n_ranked_p"])}
    else:
        f = rm.poorest_facts(p, m)
        ok |= {p["fmt_n"](v) for _, v in f["low3_p"]} | {m["fmt_n"](v) for _, v in f["high3_m"]} | {p["fmt_n"](p["ranked"][0][0])}
        ok |= {f"{p['ranked'][0][0] / f['low3_p'][0][1]:.1f}", str(f["n_ranked_p"]), str(f["n_ranked_m"])}
        ok |= {f"{f['india_m']:.2f}", f"{f['lead_over_india_m']:.1f}"}
    return ok


def _pages():
    import a_atlas
    import r_rank
    return {"a-atlas": (a_atlas.page(), _gdp_allowed()),
            "richest": (r_rank.build("richest"), _rank_allowed("richest")),
            "poorest": (r_rank.build("poorest"), _rank_allowed("poorest"))}


class NumberMatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = _pages()

    def test_every_summary_number_comes_from_the_model(self):
        for name, (page, allowed) in self.pages.items():
            with self.subTest(page=name):
                self.assertGreaterEqual(len(page_numbers(page)), 8, "the extractor found too few numbers")
                self.assertEqual(unmatched(page, allowed), [])

    def test_a_changed_number_is_caught(self):
        for name, (page, allowed) in self.pages.items():
            with self.subTest(page=name):
                nums = page_numbers(page)
                target = next(n for n in nums if "." in n)  # a decimal such as 46.22 or 7.9
                bad = target[:-1] + str((int(target[-1]) + 1) % 10)
                self.assertNotIn(bad, allowed)
                tampered = re.sub(r"(?s)(<section[^>]*class=\"summary\".*?)" + re.escape(target), lambda m: m.group(1) + bad, page, count=1)
                self.assertNotEqual(tampered, page)
                self.assertEqual(unmatched(tampered, allowed), [bad])

    def test_answer_numbers_are_in_the_summary_set_too(self):
        for name, (page, _) in self.pages.items():
            with self.subTest(page=name):
                self.assertTrue(TOKEN.findall(section_text(page, r'<p class="answer">(.*?)</p>')))


if __name__ == "__main__":
    unittest.main()
