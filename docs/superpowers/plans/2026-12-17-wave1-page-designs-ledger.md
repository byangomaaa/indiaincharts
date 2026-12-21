# SDD ledger — plan: docs/superpowers/plans/2026-12-17-wave1-page-designs.md
Spec: docs/superpowers/specs/2026-12-17-wave1-page-designs-design.md (approved by owner 2026-12-17)
Execution: subagent-driven (owner choice 2026-12-17). Snapshot T0 = 6fa0e6dd544075d9257b26080ecae6b86fd14041

## Pre-flight scan

| Tasks | Shared file / interface | Finding |
|---|---|---|
| 1 ↔ 3, 5 | a_atlas.py, common.py; scratchpad atlas-before.sha regression | T3 Step 7 refreshes the hash after intended text changes; T5 relies on it. Consistent. |
| 1 ↔ 2, 6 | iic.js (generated from COMMON_JS) is in the T1 hash | T2 and T6 change COMMON_JS on purpose, so test_shell would fail after them. Ruling R2. |
| 1 ↔ 6, 9 | page_shell(js_files, csv), tail(js_file, csv, extra_js) | Names agree; page_shell maps js_files[0] → js_file, rest → extra_js. |
| 2 ↔ 6 | share_bar(source=), drawImage visible-element scoping; T6 adds per-measure titles to drawImage | Consistent; T6 lists common.py as modified. |
| 2 ↔ 10 | checks/check_pages.py | Created in T2, extended in T10. Consistent. |
| 3 ↔ 6, 9, 10 | textstd.banned_phrases, notes_html, source_line, citation | T6 and T9 put prototype-status notes in the page body, against the Global Constraint "no prototype notes in the page body". Ruling R3. |
| 3 (self) | Note "Figures for 2025-26 are advance estimates for 15 states." | "Advance estimates" is not verified from the data. Ruling R4. |
| 4 ↔ 5 | Measure dict, ALL_UNITS vs TILES | T5 test checks the names match (same spelling confirmed). Consistent. |
| 4 ↔ 6 | richest_facts / poorest_facts keys | Consistent. |
| 7 ↔ 8 | tests/cpi_cases.json; error messages; rounding | Python and JS logic and messages agree; fixture values hand-checked (277.85; 10.0%). |
| 7 ↔ 9 | load(), convert(), decade_rows(), indian(v, dec=2) for the no-JS answer | Consistent with the T9 test regex. |
| 8 ↔ 9 | DOM ids #calc #c-amount #c-from #c-to #c-result #c-rate .cerr; window.IIC_CPI | Consistent. |
| all tests | gsdp_model reads sys.argv[1] as the state at import | Under unittest, argv[1] is a test name, so the import breaks. Ruling R5. |
| plan ↔ skill | Skill expects per-task commits; Global Constraint says no commits | Ruling R1. |
| 2, 10 | local server on port 8765 | Ruling R6. |
| 12 | Artifact publish (outside the worktree) | Ruling R7. |
| each task (self) | tests vs code vs files | T1 to T11 each agree internally apart from the rows above. |

## Rulings
- Ruling R1: No commits. Each task's BASE/HEAD are working-tree snapshots (`snap.sh tree`), and review packages come from `snap.sh pkg` (generated *.html and iic.js excluded) — the owner approves commits separately — if wrong: nothing lost; commits can be made at the end.
- Ruling R2: Any task that changes COMMON_JS on purpose (T2, T6) re-records scratchpad/atlas-before.sha after checking the Atlas page and images, as T3 Step 7 does — the hash guards against unintended change, not intended change — if wrong: a real regression in iic.js could be absorbed; the browser checks in T10 are the second net.
- Ruling R3: Prototype-status facts go in the banner only, never in page-body notes, per the spec text standard. T6: the body notes are (1) the ranking-year note, (2) "No figure is published for Nagaland, Ladakh, Lakshadweep, and Dadra & Nagar Haveli and Daman & Diu." The Assam/Haryana status and "MPI figures are a sample" go in the banner. The MPI values are also labelled "(sample)" wherever they appear (switch label, table header, legend), because a figure must carry its own caveat. T9: "Results before 2013 …" moves to the banner; the body note becomes "Coverage: January 2013 to {latest month}." — if wrong: wording change only.
- Ruling R4: The T3 note becomes "Figures for 2025-26 are available for 15 states." — the estimate stage is not verified — if wrong: a less specific note.
- Ruling R5: Every test module that imports gsdp_model, directly or through common/atlas_shell/rank_model/cpi pages, sets `sys.argv = ["x", "Maharashtra"]` before those imports — gsdp_model reads the state from argv — if wrong: tests crash loudly, no silent harm.
- Ruling R6: Each task that needs the local web server starts its own on port 8765 and stops it by its own process id before finishing — avoids stray processes between subagents — if wrong: port clash, which fails loudly.
- Ruling R7: T12 (artifact publish, records) is done by the controller after the final review, not by a subagent — publishing is an outward-facing step; the artifact is private to the owner and the owner asked for it to show these pages — if wrong: the artifact shows unfinished pages until republished.

## Progress
Task 1: BASE tree 6fa0e6dd544075d9257b26080ecae6b86fd14041
Task 1: HEAD tree f96286401b5d7281589870b4d7883beb78e2c05d
Task 1: review — spec ✅, quality approved with 3 Important (crumbs token silent; baseline hash in scratchpad; legacy head/tail paths untested). ⚠️ items resolved by controller: test_shell OK; b/c/d (old-style head/tail callers) rebuild identical to HEAD.
- Ruling R8: The Atlas baseline hash moves from the scratchpad into the repo at site/prototype/tests/atlas-baseline.sha (the plan named the scratchpad path) — a regression test must survive a fresh session — if wrong: one extra small file in the repo. Later rulings and dispatches (R2, T3 Step 7) use the new path.
Task 1: minor (deferred): test_shell_module_exists only checks callable (smoke test of page_shell with non-Atlas args suggested)
Task 1: minor (deferred): crumbs_html does not escape hrefs
Task 1: minor (deferred): a_atlas.py has both `from atlas_shell import *` and explicit imports
Task 1: fix1 HEAD tree 9b157f1c21b2b6112824f052795045a8ef269569
Task 1: fix round 1/5 (3 addressed, 0 open; trees ..9b157f1c21b2b6112824f052795045a8ef269569)
Task 1: minor (deferred): test_atlas_output_unchanged rewrites generated pages as a side effect; test modules set sys.argv/sys.path at import
Task 1: complete (trees 6fa0e6d..9b157f1, review clean)
Task 2: BASE tree 9b157f1c21b2b6112824f052795045a8ef269569
Task 2: HEAD tree b060dafcc7ef66a2629283877761ef70f237eff4
Task 2: review — spec ✅, quality approved, 0 Critical/Important. ⚠️ pixel identity checked by controller: 19/20 identical, desk-card-1200x675 differs by max 1 level in a small box (render noise; the card path was not changed).
Task 2: minor (deferred): drawBars/drawTable throw a TypeError without a message when the frame has no visible list/table (toast still shows)
Task 2: minor (deferred): pick() has no visibility filter (fine while charts aren't switched by measure)
Task 2: minor (deferred): visible() uses offsetParent (null for position:fixed)
Task 2: minor (deferred → carry into Task 10): check_pages.py has unused vw/vh, hard-coded selectors, no assertion that a hidden .hbars is skipped or that data-source replaces the credit
Task 2: complete (trees 9b157f1..b060daf, review clean)
Task 3: BASE tree b060dafcc7ef66a2629283877761ef70f237eff4
Task 3: HEAD tree 7e3e8a31616fb2dd86442cad5539de49858a7c68
Task 3: review — spec ❌ (Gaps wording untrue; Note 2 unsupported; Note 3 attributes the budget figure to the state; "Ten largest" hard-coded), Important: "just " matches inside words.
- Ruling R9: Note 2 (plan text "Older releases and US-dollar conversions give different values.") is replaced by "Figures for recent years are revised in later MoSPI releases." — the plan's note asserts something the page doesn't show; accuracy rule wins — if wrong: one note's wording.
- Ruling R10: Note 3 reads "Budget estimate {year}: ₹{x} lakh crore (state budget; not ranked)." — the figure is PRS-cited and unverified (banner says so); attributing it to the state government in the body overclaims — if wrong: wording only.
- Ruling R11: Add the unit clause "1 lakh crore = ₹1 trillion" to the table caption (and legend heading if it fits), not as a sixth method row — spec keeps five method rows; searchers ask in trillions — if wrong: a few bytes.
- Ruling R12: b/c/d option pages are discarded designs (not in the artifact); wording drift there is accepted — if wrong: none, they are not shown.
- ⚠️ resolved by controller: map image credit = default MoSPI source + data-credit "Boundaries: Survey of India." (drawImage concatenates), so both credits are on the image.
Task 3: minor (deferred): source_line/citation helpers don't escape (page escapes via e()); gsdp_model imports textstd from options/ (dependency direction); trend lede hard-codes "2011-12 prices"
Task 3: fix1 HEAD tree 0fbccd59069836aa0855395aeb0fdeb6edf3ddad
Task 3: minor (deferred → carry into Task 10): table caption sits inside the horizontally scrolling table and is clipped on phones (pre-existing)
Task 3: fix round 1/5 (6 addressed, 0 open)
Task 3: minor (deferred): rank lede starts with a numeral ("10 largest of 30…"); prefer "The 10 largest…"
Task 3: complete (trees b060daf..0fbccd5, review clean)
Task 4: BASE tree 0fbccd59069836aa0855395aeb0fdeb6edf3ddad
Task 4: HEAD tree 5ccbbdab5a041552dbdee8b537a1bd9a66c36e3b
Task 4: review — spec ✅, quality approved, 0 Critical/Important. ⚠️ MPI sample values unverifiable by design (owner to download the NITI report; labelled sample).
Task 4: minor (deferred): richest_facts["missing"] is a union of both measures (correct with today's data; per-measure lists would be safer)
Task 4: minor (deferred): tests don't cover p/m ranked exclusions, up_rank_p, top3_*, high3_m, missing_p; Measure has no higher_is_more key (brief interface listed it; code and constraints don't use it)
Task 4: complete (trees 0fbccd5..5ccbbda, review clean)
Task 5: BASE tree 5ccbbdab5a041552dbdee8b537a1bd9a66c36e3b
Task 5: HEAD tree f53f3ea5e4eecc6aca5472975c828a936cf7381b
Task 5: review — spec ✅; Important: legend ranges repeat the unit, heading lacks it (text standard). Minor 4 promoted to Important by controller.
- Ruling R13: rank_bars with lead="min" printing "rank 1" for the lowest state is a wrong fact on the page, so it is Important, not Minor — accuracy over volume — if wrong: none, the fix is small.
- Ruling R14: legend heading carries label, unit and year ("Total GDP, ₹ lakh crore, 2024-25"); ranges use a number-only format (fmt_n, falling back to fmt) — text standard "captions = what, unit, period" — if wrong: wording only.
⚠️ Task 5 (browser :has() switch, marker fill, share-image rasterisation) → carried into Task 6 visual check and Task 10 browser checks.
Task 5: minor (deferred): no test asserts the absence of inline fills on state paths
Task 5: fix1 HEAD tree 69a3c7a9c869fa210d15dae11e9ee619e4d3e1f1
Task 5: fix round 1/5 (3 addressed, 0 open — legend heading/unit/number-only ranges; rank from descending list; marker/CSS/legend tests; trees 69a3c7a)
Task 5: minor (deferred): measure_map docstring line over-long; _leader min-lead ties resolve arbitrarily; GDP legend unit only in heading
Task 5: complete (trees 5ccbbda..69a3c7a, review clean after fix round 1)
Task 6: BASE tree 69a3c7a9c869fa210d15dae11e9ee619e4d3e1f1
Task 6: implementer a3042b3 (sonnet) dispatched
Task 6: HEAD tree 31ebbb58999b70b9c471191d3be088b50a507c9a
Task 6: review — spec compliant (page_class on .page instead of <main> accepted: map is in the hero); quality Needs fixes (2 Important + minors)
- Ruling R15: Poorest answer — when the lowest-income state and the highest-MPI state are the same, write "{s} has both the lowest income per person ({p.fmt}, {p.year}) and the highest share of people in multidimensional poverty ({m.fmt_n}%, sample, {m.year})." — the brief's string repeats the name and nests brackets in that case — if wrong: wording only.
- Ruling R16: Table "Latest year" column dropped; the year goes into each value column header ("GSDP, 2024-25 (₹ lakh crore)", "Income per person, 2024-25 (₹)", "Poverty share, 2019-21 (%, sample)") — a per-row "newest year" beside 2024-25 values misleads (Bihar showed 2025-26) and a constant column is noise — if wrong: one column to restore.
- Ruling R17: Promoted to Important: table caption must credit every source shown (MoSPI and NITI Aayog on poorest) — credit on every surface is mandatory; MPI FAQ answer must cite NITI Aayog and must not link to a page that does not exist in wave 1 — no unsourced context, no dead links; a test that the poorest page marks Bihar as the income lead (lead-p on Bihar / first bar Bihar) — a wrong lead is a wrong fact on the page (cf. R13) — if wrong: small extra work.
Task 6: minor (deferred): poorest table ranks descending (caption explains "Rank 1 = highest"); MPI rank among 5 sample states not stated; `if v1` treats 0 as missing; no JS test for cacheKey fix; data-asis table image change not listed as deviation
Task 6: fix1 HEAD tree 697792fe06be22671d8ca88bd2f30ba2589bef09
Task 6: fix round 1/5 (5 addressed, 0 open — year column/headers; "has both" answer; caption credits; MPI FAQ cite; lead tests; trees 697792f)
Task 6: minor (deferred): table_and_csv unused code param; differing-leaders answer branch untested; _lead test helper assumes no "." in state title
Task 6: complete (trees 69a3c7a..697792f, review clean after fix round 1)
Task 7: BASE tree 697792fe06be22671d8ca88bd2f30ba2589bef09
Task 7: implementer a83198e (haiku; full code in brief) dispatched
Task 7: HEAD tree bca4b40d0a9e0465b1a80d279253dbdf6ae43c56
Task 7: minor (deferred): live-data test fails on a fresh clone (data git-ignored) — revisit in the data pipeline; amount=True accepted in Python; redundant status check, no retry in fetch_cpi
- Ruling R18: Review minors 1, 2, 4 of Task 7 are folded into Task 8 as shared cases in tests/cpi_cases.json (malformed key "2014-13" → range message; "2013" → "2013-06" → order message; "2013-01" → "2013-12" → annual_rate null), so Python and JS are pinned to the same edge behaviour — parity is the point of the shared file — if wrong: three extra test cases.
Task 7: complete (trees 697792f..bca4b40, review clean)
Task 8: BASE tree bca4b40d0a9e0465b1a80d279253dbdf6ae43c56
Task 8: HEAD tree c2b80895e7d5b436d2c02c12491e515e93023def
Task 8: review — spec compliant; Needs fixes (Important: JS tie rounding differs from Python on ~0.03% of real inputs by ₹0.01; stale result/rate left beside an error)
- Ruling R19: Python's round() (exact binary value, ties to even) is the reference; calc.js reproduces it: s = x.toFixed(100); if the digits after position d are exactly "5000…" (an exact tie), keep the truncated value when its last digit is even, else take x.toFixed(d); otherwise use +x.toFixed(d) (correctly rounded on the exact value). Shared fixture cases pin it (amount 0.125 → 0.12, 2.675 → 2.67, 0.375 → 0.38 over a ratio-1 span), and a one-off sweep over the real series must show 0 mismatches — Python is the server-rendered number, so the browser must agree with it, not the other way round — if wrong: a rule change in one function.
Task 8: minor (deferred): `to` not in the shared URL; exponent form for amounts ≥1e21; parseAmount/readParams edge tests ("₹ 500", "1e5", "-5", amount=0, from=2014-13); "5 0" parses as 50
Task 8: fix1 HEAD tree 0f304befec959ab8b625f3096fa9dac0187a5504
Task 8: fix round 1/5 (1 addressed, 1 open — stale output cleared; rounding: ties now match but negative non-ties lose their sign (double negation), new Important)
- Ruling R20: Pin round() parity directly: calc.js exposes its rounding as IICCalc._round, and cpi_cases.json gets a "round" list of [x, d, expected] (negatives, ties, non-ties); the Python test asserts expected == round(x, d) for each row (guards the fixture), the node test asserts IICCalc._round(x, d) === expected — a falling-index fixture would change brief-pinned messages; a direct table tests the function that failed — if wrong: one extra exported helper.
Task 8: fix2 HEAD tree 50293fa6015d9cb739ee2668dc4281afd5b040dd
Task 8: fix round 2/5 (2 addressed, 0 open — sign applied once; _round exposed and pinned by shared "round" table; declining-series sweep 0 mismatches; trees 50293fa)
Task 8: minor (deferred → carry into Task 9): Python round can yield -0.0 (prints "-0.0" in f-strings) where JS yields 0; server-rendered rate must not print "-0.0"
Task 8: complete (trees bca4b40..50293fa, review clean after fix round 2)
Task 9: BASE tree 50293fa6015d9cb739ee2668dc4281afd5b040dd
- Ruling R21: The result sentence's text spans ("₹100 in 2013 =", "in Dec 2025") get ids and calc.js updates them on every successful run (amount, from label, to label taken from the selected option's text) — the brief's wiring updates only the number, so after any input change the sentence would state the wrong amount or year beside the new figure — if wrong: a few lines in calc.js.
Task 9: HEAD tree 24406a06cc5987aef7c20f2c65ded3ceb82d1695
Task 9: review — spec ❌ (layout shift when result/rate empties; chart lacks caption what/unit/period); quality Needs fixes (layout shift; chart ₹177 annual average vs headline ₹180 Dec 2025 unexplained)
- Ruling R22: Promote the truncated disabled Index select ("CPI (MoSPI), 2013 c…", visible at 390 and 1280 in the controller's own look at the screenshots) to Important — a clipped label inside a four-field calculator reads as broken, against the owner's "professional calculator" requirement — if wrong: a shorter label.
Task 9: minor (deferred): run() DOM wiring has no automated test (browser checks only, T10 re-checks); `to` not in share URL; nav highlights Prices (no Tools entry); From 2025-09+ → To 2025 gives the order message (annual mean at mid-year)
Task 9: fix1 HEAD tree 47302a295e6452932c2ed8443ed7a0fc2c35e11a
Task 9: fix round 1/5 (3 addressed, 0 open — reserved result height (302.8/199.6 px in all states); chart unit + caption; Index label; trees 47302a2)
Task 9: minor (deferred): ~40 px dead space under the rate line on phones (cost of stable height); no chart tooltip on the calculator chart; .ccap has no CSS of its own
Task 9: complete (trees 50293fa..47302a2, review clean after fix round 1)
Task 10: BASE tree 47302a295e6452932c2ed8443ed7a0fc2c35e11a
Task 10: implementer aa61a1a (sonnet) dispatched with carry-overs (hidden .hbars, data-source credit, phone table caption, :has() fill)
Task 10: HEAD tree 51d847f648d32a3756259a942326a2ca7adbe8a7
Task 10: review — spec ❌ (checks print, never fail; images looked at on 2 of 4 pages; small-unit markers only synthetic); quality Needs fixes (no assertions; credit line orphans "BY 4.0"; calculator image headline ₹180 vs chart end ₹177)
- Ruling R23: Calculator chart share image: the headline uses the chart's own last point, so headline and end label agree: "₹100 in 2013 is worth ₹{annual 2025 avg} in 2025 prices" with the subtitle stating "Annual average prices, 2013–{last year}." — the page's result line (Dec 2025) stays as it is, the chart caption explains the difference on the page, but a shared image travels alone and must not show two results — if wrong: one string.
- Ruling R24: Small-unit leader markers stay covered by the synthetic CSS check plus a written note that no current leader is a small unit — the rule is CSS only and the data has no real case — if wrong: a marker could fail to highlight when a small unit leads; caught when it happens.
Task 10: fix1 HEAD tree 57bf64b6d233ca7ef96baba27e37568495b3f33b
Task 10: fix round 1/5 (4 addressed, 0 open — check_pages asserts and exits 1; credit unit unbreakable + balanced headlines; calculator image ₹177 headline; all images looked at; plus clipped bar label fixed; trees 57bf64b)
Task 10: minor (deferred): console filter drops any message containing "404" (could hide a missing asset); checks per key only if present; poorest MPI bars image mostly empty (sample data); final shots in scratchpad/shots6
Task 10: complete (trees 47302a2..57bf64b, review clean after fix round 1)
Task 11: BASE tree 57bf64b6d233ca7ef96baba27e37568495b3f33b
Task 11: HEAD tree 90041a88c07b4b152b4d2393fc4f0cd8da16ccb3
Task 11: review — spec compliant; Needs fixes (Important: map ring spec wrong; "no ad directly under a share strip" contradicted by page orders)
- Ruling R25: Keep the rule "no ad directly under a share strip" — it is the owner's 2026-12-17 decision and AdSense policy against placements that invite accidental clicks — and make it measurable: at least 48 px of clear space between the bottom of a share strip (incl. its open-menu trigger row) and the top of the next ad slot's "Advertisement" label. The doc states the rule this way; the final-review fix wave measures every strip→ad pair on all four pages at 390 and 1280 and adjusts the .ad top margin if any is under 48 px — the pages place ads after charts with strips, so the rule needs a number, not removal — if wrong: a margin value.
Task 11: fix1 HEAD tree b8f353b352d608bc9c568a58f8a4354129f7bba5
Task 11: fix round 1/5 (5 addressed, 0 open — ring as rendered (INK override found by implementer); ad rule measurable (R25); hero breakpoints; #343434 named exception; ad counts flagged for owner; trees b8f353b)
Task 11: minor (deferred): brief's colour grep check fails literally because INK values are generated by palettes.make(), not typed
Task 11: complete (trees 57bf64b..b8f353b, review clean after fix round 1)
Final: MERGE_BASE tree 48101d7930ccb09c4d6a2a8b8b5b35a89a4f12ef (HEAD 9f1dbab), FINAL tree b8f353b352d608bc9c568a58f8a4354129f7bba5
Final review (opus): Ready with fixes — Important: R25 gap 32/40 px at 4 strip→ad pairs; GDP page has no links to the other pages + FAQ link to /economy/gsdp/ranking/; CSVs carry no credit; "dash = not published" false for Assam/Haryana; no summary number-match test. Fix-now triage: "10 largest" lede; MPI rank among 5 sample states; `to` in calc URL; amount cap; 404 console filter. Minors folded: rank year in GDP answer; coverage wording; "Top 10 states and UTs"; duplicate MPI banner sentence; calculator coverage note → latest-month note.
- Ruling R26: The calculator body note "Coverage: January 2013 to …" (from R3) is replaced by "Results use the latest month, {Mon YYYY}." — coverage is already in the method block; the latest-month fact explains the headline — if wrong: one note.
Final: fix wave dispatched (one subagent, full list)
Final: fix wave HEAD tree d2a2daae04569188d8c2ccdb60768a9c67130346
Final: fix wave re-review APPROVED (15/15 addressed, 59+5 tests, check_pages exit 0); out-of-scope: Atlas Gaps wording differs from ranking pages (both true); phone banner 5 lines (prototype only)
Task 12: artifact updated to version 1797599693-75b7 (index = GDP page; richest, poorest, calculator, iic.js, calc.js); todo + CLAUDE.md status updated
