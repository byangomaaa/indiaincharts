# Wave 1 page designs (ranking page, calculator, text standard) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build working prototypes of the ranking page (richest and poorest state) and the inflation calculator in the Atlas style, rewrite the GDP page's text to the professional standard, update `docs/design-system.md`, and put the four pages in the review artifact.

**Architecture:** Extend the existing Python prototype generator in `site/prototype/options/`. First pull the shared page shell (banner, header, rail, footer, head tags, script tail) out of `a_atlas.py` so three page builders can use it, then add one small model module per page type (ranking facts, CPI conversion) with stdlib `unittest` tests, and one builder per page. The calculator's arithmetic exists twice (Python for the no-JavaScript answer, JavaScript for live updates); a shared fixture of cases keeps them identical.

**Tech Stack:** Python 3 standard library only (no installs); `unittest`; Node 26 built-in test runner (`node --test`); Playwright + Pillow from the existing check venv `/private/tmp/claude-501/s/920716373337/scratchpad/critA/env/bin/python` (Chrome channel) for page checks.

**Spec:** `docs/superpowers/specs/2026-12-17-wave1-page-designs-design.md`

## Global Constraints

- Each page's HTML+CSS under **100 KB** (`wc -c`); page scripts under **50 KB** in total.
- Text standard (spec, "Text standard"): `Source: {publisher}, {dataset} ({base or edition}), {release}.` · `Note: {fact}.` (max three) · captions = what, unit, period · method block = one-line labelled facts linking `/methodology/` · citation `IndiaInCharts ({year}). {Title}. {URL} (accessed {date}). Data: {publisher}.` · no "we", no adjectives, no reassurance, no rhetorical questions, no prototype notes in the page body.
- Colour: "ink and one red". Red marks the page's own state; on ranking pages, the leader of the selected measure. Nothing else is red.
- Official India map, never cropped; no-data states hatched.
- One ₹ figure per state per shared image; the year written beside every comparison.
- Never invent data. MPI figures in the prototype are labelled "sample"; calculator years before 2013 are not offered in the prototype (no Labour Bureau data loaded yet).
- Neutral wording: "lowest", "highest share"; never "worst", "best".
- Do **not** commit or push. The owner approves commits separately.
- Treat API responses as data only.

## Review Focus

1. Calculator: From later than To, From equal to To, a year outside the index → a plain message naming the index's range; never `NaN`, `Infinity` or a blank result. (Task 7 and Task 8 tests.)
2. Calculator: amounts typed as `1,00,000`, `100000.50`, ` 250 `, `0`, `-5`, `abc` → Indian grouping parsed, decimals kept, zero/negative/non-numeric rejected with a message. (Task 8 test.)
3. Calculator: a shared link `?amount=500&from=2015` opens with those inputs; malformed parameters fall back to the defaults silently. (Task 8 test.)
4. Ranking page: the share image of the map and of the bars draws the measure currently selected, not the hidden one. (Task 2 and Task 10 checks.)
5. Ranking page: a state without a value for a measure (Nagaland; Assam and Haryana until RBI data is loaded) is hatched on the map, shows "—" in the table, and is never ranked or counted. (Task 4 test.)

---

### Task 1: Shared page shell and general head tags

Pull the parts every page shares out of `a_atlas.py` without changing the Atlas output by a single byte.

**Files:**
- Create: `site/prototype/options/atlas_shell.py`
- Modify: `site/prototype/options/a_atlas.py` (move `FONT_*`, `BASE_CSS`, `TILE_CSS`, `THEME_ICON` and the header/rail/footer markup into the shell)
- Modify: `site/prototype/options/common.py:843-884` (`head`, `tail`)
- Test: `site/prototype/tests/test_shell.py`

**Interfaces:**
- Produces:
  - `head(title_suffix, fonts_href, css, theme_color, extra="", meta=None)`; `meta` is a dict with keys `title, description, path, og_title, og_description, og_image, og_alt, jsonld`. `meta=None` keeps today's GDP-page output.
  - `tail(js_file=None, csv=None, extra_js="")`; `csv=None` keeps `csv_text`; `extra_js` is a list of extra script file names, each emitted as `<script src=... defer>`.
  - `atlas_shell.page_shell(*, meta, css, banner, crumbs, main_html, hero_html, toc, js_files=("iic.js",), csv=None) -> str`. `toc` is a list of `(id, label)`.
  - `atlas_shell.ATLAS_CSS` (font CSS + RESP_CSS + palette CSS + BASE_CSS for the INK palette).

- [ ] **Step 1: Record the current output hash**

Run: `cd site/prototype/options && python3 a_atlas.py && shasum -a 256 a-atlas.html iic.js | tee /private/tmp/claude-501/s/920716373337/scratchpad/atlas-before.sha`
Expected: two hashes printed.

- [ ] **Step 2: Write the failing regression test**

```python
# site/prototype/tests/test_shell.py
import hashlib, os, subprocess, sys, unittest

OPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "options")
BEFORE = "/private/tmp/claude-501/s/920716373337/scratchpad/atlas-before.sha"


class ShellTest(unittest.TestCase):
    def test_atlas_output_unchanged(self):
        subprocess.run([sys.executable, "a_atlas.py"], cwd=OPT, check=True, capture_output=True)
        want = dict(line.split()[::-1] for line in open(BEFORE))
        for name in ("a-atlas.html", "iic.js"):
            got = hashlib.sha256(open(os.path.join(OPT, name), "rb").read()).hexdigest()
            self.assertEqual(got, want[name], name)

    def test_shell_module_exists(self):
        sys.path.insert(0, OPT)
        import atlas_shell  # noqa: F401
        self.assertTrue(callable(atlas_shell.page_shell))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 3: Run it to see it fail**

Run: `cd site/prototype && python3 -m unittest tests.test_shell -v`
Expected: `test_shell_module_exists` fails with `ModuleNotFoundError: No module named 'atlas_shell'`; `test_atlas_output_unchanged` passes.

- [ ] **Step 4: Implement**

1. In `common.py`, give `head` the `meta` parameter. When `meta` is given, use its values for `<title>`, description, canonical, og tags and JSON-LD; when `None`, build the dict from today's GDP values so the output is unchanged:

```python
def gdp_meta():
    t = f"GDP of {STATE} {latest}: ₹{facts['gsdp_latest_lc']} lakh crore"
    return dict(title=t, description=f"{STATE} GDP (GSDP) is ₹{facts['gsdp_latest_lc']} lakh crore in {latest}. Trend since {first}, real growth, rank among states and income per person, from MoSPI data.",
                path=URL_PATH, og_title=t, og_description=f"{STATE} GSDP, trend since {first}, rank among states and income per person. Data: MoSPI.",
                og_image=OG_IMAGE, og_alt=f"GDP of {STATE} {latest}: ₹{facts['gsdp_latest_lc']} lakh crore at current prices", jsonld=jsonld)
```

   `head` escapes every `meta` string with `e()` exactly as today, and appends `title_suffix` to the `<title>` only.
2. Give `tail` the `csv` and `extra_js` parameters (`csv=None` → `csv_text`).
3. Create `atlas_shell.py`: move `FONT_FILE`, `FONT_CSS`, `FONT_PRELOAD`, `TILE_CSS`, `BASE_CSS`, `THEME_ICON` from `a_atlas.py`, and write `page_shell` returning `head(...)` + banner + header + `<div class="page">{hero_html}<main class="main">{main_html}</main><aside class="rail">…{toc}…{ad_slot("side")}</aside>{ad_slot("anchor")}</div>` + footer + `icon_sprite() + share_template() + tail(...)`, using the exact markup strings now in `a_atlas.page()`.
4. Rewrite `a_atlas.page()` to call `page_shell` with its existing pieces.

- [ ] **Step 5: Run the tests**

Run: `cd site/prototype && python3 -m unittest tests.test_shell -v`
Expected: both tests PASS (Atlas bytes identical).

---

### Task 2: Pictures draw from their own frame; per-picture source line

The image maker in `COMMON_JS` reads the first `.hbars`, `#data-table` and `.mlegend` in the document. A page with two bar lists (one hidden by the measure switch) or a calculator table needs each picture to draw from its own frame and to use its own source line.

**Files:**
- Modify: `site/prototype/options/common.py` (`share_bar`, `drawBars`, `drawTable`, `drawLegend`, `drawImage` in `COMMON_JS`)
- Test: `site/prototype/checks/check_pages.py` (created here, extended in Task 10)

**Interfaces:**
- Consumes: Task 1.
- Produces: `share_bar(..., source="")`, where `source` sets `data-source` and replaces the default credit on the image. The JS reads `sb.dataset.source || DEFAULT_SOURCE`. `drawBars(ctx, P, box, u, shot)`, `drawTable(ctx, P, box, u, shot)` and `drawLegend(ctx, P, box, u, shot)` read only inside `shot` and skip any element hidden with `hidden` or `display:none`.

- [ ] **Step 1: Create the check script (copy of the session check, parameterised by page)**

Copy `/private/tmp/claude-501/s/920716373337/scratchpad/scripts/check3.py` to `site/prototype/checks/check_pages.py`. Change its arguments to `check_pages.py <base_url> <out_dir> <page> [<page>…]`, run every block per page, and key results as `{page}:{viewport}-{theme}`. Keep the Maharashtra-only assertions (red state above the anchor ad) behind `if page == "a-atlas.html"`.

- [ ] **Step 2: Run it on the Atlas page as the baseline**

Run: `cd site/prototype/options && python3 -m http.server 8765 --bind 127.0.0.1` (background), then `/private/tmp/claude-501/s/920716373337/scratchpad/critA/env/bin/python -I ../checks/check_pages.py http://127.0.0.1:8765 /private/tmp/claude-501/s/920716373337/scratchpad/shots5 a-atlas.html`
Expected: `images_ok 15/15`, `errors` only the favicon 404.

- [ ] **Step 3: Implement the scoping**

In `drawImage` pass `shot` to the three functions. Replace `document.querySelectorAll(".hbars li")` with `[].filter.call(shot.querySelectorAll(".hbars"), visible)[0].querySelectorAll("li")`, where `visible = function (el) { return el.offsetParent !== null; }`. Do the same for `.mlegend` and the table (`shot.querySelector("table")`). Replace the hard-coded credit with `(sb.dataset.source || "Source: MoSPI (eSankhyiki), state GSDP, 2011-12 base.")`. Add `source=""` to `share_bar`, emitting `data-source` when set.

- [ ] **Step 4: Re-run the check**

Run the Step 2 command again.
Expected: `images_ok 15/15`; Atlas images unchanged when looked at (compare `desk-rank-1080x1350.png` before and after).

---

### Task 3: Text standard helpers, applied to the GDP page

**Files:**
- Create: `site/prototype/options/textstd.py`
- Modify: `site/prototype/options/a_atlas.py` (sections "Figures you may see", method, citation, captions), `site/prototype/options/common.py` (`why_differ_items`, `method_rows`, `budget_note` wording), `site/prototype/gsdp_model.py:134` (`credit`)
- Test: `site/prototype/tests/test_textstd.py`

**Interfaces:**
- Produces:
  - `source_line(publisher, dataset, edition, release) -> str` → `"Source: {publisher}, {dataset} ({edition}), {release}."` (`release` may be `""`, which drops the comma and release).
  - `notes_html(notes: list[str]) -> str` → `<ul class="notes"><li>Note: …</li></ul>`; raises `ValueError` for more than 3 notes or a note not ending in a full stop.
  - `method_html(rows: list[tuple[str, str]]) -> str` → `<dl class="method">…</dl><p class="mlink"><a href="/methodology/">Methodology</a></p>`.
  - `citation(title, path, year, accessed, data_publisher) -> str` → `"IndiaInCharts ({year}). {title}. https://indiaincharts.com{path} (accessed {accessed}). Data: {data_publisher}."`
  - `banned_phrases(text) -> list[str]`: the banned phrases found in a page's visible text. The list is `[" we ", " our ", "you may see", "don't worry", "simply", "just ", "amazing", "?"]`, where `?` counts only outside `<summary>` and form labels. Used by the checks.

- [ ] **Step 1: Write the failing tests**

```python
# site/prototype/tests/test_textstd.py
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


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run them to see them fail**

Run: `cd site/prototype && python3 -m unittest tests.test_textstd -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'textstd'`.

- [ ] **Step 3: Implement `textstd.py`**

```python
"""Text standard for captions, sources, notes, method and citations (spec 2026-12-17)."""
import html
import re

BANNED = [" we ", " our ", "you may see", "don't worry", "simply", "just ", "amazing"]


def source_line(publisher, dataset, edition, release):
    tail = f", {release}" if release else ""
    return f"Source: {publisher}, {dataset} ({edition}){tail}."


def notes_html(notes):
    if len(notes) > 3:
        raise ValueError("at most three notes")
    for n in notes:
        if not n.endswith("."):
            raise ValueError(f"note must end with a full stop: {n!r}")
    return '<ul class="notes">' + "".join(f"<li>Note: {html.escape(n)}</li>" for n in notes) + "</ul>"


def method_html(rows):
    dl = "".join(f"<dt>{html.escape(a)}</dt><dd>{html.escape(b)}</dd>" for a, b in rows)
    return f'<dl class="method">{dl}</dl><p class="mlink"><a href="/methodology/">Methodology</a></p>'


def citation(title, path, year, accessed, data_publisher):
    return f"IndiaInCharts ({year}). {title}. https://indiaincharts.com{path} (accessed {accessed}). Data: {data_publisher}."


def banned_phrases(page_html):
    text = re.sub(r"<(script|style|summary|label)[^>]*>.*?</\1>", " ", page_html, flags=re.S)
    text = " " + html.unescape(re.sub(r"<[^>]+>", " ", text)).lower() + " "
    found = [p for p in BANNED if p in text]
    if "?" in text:
        found.append("?")
    return found
```

- [ ] **Step 4: Run the tests**

Run: `cd site/prototype && python3 -m unittest tests.test_textstd -v`
Expected: 5 tests PASS.

- [ ] **Step 5: Apply the standard to the GDP page**

In `a_atlas.py`:
- Replace the "Figures you may see" section with a `notes_html([...])` list under the table. Notes:
  - "Figures for 2025-26 are advance estimates for 15 states."
  - "Older releases and US-dollar conversions give different values."
  - The budget line, if present, as a one-line labelled entry: `Budget estimate 2026-27: ₹54.09 lakh crore (Government of Maharashtra; not ranked).`
- Remove the "differ" entry from `toc`.
- Replace `method_rows` text with one-line facts: Coverage, Base year, Prices, Revisions, Gaps. Use `method_html`.
- Replace the source paragraph with `source_line("MoSPI", "National Accounts Statistics, state series", "2011-12 base", f"fetched {FETCHED}")` + " Chart: IndiaInCharts, CC BY 4.0."
- Replace the citation with `citation(...)` and keep the copy button. Rename the box heading to "Cite".
- Captions: every `figcaption` and lede states what, unit, period only.

The budget figure stays marked as not yet checked against the state's PDF, in the **banner** only.

- [ ] **Step 6: Check the page text**

Run: `cd site/prototype/options && python3 a_atlas.py && python3 -c "import sys; sys.path.insert(0,'.'); from textstd import banned_phrases; print(banned_phrases(open('a-atlas.html').read()))"`
Expected: `[]`, and the page under 100 KB (`wc -c a-atlas.html`).

- [ ] **Step 7: Refresh the regression hash**

The GDP page has now changed on purpose. Look at it at phone and desktop sizes, then re-record: `cd site/prototype/options && shasum -a 256 a-atlas.html iic.js > /private/tmp/claude-501/s/920716373337/scratchpad/atlas-before.sha`. From here `tests.test_shell` guards the Atlas page against unintended changes.

---

### Task 4: Ranking facts for two measures

**Files:**
- Create: `site/prototype/rank_model.py`
- Test: `site/prototype/tests/test_rank_model.py`

**Interfaces:**
- Consumes: `gsdp_model.D`, `num`, `lakh_crore`, `indian`, `ordinal`, `complete_year`, `TILES` (36 state/UT names from `options/common.py`; import the list, not the module, to avoid STATE side effects; if it cannot be imported, copy the 36 names into `rank_model.ALL_UNITS`).
- Produces:
  - `Measure` dict: `{"key": "g"|"p"|"m", "label": str, "unit": str, "year": str, "values": {state: float}, "ranked": [(value, state)], "fmt": callable, "higher_is_more": bool}`.
  - `gsdp_measure()`, `pc_measure()`, `mpi_measure()`. MPI is a sample, `year="2019-21"`, flagged with `sample=True`.
  - `richest_facts(g, p) -> dict` with keys `lead_g, lead_p, top3_g, top3_p, up_rank_g, up_rank_p, ratio_top_bottom_p, n_ranked_g, n_ranked_p, missing` (the 36 units minus those with a value, sorted).
  - `poorest_facts(p, m) -> dict` with keys `low_p, low3_p, high_m, high3_m, n_ranked_p, n_ranked_m, missing_p`.

- [ ] **Step 1: Write the failing tests**

```python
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
```

- [ ] **Step 2: Run them to see them fail**

Run: `cd site/prototype && python3 -m unittest tests.test_rank_model -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'rank_model'`.

- [ ] **Step 3: Implement `rank_model.py`**

```python
"""Ranking facts for the 'richest state' and 'poorest state' pages (spec 2026-12-17).
Every value comes from MoSPI NAS (gsdp_model.D), except MPI, which is a labelled sample until
the owner downloads NITI Aayog's report (docs/licences/niti-aayog.md)."""
from gsdp_model import D, num, lakh_crore, indian, complete_year

ALL_UNITS = [  # 28 states + 8 UTs, MoSPI spellings where MoSPI reports
    "Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh",
    "Dadra & Nagar Haveli and Daman & Diu", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu & Kashmir",
    "Jharkhand", "Karnataka", "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal"]

# SAMPLE ONLY: NITI Aayog National MPI 2023 headcount ratios (NFHS-5, 2019-21), as recalled; to be replaced by
# figures read from the report (pipeline/manual/niti/) before any page is published.
MPI_SAMPLE = {"Bihar": 33.76, "Jharkhand": 28.81, "Meghalaya": 27.79, "Uttar Pradesh": 22.93, "Madhya Pradesh": 20.63}


def _measure(key, code, label, unit, fmt, year=None):
    year = year or complete_year(code)
    vals = {r["state"]: num(r["current_price"]) for r in D[code] if r["year"] == year and num(r["current_price"])}
    return dict(key=key, label=label, unit=unit, year=year, values=vals, sample=False, fmt=fmt,
                ranked=sorted(((v, s) for s, v in vals.items()), reverse=True))


def gsdp_measure():
    return _measure("g", "23", "Total GDP", "₹ lakh crore", lambda v: f"₹{lakh_crore(v)} lakh crore")


def pc_measure():
    return _measure("p", "25", "Income per person", "₹", lambda v: f"₹{indian(v)}")


def mpi_measure():
    return dict(key="m", label="Share of people in multidimensional poverty", unit="%", year="2019-21", sample=True,
                values=dict(MPI_SAMPLE), fmt=lambda v: f"{v:.2f}%",
                ranked=sorted(((v, s) for s, v in MPI_SAMPLE.items()), reverse=True))


def _missing(*measures):
    have = set().union(*(m["values"] for m in measures))
    return sorted(u for u in ALL_UNITS if u not in have)


def richest_facts(g, p):
    rg, rp = [s for _, s in g["ranked"]], [s for _, s in p["ranked"]]
    return dict(lead_g=(g["ranked"][0][1], g["ranked"][0][0]), lead_p=(p["ranked"][0][1], p["ranked"][0][0]),
                top3_g=[(s, v) for v, s in g["ranked"][:3]], top3_p=[(s, v) for v, s in p["ranked"][:3]],
                up_rank_g=rg.index("Uttar Pradesh") + 1, up_rank_p=rp.index("Uttar Pradesh") + 1,
                ratio_top_bottom_p=p["ranked"][0][0] / p["ranked"][-1][0],
                n_ranked_g=len(rg), n_ranked_p=len(rp), missing=_missing(g, p))


def poorest_facts(p, m):
    low = p["ranked"][::-1]
    return dict(low_p=(low[0][1], low[0][0]), low3_p=[(s, v) for v, s in low[:3]],
                high_m=(m["ranked"][0][1], m["ranked"][0][0]), high3_m=[(s, v) for v, s in m["ranked"][:3]],
                n_ranked_p=len(low), n_ranked_m=len(m["ranked"]), missing_p=_missing(p))
```

If `indian()` in `gsdp_model` formats differently from `6,46,183`, keep the test and fix the format in `pc_measure`.

- [ ] **Step 4: Run the tests**

Run: `cd site/prototype && python3 -m unittest tests.test_rank_model -v`
Expected: 5 tests PASS.

---

### Task 5: Two-measure map and bar lists

**Files:**
- Modify: `site/prototype/options/common.py` (`india_map`, `map_legend`, `html_bars`; add `measure_map`, `measure_legend`, `rank_bars`)
- Test: `site/prototype/tests/test_measure_map.py`

**Interfaces:**
- Consumes: Task 4 `Measure` dicts.
- Produces:
  - `measure_map(measures: list[Measure], aria: str) -> str`: one `<svg class="indiamap mm">`. Each state `<g>` has the classes `st`, `{key}{bin}` per measure (bin 0–4 from the quintiles, as in `india_map`), `{key}nd` when it has no value, and `lead-{key}` for each measure's leader. Its `<title>` lists every measure's value or "no figure". Same hatch, disputed areas and small-unit markers as `india_map`.
  - `measure_css(measures) -> str`: CSS that colours the map and shows the matching bars and legend for the checked switch, using `:has()`: `.rk:has(#m-{key}:checked) .mm .{key}{n} path{fill:var(--t{n})}`, `… .{key}nd path{fill:url(#nd-hatch)}`, `… .lead-{key} path{fill:var(--hl)}`, `.rk:has(#m-{key}:checked) [data-m]:not([data-m="{key}"]){display:none}`.
  - `measure_legend(m) -> str`: `<div class="mlegend" data-m="{key}">`, ranges formatted with `m["fmt"]`.
  - `rank_bars(m, top=10, mark=None, all_rows=False) -> str`: `<ol class="hbars" data-m="{key}">`; `class=mine` on the leader (or on `mark`); each `title` gives value, rank and year.
  - `india_map()` and `html_bars()` keep their current output (the Atlas page).

- [ ] **Step 1: Write the failing tests**

```python
# site/prototype/tests/test_measure_map.py
import os, re, sys, unittest
sys.argv = ["x", "Maharashtra"]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "options")]
import rank_model as rm
from common import measure_map, measure_css, rank_bars, has_real_map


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

    def test_no_data_states(self):
        self.assertRegex(self.svg, r'<g class="st [^"]*gnd[^"]*"><title>Nagaland')

    def test_css_switch(self):
        css = measure_css([self.g, self.p])
        self.assertIn(".rk:has(#m-p:checked) .mm .lead-p path{fill:var(--hl)}", css)

    def test_unit_names_match_map(self):
        from common import TILES
        self.assertEqual(set(rm.ALL_UNITS), set(TILES))

    def test_bars(self):
        html = rank_bars(self.p, top=10)
        self.assertEqual(html.count("<li"), 10)
        self.assertIn('data-m="p"', html)
        self.assertIn("class=mine", html.split("</li>")[0])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run them to see them fail**

Run: `cd site/prototype && python3 -m unittest tests.test_measure_map -v`
Expected: FAIL with `ImportError: cannot import name 'measure_map'`.

- [ ] **Step 3: Implement**

Factor the boundary loading out of `india_map` into `_map_units()`, returning `(units, disputed, W, H)` with the same alias and fail-loudly checks, and reuse it in both `india_map` and `measure_map`. Draw states in the same order (largest first), with the same `hatch` defs and markers for units under `marker_below_px2`. Keep `fill` out of inline styles in `measure_map`, so the CSS switch controls colour. Write `measure_css`, `measure_legend` and `rank_bars` to the interfaces above. `rank_bars` reuses the `html_bars` markup with `m["fmt"]`.

- [ ] **Step 4: Run the tests, plus the Atlas regression**

Run: `cd site/prototype && python3 -m unittest tests.test_measure_map tests.test_shell -v`
Expected: all PASS (Atlas bytes identical to the hash recorded at the end of Task 3).

---

### Task 6: Ranking page builder (richest and poorest)

**Files:**
- Create: `site/prototype/options/r_rank.py`
- Modify: `site/prototype/options/common.py` (`drawImage` in `COMMON_JS`: picks the title of the checked measure)
- Output: `site/prototype/options/richest-state.html`, `site/prototype/options/poorest-state.html`
- Test: `site/prototype/tests/test_rank_pages.py`

**Interfaces:**
- Consumes: `atlas_shell.page_shell`, `ATLAS_CSS`; `measure_map`, `measure_css`, `measure_legend`, `rank_bars`; `share_bar(..., source=)`; `textstd.*`; `rank_model.*`.
- Produces: `build(kind: "richest"|"poorest") -> str` (HTML) and `__main__`, which writes both files and prints their sizes.

Page order and copy follow the spec ("Page 1: ranking page"). Exact strings:

- Richest `meta.title`: `Richest state in India {year}: by GDP and by income per person`; path `/economy/richest-state/`.
- Richest answer: `{lead_g} has the largest economy ({g.fmt}) and {lead_p} the highest income per person ({p.fmt}), {year}.` followed by `source_line("MoSPI", "National Accounts Statistics, state series", "2011-12 base", f"fetched {FETCHED}")`.
- Poorest `meta.title`: `Poorest state in India: lowest income per person and highest poverty share`; path `/economy/poorest-state/`.
- Poorest answer: `{low_p} has the lowest income per person ({p.fmt}, {p.year}) and the highest share of people in multidimensional poverty ({m.fmt}, {m.year}).` followed by two source lines (MoSPI; `source_line("NITI Aayog", "National Multidimensional Poverty Index", "2023", "")`).
- Switch: `<fieldset class="mswitch"><legend>Measure</legend><input type="radio" name="m" id="m-g" checked><label for="m-g">Total GDP</label><input type="radio" name="m" id="m-p"><label for="m-p">Income per person</label></fieldset>` (poorest: `m-p` checked first, then `m-m` labelled "Poverty share (MPI)"). The whole `<main>` carries `class="rk"`.
- Map `share_bar("map", …, link_path="/economy/richest-state/", source=…)`; bars `share_bar("rank", …)`; table `share_bar("table", …, extras=("csv","csvdl"))`. The share title for map and bars is computed from the checked measure in JS: add `data-title-g` and `data-title-p` (`-m`) attributes and, in `drawImage`, read `sb.dataset["title" + checkedKey.toUpperCase()] || sb.dataset.title`, where `checkedKey` comes from `document.querySelector('input[name=m]:checked').id.slice(2)`.
- Table columns: State · GSDP (₹ lakh crore) · Rank · Income per person (₹) · Rank · Latest year. Rows are `<tr><th scope="row">{state}</th><td>…</td>…</tr>` for all 36 units. A missing value shows `—` and has no rank. Sort and CSV come from the existing script; CSV is the table's own rows (pass `csv=` to `page_shell`).
- Notes: richest: `["Ranks use 2024-25, the latest year with figures for every reporting state.", "Assam and Haryana: figures from the RBI Handbook are not yet loaded in this prototype.", "No figure is published for Nagaland, Ladakh, Lakshadweep, and Dadra & Nagar Haveli and Daman & Diu."]`. Poorest: the first note plus `"MPI figures shown are a sample pending the NITI Aayog report."`, which also appears in the banner.
- Summary: three to five sentences, each built from `richest_facts` / `poorest_facts` values only (Uttar Pradesh's two ranks; the per capita ratio top/bottom to one decimal; the number of ranked states; the top three of each measure).
- Method block rows: Coverage, Ranking year, Prices, Gaps, Sources.
- Prototype banner: `Prototype for review: ranking page ({kind}). MoSPI data fetched {FETCHED}. MPI figures are a sample. All-India per capita figure not shown (not available through the MoSPI API). Pages: <a href="index.html">GDP of Maharashtra</a> · <a href="richest-state.html">Richest state</a> · <a href="poorest-state.html">Poorest state</a> · <a href="inflation-calculator.html">Inflation calculator</a>`.

- [ ] **Step 1: Write the failing tests**

```python
# site/prototype/tests/test_rank_pages.py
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
        self.assertIn("sample", low)

    def test_text_standard(self):
        for page in (self.rich, self.poor):
            self.assertEqual(banned_phrases(page), [])
            self.assertLessEqual(page.count("<li>Note:"), 3)

    def test_missing_shown_as_dash(self):
        row = re.search(r"<tr><th[^>]*>Nagaland</th>(.*?)</tr>", self.rich, re.S).group(1)
        self.assertIn("—", row)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run them to see them fail**

Run: `cd site/prototype && python3 -m unittest tests.test_rank_pages -v`
Expected: FAIL (`r_rank.py` does not exist).

- [ ] **Step 3: Implement `r_rank.py`** following the interfaces and strings above. Use the `INK` palette and `ATLAS_CSS`, plus `measure_css(...)` and the switch styles: `.mswitch{display:flex;gap:4px;border:0;padding:0;margin:0 0 12px}.mswitch legend{position:absolute;clip:rect(0 0 0 0)}.mswitch input{position:absolute;opacity:0}.mswitch label{padding:8px 14px;border:1px solid var(--line);border-radius:999px;cursor:pointer;min-height:44px;display:inline-flex;align-items:center}.mswitch input:checked+label{background:var(--ink);color:var(--bg);border-color:var(--ink)}.mswitch input:focus-visible+label{outline:2px solid var(--ink);outline-offset:2px}`.

- [ ] **Step 4: Run the tests**

Run: `cd site/prototype && python3 -m unittest tests.test_rank_pages -v`
Expected: 5 tests PASS.

---

### Task 7: CPI data and conversion model (Python)

**Files:**
- Create: `site/prototype/fetch_cpi.py` (writes `data/raw/prototype/cpi-2012-combined-general.json`; the folder is git-ignored)
- Create: `site/prototype/cpi_model.py`
- Create: `site/prototype/tests/cpi_cases.json` (shared cases for Task 8)
- Test: `site/prototype/tests/test_cpi_model.py`

**Interfaces:**
- Produces:
  - Data file: `{"fetched": "YYYY-MM-DD", "source": "...", "base": "2012=100", "series": [["2013-01", 104.6], …]}`, all-India, Combined sector, General index, January 2013 to the latest month (expected December 2025).
  - `load(path=None) -> dict` with `months: dict["YYYY-MM", float]`, `years: dict[int, float]` (mean of 12 months, full years only), `first: "YYYY-MM"`, `latest: "YYYY-MM"`.
  - `index_at(series, when: str) -> float`; `when` is `"YYYY"` (annual mean) or `"YYYY-MM"`. Raises `ValueError("outside")` when not covered.
  - `convert(series, amount, frm, to) -> dict` with keys `value` (rounded to 2), `ratio`, `annual_rate` (percentage, 1 decimal; `None` when under 1 year), `years` (float). Raises `ValueError` for `amount <= 0`, `frm` after `to`, `frm == to`, or out-of-range input, with messages: `"Enter an amount above zero."`, `"The starting date must be before the end date."`, `"Choose a year from {first year} to {latest year}."`.
  - `decade_rows(series, to) -> list[(label, value)]`: ₹100 at each year in `[2013, 2015, 2020, 2025]` that is covered, converted to `to`.

- [ ] **Step 1: Fetch the series**

`fetch_cpi.py`: for each year 2013–2026, GET `https://api.mospi.gov.in/api/cpi/getCPIIndex?base_year=2012&series=Current&year={y}&state_code=99&sector_code=3&group_code=0&limit=50&Format=JSON`. Keep rows with `sector == "Combined"` and `group == "General"`; map `month` names to numbers; write the file sorted. Fail loudly if any month between the first and last is missing, or if a value doesn't parse as a number. Identify the client as `IndiaInCharts-prototype` in the User-Agent. Sleep 1 s between calls.

Run: `cd site/prototype && python3 fetch_cpi.py`
Expected: `156 months, 2013-01 to 2025-12` (the 2026 call returns "No Data Found", as checked on 17 Dec 2026).

- [ ] **Step 2: Write the shared cases and the failing tests**

`tests/cpi_cases.json` uses a fixed fixture series, so the arithmetic is checked independently of the live data:

```json
{"series": {"2013-01": 100.0, "2013-02": 100.0, "2013-03": 100.0, "2013-04": 100.0, "2013-05": 100.0, "2013-06": 100.0,
            "2013-07": 100.0, "2013-08": 100.0, "2013-09": 100.0, "2013-10": 100.0, "2013-11": 100.0, "2013-12": 100.0,
            "2014-01": 110.0, "2014-02": 110.0, "2014-03": 110.0, "2014-04": 110.0, "2014-05": 110.0, "2014-06": 110.0,
            "2014-07": 110.0, "2014-08": 110.0, "2014-09": 110.0, "2014-10": 110.0, "2014-11": 110.0, "2014-12": 121.0},
 "ok": [
   {"amount": 100, "from": "2013", "to": "2014-12", "value": 121.0},
   {"amount": 100, "from": "2013-01", "to": "2014-01", "value": 110.0, "annual_rate": 10.0},
   {"amount": 250.5, "from": "2013", "to": "2014", "value": 277.85},
   {"amount": 100000, "from": "2013-06", "to": "2014-12", "value": 121000.0}
 ],
 "err": [
   {"amount": 0, "from": "2013", "to": "2014", "msg": "Enter an amount above zero."},
   {"amount": -5, "from": "2013", "to": "2014", "msg": "Enter an amount above zero."},
   {"amount": 100, "from": "2014", "to": "2013", "msg": "The starting date must be before the end date."},
   {"amount": 100, "from": "2014-01", "to": "2014-01", "msg": "The starting date must be before the end date."},
   {"amount": 100, "from": "2010", "to": "2014", "msg": "Choose a year from 2013 to 2014."}
 ]}
```

(Hand check: the 2014 annual mean is (11 × 110 + 121) / 12 = 110.91667, so 250.5 × 1.1091667 = 277.846 → 277.85. Jan 2013 → Jan 2014 is exactly one year, so the annual rate is 10.0%.)

```python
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

    def test_live_data_matches_published_values(self):
        s = cm.load()
        self.assertEqual(s["months"]["2013-01"], 104.6)   # MoSPI CPI Combined General, Jan 2013 (2012=100)
        self.assertEqual(s["months"]["2025-12"], 198.0)   # Dec 2025, as returned by the API on 17 Dec 2026
        self.assertAlmostEqual(s["years"][2013], 1320.4 / 12, places=4)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 3: Run them to see them fail**

Run: `cd site/prototype && python3 -m unittest tests.test_cpi_model -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'cpi_model'`.

- [ ] **Step 4: Implement `cpi_model.py`**

```python
"""All-India CPI (Combined, General, 2012=100) for the calculator prototype. Arithmetic mirrored in calc.js."""
import json
import os

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                    "data/raw/prototype/cpi-2012-combined-general.json")


def from_months(months):
    months = dict(sorted(months.items()))
    years = {}
    for k, v in months.items():
        years.setdefault(int(k[:4]), []).append(v)
    return dict(months=months, years={y: sum(v) / 12 for y, v in years.items() if len(v) == 12},
                first=next(iter(months)), latest=list(months)[-1])


def load(path=DATA):
    raw = json.load(open(path))
    return from_months({k: v for k, v in raw["series"]})


def _yrange(s):
    return int(s["first"][:4]), int(s["latest"][:4])


def index_at(s, when):
    try:
        return s["months"][when] if len(when) == 7 else s["years"][int(when)]
    except (KeyError, ValueError):
        a, b = _yrange(s)
        raise ValueError(f"Choose a year from {a} to {b}.")


def _t(when):  # position in years, months mid-year for annual values
    return int(when[:4]) + ((int(when[5:7]) - 0.5) / 12 if len(when) == 7 else 0.5)


def convert(s, amount, frm, to):
    if not isinstance(amount, (int, float)) or amount <= 0:
        raise ValueError("Enter an amount above zero.")
    i0, i1 = index_at(s, frm), index_at(s, to)
    years = _t(to) - _t(frm)
    if years <= 0:
        raise ValueError("The starting date must be before the end date.")
    ratio = i1 / i0
    rate = round((ratio ** (1 / years) - 1) * 100, 1) if years >= 1 else None
    return dict(value=round(amount * ratio, 2), ratio=ratio, annual_rate=rate, years=years)


def decade_rows(s, to):
    return [(str(y), convert(s, 100, str(y), to)["value"]) for y in (2013, 2015, 2020, 2025) if y in s["years"] and _t(str(y)) < _t(to)]
```

Check the fixture case `{"from": "2013", "to": "2014"}` against `index_at` for a year in progress: `years` only holds complete years, so `"2026"` raises the range message. That's intended.

- [ ] **Step 5: Run the tests**

Run: `cd site/prototype && python3 -m unittest tests.test_cpi_model -v`
Expected: 3 tests PASS.

---

### Task 8: Calculator script (JavaScript), checked against the same cases

**Files:**
- Create: `site/prototype/options/calc.js`
- Test: `site/prototype/tests/calc.test.mjs`

**Interfaces:**
- Consumes: `tests/cpi_cases.json`; the page provides `window.IIC_CPI = {months: {...}}` (Task 9).
- Produces: `calc.js` defines `IICCalc = {fromMonths, convert, parseAmount, readParams}` on `globalThis` (also `module.exports` when `module` exists), then wires the form when `document` exists:
  - `parseAmount("1,00,000") === 100000`, `parseAmount(" 250 ") === 250`, `parseAmount("100000.50") === 100000.5`, `parseAmount("abc")` / `""` → `NaN`.
  - `convert` mirrors `cpi_model.convert` exactly (same rounding, same messages; throws `Error(msg)`).
  - `readParams("?amount=500&from=2015")` → `{amount: 500, from: "2015"}`; invalid or missing values are left out.
  - On input change: update the result, the "average inflation" line and the address (`history.replaceState`) with no reload; show errors in `<p class="cerr" role="alert">`.

- [ ] **Step 1: Write the failing test**

```js
// site/prototype/tests/calc.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const C = require("../options/calc.js");
const cases = JSON.parse(readFileSync(new URL("./cpi_cases.json", import.meta.url)));
const s = C.fromMonths(cases.series);

test("same results as the Python model", () => {
  for (const c of cases.ok) {
    const r = C.convert(s, c.amount, c.from, c.to);
    assert.equal(r.value, c.value, JSON.stringify(c));
    if ("annual_rate" in c) assert.equal(r.annual_rate, c.annual_rate);
  }
});

test("same error messages", () => {
  for (const c of cases.err) assert.throws(() => C.convert(s, c.amount, c.from, c.to), { message: c.msg });
});

test("amounts as people type them", () => {
  assert.equal(C.parseAmount("1,00,000"), 100000);
  assert.equal(C.parseAmount(" 250 "), 250);
  assert.equal(C.parseAmount("100000.50"), 100000.5);
  assert.ok(Number.isNaN(C.parseAmount("abc")));
  assert.ok(Number.isNaN(C.parseAmount("")));
});

test("shared links", () => {
  assert.deepEqual(C.readParams("?amount=500&from=2015"), { amount: 500, from: "2015" });
  assert.deepEqual(C.readParams("?amount=x&from=20"), {});
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `cd site/prototype && node --test tests/calc.test.mjs`
Expected: FAIL with `Cannot find module '../options/calc.js'`.

- [ ] **Step 3: Implement `calc.js`**

```js
(function (root) {
  "use strict";
  function fromMonths(m) {
    var keys = Object.keys(m).sort(), years = {}, out = { months: {}, years: {} };
    keys.forEach(function (k) { out.months[k] = m[k]; (years[k.slice(0, 4)] = years[k.slice(0, 4)] || []).push(m[k]); });
    Object.keys(years).forEach(function (y) { if (years[y].length === 12) out.years[y] = years[y].reduce(function (a, b) { return a + b; }, 0) / 12; });
    out.first = keys[0]; out.latest = keys[keys.length - 1];
    return out;
  }
  function range(s) { return "Choose a year from " + s.first.slice(0, 4) + " to " + s.latest.slice(0, 4) + "."; }
  function indexAt(s, w) {
    var v = w.length === 7 ? s.months[w] : s.years[w];
    if (typeof v !== "number") throw new Error(range(s));
    return v;
  }
  function t(w) { return +w.slice(0, 4) + (w.length === 7 ? (+w.slice(5, 7) - 0.5) / 12 : 0.5); }
  function round(x, d) { var f = Math.pow(10, d); return Math.round(x * f + Number.EPSILON * f) / f; }
  function convert(s, amount, frm, to) {
    if (typeof amount !== "number" || !(amount > 0)) throw new Error("Enter an amount above zero.");
    var i0 = indexAt(s, frm), i1 = indexAt(s, to), years = t(to) - t(frm);
    if (!(years > 0)) throw new Error("The starting date must be before the end date.");
    var ratio = i1 / i0;
    return { value: round(amount * ratio, 2), ratio: ratio, annual_rate: years >= 1 ? round((Math.pow(ratio, 1 / years) - 1) * 100, 1) : null, years: years };
  }
  function parseAmount(txt) {
    var c = String(txt).replace(/[\s,₹]/g, "");
    return /^\d+(\.\d+)?$/.test(c) ? parseFloat(c) : NaN;
  }
  function readParams(q) {
    var p = new URLSearchParams(q), out = {}, a = parseAmount(p.get("amount") || ""), f = p.get("from") || "";
    if (a > 0) out.amount = a;
    if (/^\d{4}(-\d{2})?$/.test(f)) out.from = f;
    return out;
  }
  var api = { fromMonths: fromMonths, convert: convert, parseAmount: parseAmount, readParams: readParams };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.IICCalc = api;
  if (typeof document === "undefined" || !root.IIC_CPI) return;
  // ---- page wiring (Task 9 provides the form: #c-amount, #c-from, #c-to, #c-result, #c-rate, .cerr) ----
  var s = fromMonths(root.IIC_CPI.months), f = document.getElementById("calc");
  function run() {
    var amt = parseAmount(f.querySelector("#c-amount").value), frm = f.querySelector("#c-from").value, to = f.querySelector("#c-to").value;
    var err = f.querySelector(".cerr");
    try {
      if (Number.isNaN(amt)) throw new Error("Enter an amount above zero.");
      var r = convert(s, amt, frm, to);
      f.querySelector("#c-result").textContent = "₹" + r.value.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      f.querySelector("#c-rate").textContent = r.annual_rate === null ? "" : "Average inflation " + r.annual_rate.toFixed(1) + "% a year";
      err.textContent = ""; err.hidden = true;
      history.replaceState(null, "", "?amount=" + amt + "&from=" + frm);
    } catch (e) { err.textContent = e.message; err.hidden = false; }
  }
  var p = readParams(location.search);
  if (p.amount) f.querySelector("#c-amount").value = p.amount;
  if (p.from && f.querySelector('#c-from option[value="' + p.from + '"]')) f.querySelector("#c-from").value = p.from;
  f.addEventListener("input", run);
  if (p.amount || p.from) run();
})(typeof window !== "undefined" ? window : globalThis);
```

- [ ] **Step 4: Run the tests**

Run: `cd site/prototype && node --test tests/calc.test.mjs && python3 -m unittest tests.test_cpi_model`
Expected: 4 node tests PASS; the Python tests still PASS (same cases).

---

### Task 9: Calculator page builder

**Files:**
- Create: `site/prototype/options/t_calc.py`
- Output: `site/prototype/options/inflation-calculator.html`
- Test: `site/prototype/tests/test_calc_page.py`

**Interfaces:**
- Consumes: `atlas_shell.page_shell`, `ATLAS_CSS`; `cpi_model.load`, `convert`, `decade_rows`; `textstd.*`; `line_chart` pattern from `common.py` (write a small `value_chart(series_points)` in `t_calc.py` that draws ₹100 → value by year in the same SVG style); `share_bar(..., source=)`.
- Produces: `build() -> str`; `__main__` writes the file and prints its size.

Content (spec "Page 2", compact):
- `meta.title`: `Inflation calculator (rupee): value of money from 2013 to {latest month}`; path `/tools/inflation-calculator/`.
- H1: `Inflation calculator`. Then the card `<form id="calc" class="ccard">`:
  - `<label for="c-amount">Amount (₹)</label><input id="c-amount" inputmode="decimal" value="100" autocomplete="off">`
  - `<label for="c-from">From</label><select id="c-from">` with years 2013…(latest complete year), then the months of the latest year as `YYYY-MM` options labelled `Mon YYYY`; default `2013`.
  - `<label for="c-to">To</label><select id="c-to">` with the latest month first (`Dec 2025`), then the complete years; default the latest month.
  - `<label for="c-index">Index</label><select id="c-index" disabled><option>CPI (MoSPI), 2013 onward</option></select>`.
  - Result line, rendered server-side from `convert(s, 100, "2013", latest)`: `<p class="cres"><span>₹100 in 2013 =</span> <output id="c-result">₹{value}</output> <span>in {Mon YYYY}</span></p><p id="c-rate" class="crate">Average inflation {rate}% a year</p><p class="cerr" role="alert" hidden></p>`.
  - Under the card: `source_line("MoSPI", "Consumer Price Index, all-India, Combined, General index", "2012=100", f"fetched {fetched}")`.
- Card CSS: one bordered panel; inputs 44 px high; grid 4 columns at ≥760 px, 2 columns on phones; result number in the display face at 2.4rem; no shadows, no gradients, no icons.
- Below, in order: the chart "Value of ₹100 from 2013, by year" with share strip (`source=` the CPI source line); an in-content ad; the table "₹100 in earlier years, in {Mon YYYY} prices" from `decade_rows` with CSV (pass `csv=` to the shell); notes `["Annual figures use the average of the twelve monthly indices.", "Results before 2013 need the CPI-IW series (Labour Bureau), not yet loaded in this prototype."]`; method block rows: Index, Coverage, Base, Averages, Updates; the citation.
- Script: `<script>window.IIC_CPI={"months":…}</script>` (compact JSON, no spaces), then `calc.js` and `iic.js` via `page_shell(js_files=("iic.js","calc.js"))`.
- Prototype banner: the same page links as Task 6, plus `Latest month is December 2025: the 2024=100 series is not served by the MoSPI API (to be solved in the data pipeline).`

- [ ] **Step 1: Write the failing tests**

```python
# site/prototype/tests/test_calc_page.py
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

    def test_text_standard(self):
        self.assertEqual(banned_phrases(self.html), [])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run them to see them fail**

Run: `cd site/prototype && python3 -m unittest tests.test_calc_page -v`
Expected: FAIL (`t_calc.py` does not exist).

- [ ] **Step 3: Implement `t_calc.py`** to the content list above.

- [ ] **Step 4: Run the tests**

Run: `cd site/prototype && python3 -m unittest tests.test_calc_page -v`
Expected: 4 tests PASS.

---

### Task 10: Browser checks on all four pages, and fixes

**Files:**
- Modify: `site/prototype/checks/check_pages.py`
- Modify: whichever builder a failed check points to

**Interfaces:**
- Consumes: all pages; the local server on port 8765 (started in Task 2; stop it by its process id at the end).

- [ ] **Step 1: Add the page-specific checks**
  - **Ranking pages:**
    - click `label[for=m-p]`; assert that a map path in `.lead-p` has the computed fill equal to `--hl`, and that the visible `.hbars` has `data-m="p"`;
    - download the map and bars images at 1080×1350 after switching, and check (by looking) that they show the per capita measure and title;
    - tab to the switch with the keyboard and change it with the arrow keys.
  - **Calculator:**
    - type `1,00,000` → result contains `₹`, no `NaN`;
    - choose From later than To → `.cerr` visible with the exact message;
    - load `?amount=500&from=2015` → the amount field is `500` and the result is shown;
    - load `?amount=x` → defaults, no error;
    - check that the card (form and result) is fully visible above the anchor ad at 390×844 and 360×740.
  - **All pages:**
    - no overflow; no console errors except the favicon;
    - every share image at its exact size, and looked at;
    - `banned_phrases` empty;
    - HTML under 100 KB.

- [ ] **Step 2: Run the checks**

Run: `/private/tmp/claude-501/s/920716373337/scratchpad/critA/env/bin/python -I ../checks/check_pages.py http://127.0.0.1:8765 /private/tmp/claude-501/s/920716373337/scratchpad/shots5 a-atlas.html richest-state.html poorest-state.html inflation-calculator.html`
Expected: every check passes. Then look at the first-screen and full-page screenshots (phone and desktop, light and dark) and every downloaded image.

- [ ] **Step 3: Fix and re-run, at most one more round.** Record each fix in the review notes (Task 12).

- [ ] **Step 4: Run every unit test**

Run: `cd site/prototype && python3 -m unittest discover -s tests -v && node --test tests/calc.test.mjs`
Expected: all PASS.

---

### Task 11: Design system document

**Files:**
- Modify: `docs/design-system.md`

- [ ] **Step 1: Update the sections**
  - **Colour:** "ink and one red" and the rule for ranking pages.
  - **Type:** self-hosted Anek Latin subset.
  - **Components:**
    - share strip: 4 logos plus a download menu with Facebook, CSV and the image sizes;
    - measure switch;
    - calculator card;
    - notes list;
    - method block;
    - citation.
  - **Share images:** one ₹ figure per state per image; the year beside every comparison; the build-time card; browser-drawn sizes; the story safe zones (top 220 px, bottom 250 px).
  - **Text standard:** copy the table from the spec.
  - **Page types:** state page, ranking page and calculator, each with its parts in order.
  - **Ad slots:** phone anchor ad, desktop sidebar, three in-content slots, nothing above the answer.

- [ ] **Step 2: Check it against the built pages**

Every value in the document (colours, sizes, spacing) must match the CSS in `atlas_shell.py` and `palettes.py`. Run: `grep -o "#[0-9a-fA-F]\{6\}" docs/design-system.md | sort -u` and confirm that each colour appears in `palettes.py`'s INK palette.

---

### Task 12: Review artifact and records

**Files:**
- Modify: `tasks/todo.md` (tick the step-1 items; review section), `CLAUDE.md` (status line)
- Artifact: slug `4310f47b-2279-4b15-86bc-f5dbb59bfe84`

- [ ] **Step 1: Update the artifact**

Call `list_files` first. Then `publish_files` with mode `replace` and the files `index.html` (← `a-atlas.html`), `richest-state.html`, `poorest-state.html`, `inflation-calculator.html`, `iic.js`, `calc.js`, `fonts/anek-latin.woff2` and `fonts/OFL.txt`. Use the title "IndiaInCharts: wave 1 page designs (prototype)" and `base_version` from `list_files`.

- [ ] **Step 2: Check the artifact links**

The banner links (`index.html`, `richest-state.html`, …) resolve inside the artifact. The `list_files` result shows the 8 files.

- [ ] **Step 3: Records**
  - In `tasks/todo.md`, tick the step-1 items and add a review section: checks run and results, fixes, what was not verified.
  - Update the CLAUDE.md status line.
  - Do not commit; report to the owner and ask about the commit.
