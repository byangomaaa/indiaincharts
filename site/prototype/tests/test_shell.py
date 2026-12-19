import hashlib, os, subprocess, sys, unittest

OPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "options")
PROTO = os.path.dirname(OPT)
BEFORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "atlas-baseline.sha")

# gsdp_model reads the state name from argv[1] at import
sys.argv = ["x", "Maharashtra"]
sys.path[:0] = [OPT, PROTO]


class ShellTest(unittest.TestCase):
    def test_atlas_output_unchanged(self):
        subprocess.run([sys.executable, "a_atlas.py"], cwd=OPT, check=True, capture_output=True)
        want = dict(line.split()[::-1] for line in open(BEFORE))
        for name in ("a-atlas.html", "iic.js"):
            got = hashlib.sha256(open(os.path.join(OPT, name), "rb").read()).hexdigest()
            self.assertEqual(got, want[name], name)

    def test_atlas_size_and_table(self):
        import re
        html = open(os.path.join(OPT, "a-atlas.html"), encoding="utf-8").read()
        self.assertLess(len(html.encode()), 100_000)  # the hard limit; map labels took the page from 97.3 KB to about 98.8 KB
        t = re.search(r'<table id="data-table".*?</table>', html, re.S).group(0)
        self.assertEqual(len(re.findall(r'<th scope="col"', t)), 4)
        for row in re.findall(r'<tr><th scope="row">.*?</tr>', t):
            self.assertEqual(row.count("<td>"), 3)
        self.assertRegex(t, r'<td>[\d.]+<span class="rn"> [+\u2212][\d.]+%</span></td>')
        self.assertNotIn("Scroll sideways", html)

    def test_shell_module_exists(self):
        import atlas_shell  # noqa: F401
        self.assertTrue(callable(atlas_shell.page_shell))

    def test_crumbs_token_renders_one_nav(self):
        import atlas_shell, common
        html = atlas_shell.page_shell(meta=common.gdp_meta(), css="", banner="b", crumbs=[("Home", "#"), ("X", "#")],
                                      main_html="", hero_html="<div>%%CRUMBS%%</div>", toc=[])
        self.assertEqual(html.count('class="crumbs"'), 1)

    def test_crumbs_without_token_raises(self):
        import atlas_shell, common
        with self.assertRaises(ValueError):
            atlas_shell.page_shell(meta=common.gdp_meta(), css="", banner="b", crumbs=[("Home", "#")],
                                   main_html="", hero_html="<div></div>", toc=[])


class LegacyCallTest(unittest.TestCase):
    def test_head_default_meta(self):
        import common
        self.assertEqual(common.head("", None, "x{}", "#000"), common.head("", None, "x{}", "#000", meta=common.gdp_meta()))

    def test_tail_default_csv(self):
        import common
        self.assertEqual(common.tail(), common.tail(csv=common.csv_text))
        self.assertEqual(common.tail("iic.js"), common.tail("iic.js", csv=common.csv_text))


if __name__ == "__main__":
    unittest.main()
