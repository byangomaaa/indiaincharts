# Todo

## Phase 1 part 3 Site — proof (built 2026-12-23; PR into staging pending)

Plan: `docs/superpowers/plans/2026-12-22-phase1-site.md`; spec: `docs/superpowers/specs/2026-12-22-phase1-site-design.md`. Full local run 2026-12-23 (staging build): pipeline 200 tests, ruff clean; Node 176 pass plain, 226 pass with `INDICHARTS_ENV=staging` (2 skipped); `page_checks` 44 pages (43 plus `/admin/`), 0 problems; budget max 96,161 bytes HTML+CSS, 37,721 bytes scripts; browser checks all passed.

Each new check made to fail once on a throwaway branch `proof/site-<check>` (PR into `staging`, closed, branch deleted):

| Check | How it was made to fail | Run id |
|---|---|---|
| Facts gate | Edited a summary number in `gsdp.py`; `tests` fails | run 51351785771 (PR #21): failed in tests: "summary[0]: number 99.9 is not in values" (facts also failed in build and pages) |
| Page checks | Added `style="color:red"` to `Footer.astro`; `build (staging)` fails | run 51351802313 (PR #22): failed in build (staging) and build (production): "inline style=\" attribute" on 42 pages (pages also failed: CSP blocked the inline style) |
| Links | Linked to `/economy/gsdp/nowhere/`; `build` fails | run 51351849133 (PR #23): failed in build (staging) and build (production): "href=\"/economy/gsdp/nowhere/\": no such file" |
| JSON-LD | Dropped `creator`; `build` fails | run 51351880033 (PR #24): failed in build (staging) and build (production): "Dataset needs creator" |
| Browser | Set a table `min-width:900px`; `pages` fails on sideways scroll | run 51354334825 (PR #25): failed in pages: "table 1 scrolls sideways (900 > 328)" (a plain min-width:900px on the table passed, run 51352998240: the table grew with it and its wrapper scrolled, a gap in the check). Gap closed: the check now also tests the wrapper. Plain `table{min-width:900px}` rerun: run 51357878046 (PR #29): failed in pages: "table 1 scrolls sideways (900 > 328)" |
| Lighthouse | Added a 400 KB blocking image above the fold; `pages` fails on LCP | run 51353062462 (PR #26): failed in pages: "Lighthouse best LCP 4121 ms (limit 1800 ms)" with a 414 KB noise PNG under the answer (also tripped the anchor-ad-band check) |
| Env-guard | Rendered `AdSlot` in production; `build (production)` fails | run 51354345907 (PR #27): failed in build (production): "production contains an ad box" |
| Media keep | Ran `media_assemble` with `liveManifest: null` in a test job; fails with "live manifest missing: refusing to drop old media files" | run 51354380532 (PR #28): failed in tests (temporary step): "live manifest missing: refusing to drop old media files" |

Lighthouse (best of the runs, mobile profile) and full-page heights (px) from `npm run check:browser`:

| Page | Best LCP (ms) | CLS | Height 360 | Height 390 | Height 1280 |
|---|---|---|---|---|---|
| /economy/gsdp/maharashtra/ | 1686 | 0 | 7779 | 7599 | 6179 |
| /economy/gsdp/assam/ | 1501 | 0 | 7561 | 7428 | 6121 |
| /economy/richest-state/ | 1501 | 0 | 7043 | 6948 | 5465 |
| /economy/poorest-state/ | 1681 | 0 | 7507 | 7221 | 5620 |
| /tools/inflation-calculator/ | 1201 | 0 | 3065 | 3040 | 2469 |
| / | 1201 | 0 | 3515 | 3436 | 1975 |
| /about/ | not measured | not measured | not measured | not measured | 891 |

- [ ] Open the PR into staging; run the 8 proofs; ask the owner about `pages` as a required check (branch protection).
- [ ] Owner review of `docs/review/2026-12-23.md`; fixes through the same PR.
- [ ] Release PR to `main` (owner): set `MEDIA_FIRST_DEPLOY=1` first, delete it after a green `deploy-production`.

**Launch:**
- [ ] When Cloudflare Web Analytics is switched on: allow its beacon in the CSP (`script-src` adds `https://static.cloudflareinsights.com`, `connect-src` adds `https://cloudflareinsights.com`; `infra/scripts/finalize.mjs` and the env-guard/page-check tests), and change the Privacy page from "Visits are not counted yet" to the present state.

**Before the next NITI or RBI manual load** (fix both first, or a new report is credited while the old values still show):
- [ ] The MPI survey years "2019-21" and the Uttar Pradesh id "9" are hard-coded (`pipeline/src/indicharts_pipeline/pages/ranking.py`; also `load.py` reads only period "2019-21" and `text.py` prints "NFHS-5, 2019-21"). Take them from the data.
- [ ] The RBI and NITI edition and publication date in source lines and notes come from the dataset's newest release (`load.py` `reference`/`published`, `text.py` `edition`), not from the release the shown values come from. Take them from each value's own release.

## Phase 1 part 2 Data pipeline — review (done 2026-12-22; real pass waits for CPI Dec 2026)

Plan: `docs/superpowers/plans/2026-12-21-phase1-data-pipeline.md`. Code in PR #15 (staging), released to main in PR #13 (owner). Independent whole-branch review: 1 critical + 6 important found, all fixed with failing-first tests (auto-merge setting was already on). Tests: pipeline 50, infra 55, site 4.

**First load** (2026-12-21): MoSPI 1,740 state values (identical to the December snapshot), CPI 156 + 23 months, linked CPI 167; RBI 112 values for Assam and Haryana (all 1,740 shared values agree with MoSPI within its whole-crore rounding); NITI 74 headcount values. Raw MoSPI answers on Releases `raw-mospi-*-2026-12-21-1835`. The first load held on three real MoSPI swings (Goa 2012-13 constant −15.4%; Mizoram and Goa 2014-15 current +31.2% / +33.1%), reviewed by the owner's merge of PR #13.

| Proof | Where | Result |
|---|---|---|
| Robot signs in as the App, nothing changed | run 51127166649 | "data: no source changed", 0 reminders |
| Promotion with equal data | run 51126919927 | "promote: data already equal" |
| Fail: unknown place name | run 51127457810 (proof/data-fail) | red at Refresh: "unknown place name 'Delhi'"; no PR, no Release; reminders still ran |
| Hold: 9.1% CPI revision | run 51127634041 → PR #16 | PR labelled `needs-review`, assigned to owner, reasons listed; closed and its Release deleted |
| No duplicate while a robot PR is open | run 51127876278 | "robot PR #16 is still open"; no new PR or Release |
| Reminder: RBI edition due | run 51128151490 → issue #17 | issue assigned to owner with download steps; closed as proof |
| Admin page staging-only | PR #15 build checks | finalize removes `admin/` in production; env-guard fails if present |

- [ ] **Pass end to end** (CPI Dec 2026, due ~12 Jan 2027): robot PR into staging merges itself → deploy-staging → live-check → promote PR into main merges itself → deploy-production. Record PR numbers and runs here.
- [ ] Owner: confirm GitHub emailed the failure of run 51127457810 and the reminder issue #17.
- [ ] Owner: delete the downloaded robot `.pem` file from Downloads (the key lives only in the `data-robot` environment).

Deferred (part 3 or later): credit lines need the source's release date, not the fetch date; "provisional" label on the latest NAS years; Assam/Haryana pages say "figures as compiled by MoSPI up to Aug 2025"; reminder issue closed before data arrives reopens next day; decimal comma would misparse (MoSPI uses none); NITI load prints "0 values cross-checked".

## Phase 1 part 1 Foundation — review (done 2026-12-21)

Plan: `docs/superpowers/plans/2026-12-19-phase1-foundation.md`. Deployed: staging (run 50855908256) and production (run 50856942258); first `live-check` after deploy 7/7 green (run 50857059389).

| Proof | Where | Result |
|---|---|---|
| `tests` fails | PR #5 | red: `assert '0.1.0' == '0.0.0'` |
| `build` fails | PR #6 | red at `npm run build` (Astro compile error) |
| `env-guard` fails: staging link in production | PR #7 | `build (production)` red: "production contains 'staging.indicharts.com'"; `build (staging)` green |
| `env-guard` fails: `workers_dev: true` | PR #8 | red: "infra/wrangler.media.json: workers_dev must be false" |
| `budget` fails | PR #9 | red: "big/index.html: HTML+CSS 100022 bytes (limit under 100000)" |
| `data-only` fails | PR #10 | red: "robot branch may change data/ only, but changes README.md" |
| Red PR can't merge | PR #5 | GitHub: BLOCKED |
| Direct push refused | `staging`, `main` | GH006 "Protected branch update failed" on both |
| `live-check` fails | run 50858194569 | red: "indicharts.com/: expected 200, got 302"; owner got GitHub's failure email |
| Rollback | PR #11 + run 50859055194 | staging showed "Rollback test"; rollback restored the 17:17 version; owner saw "Coming soon" again; text reverted by PR |

Proof PRs #5–#10 were closed without merging and their branches deleted. In the `build` proofs, the matrix cancels the sibling job once one fails; cancelled still blocks the merge.

## Owner review of the four pages: fix plan (2026-12-18, approved, done)
- [x] Short captions on all four pages: chart and map captions keep only "Data: {period}" and "Source: {short name}" (map adds "Boundaries: Survey of India"); full citation, updated date, next update and licence move to the source-and-method block (once per page)
- [x] Brand inside every chart: "IndiCharts" in small muted type in free space inside the map, trend, bars and calculator chart SVGs, so screenshots and crops keep it
- [x] Ranking tables without horizontal scroll: rank shown inside the value cell (e.g. "46.22 · 1"), so the table has 3 columns at 360 px
- [x] Calculator both ways: From and To accept any two dates; when To is earlier, the result is the value in the earlier year's prices ("₹100 in Dec 2025 = ₹55.57 in 2013"); same-date still an error; Python and JS parity tests updated
- [x] Checks: unit tests, number-match, browser checks (no table overflow at 360/390), look at every share image; GDP page stays under 100 KB
- [x] Update `docs/design-system.md` (caption rule, brand in charts, table rule, calculator), artifact, commit

- [x] Real NITI Aayog MPI (2019-21, Table 1, 37/37 values checked against the PDF) replaces the sample values
- [x] Owner question: figures inside large states on the map (approved 2026-12-18)

## Map labels: one figure inside each state where it fits (approved 2026-12-18, done)
- [x] Build-time fit test per state (largest clear area inside the shape vs label size at phone width); label only where it fits; desktop may show a few more
- [x] Short numbers, unit in the legend (GDP "46.2", income "6.5L", poverty "33.8"); contrast by shade; highlighted state readable
- [x] Ranking pages: labels switch with the measure (CSS only); share images show only the selected measure's labels
- [x] Tests (fit, values match model, no overlap with markers or brand), browser checks, look at every map at 360/390/1280 light and dark; GDP page under 100 KB
- [x] Design-system note, artifact, commit and push

- [ ] Watch: GDP page is 98,840 B (1.2 KB under the 100 KB limit); the old colour-*.html option pages would exceed it if rebuilt with labels (not in the artifact)

## Cluster 1, wave 1: build plan (approved 2026-12-17)

Goal: about 69 pages live on staging, every one passing the quality gate, then promoted to production after the owner's review. Pages: 4 rankings (richest state, poorest state, state-wise GDP, state-wise per capita income), 32 × GDP of {state}, 32 × per capita income of {state}, and the inflation calculator. Build order inside the wave follows the teardown: rankings, then per capita income, then GDP, then the calculator.

### A. Close Phase 0
- [x] Update `docs/design-system.md` with the Atlas decisions: ink and one red, share strip, one ₹ figure per image, findings as headings, self-hosted font, ad slots
- [x] Prototype the two new templates for owner review: the ranking page ("richest state in India", with the poorest-state variant showing per capita income plus MPI as a labelled second measure) and the calculator page
- [ ] Owner merges PR #1 into `staging`

### B. Owner inputs (can run in parallel)
- [ ] Review the four prototype pages in the artifact (GDP of Maharashtra, richest state, poorest state, inflation calculator)
- [ ] Decide the ad set-up for Phase 1 (`docs/decisions.md`, 2026-12-18): fixed-size in-content units; anchor via Auto ads overlay only; sidebar non-sticky or Google side rail; in-content slots on ranking (2) and calculator (1) pages
- [ ] Approve committing the wave 1 page-design work
- [x] Storage: start without R2; media on `media.indicharts.com` (second Pages project) from day one; R2 later by re-pointing that hostname (owner, 2026-12-17)
- [ ] Download the NITI Aayog MPI report into `pipeline/manual/niti/` and paste the site's copyright text (the site blocks automated access)
- [ ] Confirm the domain is registered and the Cloudflare account exists, with two-factor authentication on GitHub, Cloudflare and the registrar

### C. Foundation (CLAUDE.md §11: environments and CI first)
- [ ] Repo layout: `/pipeline` (Python, uv, Polars/DuckDB, pytest) and `/site` (Astro, TypeScript, pnpm); pinned versions; Dependabot and secret scanning
- [ ] Environments: Cloudflare Pages for staging (Cloudflare Access, noindex header, disallow-all robots.txt) and production; branch protection on `main` and `staging`; failure alerts by email
- [ ] CI checks: unit tests, data validation, summary number-match, link checker, structured-data check, performance budget, staging-is-noindex, production-has-no-staging-URLs
- [ ] Geography master: LGD codes for the 36 states and UTs, with aliases across sources (incl. "Keralam", "Jammu & Kashmir"); unmatched names fail the run

### D. Data pipeline (snapshot → validate → normalise)
- [ ] MoSPI NAS fetcher (GSDP, per capita NSDP and growth rates; codes 23, 25, 26, 28) with raw snapshots and release records
- [ ] RBI Handbook parser for Assam and Haryana; test that values shared with MoSPI match exactly (435/435 today); label the source on those pages
- [ ] NITI Aayog MPI (manual upload): state headcount ratios, checked against the PDF
- [ ] Calculator series: MoSPI CPI (from 2013), CPI-AL/RL (from 1999), CPI-IW (Labour Bureau, credit), WPI (from 1953-54, labelled wholesale); base-year linking documented and tested
- [ ] Validation: schema, units, completeness by year, jumps beyond thresholds flagged for review

### E. Site
- [ ] Astro skeleton: layout, header, footer, legal pages (About, Contact, Privacy, Terms, Methodology, Corrections)
- [ ] Port the Atlas template from the Python prototype: build-time SVG charts and map, the share strip, `iic.js`, ad slots
- [ ] Templates: state metric page (GDP, per capita income), ranking page, calculator tool page
- [ ] Summaries from computed facts with the number-match test; at least 3 page-specific facts per page
- [ ] Build-time share card (1200×675) per page as og:image
- [ ] JSON-LD (Dataset, BreadcrumbList, Organization), sitemaps by type, canonical URLs, llms.txt, robots.txt allowing AI crawlers
- [ ] Quality gate per page and a weekly review list `docs/review/<date>.md`

### F. Verify and launch
- [ ] All wave 1 pages build on staging; CI green; Lighthouse on sample pages within budget (LCP < 1.8 s, CLS < 0.05, JS < 50 KB)
- [ ] Owner reviews the pages on staging, then promotion to production; Search Console and Bing Webmaster Tools set up; IndexNow

## Prototype page: design options (started 2026-12-16)

Goal: give the owner 4 clearly different design directions for the same "GDP of Maharashtra" page, all built from the same real data, all meeting the page anatomy (CLAUDE.md §6.2) and the performance budget, so the owner can pick one (or mix) before `docs/design-system.md` is written.

- [x] Research popular design skills (skills.sh) and install the useful ones after review: frontend-design (Anthropic), design-taste-frontend, web-design-guidelines (Vercel), better-typography, data-visualization
- [x] Extract the data model from `site/prototype/build_gsdp_page.py` into `site/prototype/gsdp_model.py`; the old page must rebuild identically (diff check)
- [x] Design plan per option (palette, type, layout, the one memorable element), reviewed against the "generic default" list before coding
- [x] Validate each chart palette with the dataviz validator (light + dark where offered)
- [x] Build options A–D into `site/prototype/options/` + an index page comparing them (with the current design as the baseline)
- [x] Add the teardown's new blocks to every option: "why figures differ" box, labelled budget-projection card (figure marked unverified), rank box
- [x] Verify: screenshots at 390 px and 1280 px for each option, number-match check passes, HTML+CSS size under 100 KB, no layout shift from ad slots
- [x] Owner review: pick a direction → Atlas pages + Poster share card (2026-12-16)
- [x] `docs/design-system.md` written from the chosen options
- [x] Boundary source and licence check → Survey of India OVSF/1M/7 (`docs/licences/india-boundaries.md`)
- [x] Map processing (`pipeline/geo/india_map.py`, standard library) and renderer with tile-map fallback; tested on synthetic geometry
- [x] Owner tried the SoI portal (2026-12-16): M/7 not offered, M/6 Download returned the product page (.aspx), no ZIP. NIC Bharat Maps not responding
- [x] Interim: ramSeraph mirror of the SoI state file (`data/raw/boundaries/2026-12-16/ramseraph-soi/`, git-ignored, hashes in `docs/licences/india-boundaries.md`)
- [x] Processed: 36 units + 4 inter-state dispute areas (drawn in neutral grey), LGD codes, full J&K/Ladakh/Arunachal extent (to 37.09° N); map 31.8 KB at 0.9 px tolerance; Maharashtra outlined with surface halo + ochre ring; screenshots phone light + desktop dark; verify.py clean; Atlas page 84.4 KB (budget 100 KB)
- [x] Owner approved the mirror for the live site (2026-12-16)
- [x] Colour research (2026-12-17): data-journalism colour systems, Indian publishers to avoid, Indian pigment references
- [x] Atlas made palette-driven (`a_atlas.page(palette)`); `colours.py` builds five OKLCH-generated options + current, `colours.html` compares them; text contrast solved per token; series and map ramps pass the dataviz validator (miniature's three-hue ramp fails "one hue" by design); phone light/dark sheets and desktop charts checked; no overflow or console errors
- [x] Owner picked **Ink and one red** (2026-12-17), with a cool newsprint-grey page, the Poster card layout recoloured ink and red, and the recommended ad plan
- [x] Critique of the ink page (Impeccable, dual-agent): 26/40, 25 findings; saved in `.impeccable/critique/`

## Atlas, ink and one red: fix pass (started 2026-12-17)

Owner: fix P1 + P2; HTML only where possible; one share/download control per picture with platform sizes; shares must bring traffic back and resist cropping; ads 3 in-content on phone + sticky sidebar ad on desktop ("ads are our only revenue"; zero-cost model).

- [x] Palettes into `palettes.py`; Atlas defaults to ink: page `#f1f1ef`, ink links and buttons, red only for the page's state (map, bar, card), grey dashed second line, dark masthead with a rule (F1, F2, F16, F23)
- [x] Map: hatched "no data", HTML legend with 5 labelled ranges and the year in its title, correct screen-reader label (F6, F7, F8, F20)
- [x] Facts strip → three-line "where the state stands" ledger with a year on every label; no repeats (F4, F5, F11)
- [x] Remove left-stripe cards; budget projection as a hairline box; "Figures you may see" + budget right after the summary; sidebar = contents + sticky ad (desktop only) (F3, F10, F15)
- [x] Share card = Poster layout in ink and red: portrait on phone, landscape on desktop; site address directly under the big number (anti-crop) (F12, F24)
- [x] One "Share or download" control per picture (map, card, trend, ranking, table): portrait 1080×1350, landscape 1200×675, story 1080×1920, share sheet, copy link; embed and CSV where they apply (prototype: menu works, export is a placeholder) (F21)
- [x] Ads: after trend chart, after table, after "Figures you may see"; desktop sidebar 300×600 sticky; each labelled "Advertisement", fixed height
- [x] Table on phones: frozen year column, edge fade, visible sort marks (F9); 44 px touch targets; small theme icon (F13, F14); even x-axis ticks; no duplicate legend (F17, F18); one term "income per person" (F19); `text-wrap: pretty` (F25)
- [x] Verify: build, phone + desktop light/dark screenshots, overflow/console/tooltip/sort, detector re-run, page weight ≤ 100 KB; update the artifact
- [x] Proposal for the owner: how share images are made (build time vs in the browser) and stored — zero cost
- [x] After owner approval of the look: `docs/design-system.md` tokens and components; self-host Anek (F22)
- [ ] **Owner:** review the page, share logos and ad placements on the prototype (share images: hybrid, decided 2026-12-17)
- [ ] Phase 1 template: data-driven variety per state ("what stands out" facts, charts that appear only when they say something, state-specific data-gap notes) + a uniqueness check in the quality gate

## Share icons on pictures, hybrid images, first-sight ads (started 2026-12-17)

Owner: hybrid share images; replace the big button with platform logos sitting on each picture (hover text); Instagram icon shares to Instagram; worried that no ad shows at first sight.

- [x] Record the hybrid decision (one 1200×675 card per page built and stored; other sizes made in the visitor's browser)
- [x] Icon bar at the top-right corner of every picture: WhatsApp, Instagram, LinkedIn, X, Facebook, Download (sizes, copy link, embed/CSV). Logos from Simple Icons (CC0), one sprite; hover/focus text; real links for LinkedIn/X/Facebook/WhatsApp that work without JS
- [x] In-browser image maker: map, card, trend, ranking, table → PNG at 1080×1350 / 1200×675 / 1080×1920 with title, address (top and bottom, anti-crop) and source credit; phone share sheet for WhatsApp/Instagram, download elsewhere
- [x] Page script into an external cached file so the page stays under 100 KB
- [x] Ads at first sight: phone anchor ad (AdSense overlay format); desktop sidebar starts at the top of the page; first in-content slot moved up to after "Where the state stands"
- [x] Verify: build, sizes, phone + desktop screenshots, the PNGs themselves, no overflow/console errors; artifact update
- [ ] Re-run the critique and compare with 26/40

## Critique fix pass: all P1 + P2, share strip, findings on charts (started 2026-12-17)

Owner decisions (2026-12-17): keep sharing on every picture but make it friendlier and distinctive; differentiate from Google's AI answer and feed it; one ₹ GDP figure for the state per shared image (compare by rank/ratio); link shares option C (map and ranking share the ranking page); cut white space; the artifact holds only this design.

- [x] Share strip under each picture, inside its frame: plain-text actions on the left (Copy link, Embed, CSV), 4 logos (WhatsApp, Instagram, LinkedIn, X) + download on the right; Facebook and the image sizes in the download menu; 44 px targets, 4 px gaps, ink2 at rest (F4, F5, F6, F7, F9)
- [x] Option C links: map and ranking → /economy/gsdp/ranking/; card, trend, table → this page; og:image + twitter:card tags (F3)
- [x] Findings on charts: trend title states the multiple, values at line ends, 2020-21 dip marked; ranking title states the ratio; share-image titles are findings; legend unit (F15, F16)
- [x] Card: no second ₹ figure for the state (bars by rank, ratio in the claim); larger small text on the portrait card (F1, F25)
- [x] "Cite this page" line with the quotable sentence (feeds AI answers and journalists)
- [x] Phone first screen shows the red state above the anchor ad; anchor ad stays at first sight (state clears it); first in-content ad after the trend chart (F2, F14)
- [x] Share menu above the anchor ad and opening upward near the bottom; Escape returns focus; disclosure semantics; error messages; "Copied" only on success; instant "Preparing picture…"; Instagram on desktop explains first; toasts timed to length (F8, F10, F11, F12, F24)
- [x] Map: tap a state to see its value; trend tooltip closes on outside tap or scroll (F13)
- [x] White space: desktop hero gap (ledger beside the map), tighter section spacing, method list stacked on phones (F17, F19)
- [x] Self-host Anek Latin (latin subsets) so images embed it from our own server (F11, F22, F23)
- [x] Verify (build, sizes, screenshots phone/desktop light/dark, 15 images, menu vs anchor, keyboard), artifact = this page only, decisions + design rules recorded

### Review (2026-12-17, critique fix pass)
- Checked over a local web server with headless Chrome, phone (390×844) and desktop (1280×800), light and dark: no overflow, no console errors (only the prototype's missing favicon). All 5 strips fit on screen with 5 icons each; smallest target 42.4 px (the copy-link text button), icons 44 px. Map and ranking link to `/economy/gsdp/ranking/`, the rest to the page's `#fragment`. Trend tooltip opens and closes on an outside tap; map tap shows "Karnataka: ₹29.06 lakh crore, rank 4 (2024-25)"; table sort works. Share menu opened near the anchor ad: every item on screen and clickable; Escape returns focus to the download button. Images: 15/15 (desktop) and 5/5 (phone) at exact pixel sizes, all looked at. Instagram on desktop explains first; LinkedIn opens with the ranking URL.
- First screen: the red state is fully above the anchor ad at 390×844 (state bottom 648, ad top 774) and 360×740 (648 vs 731), with the prototype banner hidden as in production. Desktop: the sidebar ad is 62% visible at 1280×800; page height 6,597 px (the rail no longer stretches the grid).
- Fixed during checking: the card caption ran off the card; the map's share strip sat between the map and its legend; on phones the strip's copy icon crowded the logos; story-size images left the lower half empty and put the brand under Instagram's top bar (now kept clear of Instagram's top and bottom bars, with the drawing centred and the ranking bars enlarged).
- Sizes: `a-atlas.html` 99,442 bytes (budget 100 KB, very little room left); `iic.js` 26.0 KB; font 64 KB.
- Not verified: real phones (share sheet, Instagram hand-off); the artifact viewer's sandbox (the font is fetched from the same origin there).

### Review (2026-12-17, share logos and first-sight ads)
- Built: logos on every picture; the image maker in `iic.js` (external, 19.9 KB) draws 15 images (5 pictures × 3 sizes), all checked at exact pixel size and looked at; page font embedded in the images; address under the title and again inside each picture. `a-atlas.html` 96.5 KB (was 99.9 KB before trimming the card SVG). Phone and desktop, light and dark: no overflow, no console errors; first sight: phone anchor ad 100% visible, desktop sidebar ad 69% visible at 1366×768.
- Bugs found and fixed while checking: icon path rounding broke packed arc flags (pixel-compared all five logos after the fix: 0 differing pixels); the table wrapper widened the phone page; the desktop hero dropped below the sidebar (CSS order); the map legend overflowed into the sidebar; the landscape images' address ran into the chart.
- Not verified: real phones (the WhatsApp/Instagram share sheet path needs a real Android/iPhone; headless Chrome has no share sheet).

### Review (2026-12-17, ink fix pass)
- Built `a-atlas.html` in ink and one red: 95.9 KB (budget 100 KB). Phone and desktop, light and dark: no overflow, no console errors, tooltip, sort and share menus work (menu stays on screen at 390 px). Detector: the cream-background finding is gone; 3 remaining flags are false positives (share card's own background; the hatched "no data" swatch).
- Not done in this pass: self-hosted font (F22), share image export (placeholder until the owner picks the approach).

- [ ] Design-tool findings to fix with the chosen palette: thick top border on the rank box and left stripe on the budget note read as generic AI patterns

## Review (2026-12-16, design options)

- Built: `site/prototype/options/` (A Atlas, B Almanac, C Poster, D Pocket, `index.html` comparison; `python3 site/prototype/options/build_all.py`). Shared data in `site/prototype/gsdp_model.py`; the October page rebuilds byte-identically from it.
- Verified with headless Chrome (true 390 px phone viewport and 1280 px): no horizontal overflow, no console errors, chart tooltip, table sort and D's tabs work; HTML+CSS 42–54 KB per page (budget 100 KB). Palettes pass the dataviz validator (A and D in light and dark).
- Fixed along the way (also present in the October page): charts were drawn at 720 px and shrunk on phones (labels ~6 px), now a phone-sized and a desktop chart; y-axis ran to 100 with data at 51 (nice-max steps added).
- Not verified: real-device rendering (iPhone Safari, Android Chrome); Lighthouse/CWV scores; the budget projection figure (PRS-cited, marked unverified on the pages).
- Published privately for phone review: https://claude.ai/artifact/9HLPEY47oUzB7eyrboEsAB

## Competition teardown before building pages (started 2026-12-14)

Goal: know, page by page, what ranks today for Cluster 1 (state economy) and Cluster 2 (mandi prices), and write a "how we beat it" spec for each page type before building anything.

- [x] Owner checklist for Google India results (15 queries, phone): `docs/review/2026-12-google-india-check.md`
- [x] Authority proxy: Tranco top-1M list (re-downloaded 15 Dec 2026 to `data/raw/tranco/2026-12-15/`, git-ignored)
- [x] Teardown A: state pages ("gdp of {state}", "per capita income of {state}", "{state} economy"): top 5 pages each
- [x] Teardown B: ranking pages ("richest/poorest state", "state wise per capita income", "state wise gdp") and the inflation calculator
- [x] Teardown C: mandi pages (crop "rate today", named market "mandi bhav today", crop × state)
- [x] Synthesis: `docs/competition-teardown.md`, with a "beat this" spec per page type, revised winnability and the first pages to build
- [~] Merge in the owner's Google India findings, then re-rank Cluster 1 and 2 and update `docs/seo-opportunity.md` (8 of 15 queries checked on 16 Dec: all of Cluster 1 except 'inflation calculator rupee' ('…india' done instead); mandi queries 9–15 still open; scores re-ranked and a pointer section added; refresh click ceilings when the other 14 are in)

Verification: every claim about a competitor page cites its URL and what was observed. Figures for page speed and authority name their source (PageSpeed Insights, Tranco). Anything inferred rather than observed is marked as such.

## Review (2026-12-15)

- Three teardown agents covered 15 queries (~75 page-one results); details in `docs/competition/A.md`, `B.md`, `C.md`; summary, revised scores, specs and decisions in `docs/competition-teardown.md`.
- Verified by me: MoSPI figures quoted in A (Maharashtra, MP, West Bengal, Bihar; Assam and Haryana absent) match `data/raw/prototype/nas-state-2011-12.csv`; mandi feed coverage checked on the full 15 Dec feed (17,267 rows; Neemuch 35 rows, Maharashtra cotton 30 markets, turmeric 8 markets, 0 rows breaking min ≤ modal ≤ max).
- Not verified: competitor details on pages that blocked automated reading (marked "snippet" in the files); Google India positions for 14 of 15 queries; structured data on most pages.
- Incident: the scratchpad was wiped mid-task; outputs moved into the repo (lesson recorded).

## Licence checks approved 2026-12-15

- [x] Git-ignore owner screenshot folders (`docs/review/google-india-*/`)
- [x] State budget / economic survey documents → `docs/licences/state-budgets.md`
- [x] RBI Handbook of Statistics on Indian States + State Finances → `docs/licences/rbi.md`
- [x] Labour Bureau CPI-IW (+ CPI base-year check, WPI terms) → `docs/licences/labour-bureau.md`
- [x] Save evidence copies of each terms page to `docs/licences/evidence/2026-12-15/` and verify the quoted wording against them
- [x] Update CLAUDE.md §3 source table, decisions.md status, and the teardown doc

Verification: every quoted term matches the saved evidence copy word for word; any page that could not be fetched is listed as such.

### Review (2026-12-16)
- Records: `docs/licences/state-budgets.md`, `rbi.md`, `labour-bureau.md`. Evidence in `docs/licences/evidence/2026-12-15/` (checksums verified); full copies of pages whose terms restrict reproduction kept in `data/raw/licence-evidence/2026-12-15/`.
- Verified by me against saved copies: every state's reuse wording (WB "Kolkata" heading is an HTML comment, not page content), RBI reproduction and linking clauses, Labour Bureau old and new wording, MoSPI CPI 2024=100 base and linking factor 0.5267.
- Not verified: WPI data.gov.in resource IDs and years; the five state GSDP figures that rely on PRS; the DBIE disclaimer (needs a browser screenshot).

### Review (2026-12-18, wave 1 page designs, subagent-driven)
- Built: ranking pages (richest, poorest; two-measure map/bars switch), inflation calculator (MoSPI CPI Jan 2013–Dec 2025; Python model + calc.js with shared test cases), professional text standard on the GDP page, shared page shell, browser checks that fail loudly, `docs/design-system.md` rewritten from the built pages.
- 11 tasks, each with its own review and fix rounds; final whole-branch review (15 findings) fixed in one wave and re-reviewed clean.
- Tests: 59 Python + 5 node, all pass; `check_pages.py` exits 0 on all four pages. Sizes: GDP 99,335 B (665 B headroom), richest 86,801 B, poorest 87,687 B, calculator 41,885 B; JS 32.7 KB.
- Notable catches: JS/Python rounding mismatch (₹0.01) and a sign bug on negative rates; stale result sentence; layout shift in the calculator; two ₹ results in one share image; false "not published" wording for Assam/Haryana; CSVs without credit; ads 32–40 px under share strips (now ≥48 px).
- Rulings R1–R26 in the SDD ledger (`.superpowers/sdd/2026-12-17-wave1-page-designs/progress.md`, git-ignored until the commit).

## Design polish — four owner-approved changes (2026-12-24)

Owner approved after the design self-assessment; change 3 on phones and desktop. Branch `feature/site-polish`.

- [x] 1. Own red state ringed so it reads without colour (state maps: thicker ring; ranking maps: ring on each measure's leader)
- [x] 2. Year table compact at ≥640 px (growth beside the value)
- [x] 3. Ranking table: first 10 rows + "Show all {n} states and UTs" (all rows stay in the HTML; no-JS shows all)
- [x] 4. Summary paragraphs closer together
- [x] Verify: unit + build + page/budget/browser checks, shots looked at; task review; PR into staging; merge when green

### Review (2026-12-24)
- Ring: state maps 2.5-unit ink ring + wider halo; ranking maps ring the checked measure's leader above its neighbours. Year table rows 66 → 46 px at 1280 (one-line floor). Ranking table clipped to 10 rows from first paint (CSS under `scripting: enabled`), "Show all 36 states and UTs" / "Show fewer"; no-JS shows all rows. Summary gap 30 → 10 px.
- Also fixed: year-table caption now says "with" (true at every width); share pictures lay the text column out from measured heights (the Maharashtra/Assam 1200×675 map pictures had rule lines through the headline and address); a browser check now draws 84 pictures and fails on any overlap.
- Checks: pipeline 227, infra 139, site unit 59 + env-gated 269 (staging) / 220 (production), page_checks 44/43 pages 0 problems, browser checks pass; max page 89,202 bytes; LCP ≈1,053 ms; CLS 0. Task review: spec ✅, approved; fix round re-review: 3/3 addressed.
- Deferred: printing a ranking page prints 10 rows; the 1080×1920 table picture cuts the third column header to two lines (pre-existing); no-JS hover outline on the ranking leader sits under its ring.

## Release: Phase 1 part 3 to production (2026-12-25)

- [x] `MEDIA_FIRST_DEPLOY=1` set (owner asked Claude to set it), release PR #34 (staging → main) with all rulings and deferred minors; checks green
- [x] Owner merged #34; deploy-production 51793530961 green; live-check 51793632140 green
- [x] Verified: media.indicharts.com/manifest.json 200 with 103 files; indicharts.com 302 to the Access login; www 301 to indicharts.com
- [x] `MEDIA_FIRST_DEPLOY` deleted

## Launch (started 2026-12-25)

Order: things the public site needs first, then open it, then tell search engines. Owner does dashboard steps one at a time; Claude does code and checks.

- [x] 1. Email Routing: contact@indicharts.com forwards to the owner's inbox (dashboard); test mail arrives — done 2026-12-25 (MX + SPF live; first mail landed in spam, owner adds a Gmail filter)
- [x] 2. Web Analytics: site added in Cloudflare (JS snippet); beacon on production pages only, allowed in the CSP (script-src static.cloudflareinsights.com, connect-src cloudflareinsights.com), Privacy page updated (#36) — released 2026-12-26 (PR #40, deploy-production 51963416253, live-check 51963502255)
- [x] 3. AI crawlers — done 2026-12-26: AI Crawler and Agent access policies Allow for Search, Training and Agents (and every personal agent); Bot Preference Sync (Cloudflare lines prepended to robots.txt) off; Bot fight mode and AI Labyrinth off; content signals not set. Live robots.txt is ours unchanged (all allowed, sitemap); llms.txt 200; GPTBot, ClaudeBot and Googlebot get 200. media.indicharts.com has no robots.txt of its own, so Cloudflare serves its default (a comment, no rules): left as is
- [x] 4. Access lock removed — done 2026-12-26: owner deleted the "Production site" Access application ("Staging site" kept); `PRODUCTION_LOCKED=false`; live-check 51969623062 green (staging locked, indicharts.com open, www redirect, media, workers.dev not ours); home, state page, robots.txt, llms.txt, sitemap-index.xml all 200, no noindex, beacon present
- [x] 5. Search Console and Bing — done 2026-12-26: domain property verified (DNS TXT record, keep it in place), sitemap-index.xml submitted (Success), indexing requested by the owner for home, richest, poorest, calculator, Maharashtra, Uttar Pradesh and Tamil Nadu; Bing Webmaster Tools imported from Search Console, sitemap Success. All 42 sitemap addresses return 200
- [ ] Check in Search Console after about a week: discovered pages (expected 42), indexed pages, any errors
- [x] IndexNow built 2026-12-27 (`infra/scripts/indexnow.mjs`): after each production deploy, announces the pages whose "Last updated" changed
- [x] `node infra/scripts/indexnow.mjs all` run once 2026-12-27 after release #45: 42 pages announced, answer 202

## Before the next yearly GDP release (expected mid-2027)

- [x] Done 2026-12-27 with the income pages (about 3 KB off the trend chart markup; largest production build page 91,036 bytes). Slim the state pages by 2–3 KB (largest page 93,956 bytes vs the 94,000 headroom guard; a data year adds ~830 bytes). Owner approved the 6,000 guard on 2026-12-26 on this condition. Ideas: map label markup, table markup, promo CSS.

## Pulse promo redesign: Ink (owner approved 2026-12-26)

Owner chose direction 1 "Ink" from `site/prototype/promo-options/` and approved the short copy (headline with one highlighted phrase, one short line, three tags).

- [x] Tests first: new wording (h: plain + highlighted part, b: one line, t: three tags), structure (em, tag list, screenshot beside the copy, QR + "Get the app" in the wide in-content promo, no QR in the sidebar), Ink colours
- [x] `strings/promo.ts`, `Promo.astro`, `promo.css`, QR route for all five variants
- [x] Browser checks: reserved sizes still exact (300 / 280 / 300×600), nothing outside the box, call to action by device; screenshots at 360, 390, 1280, light and dark
- [x] Budget: max page stays under 94,000 bytes
- [x] Docs: `docs/design-system.md` "House promo (Pulse)", `docs/decisions.md`
- [x] PR into staging, checks green, merge, deploy, look at staging (#39, deploy-staging 51962113818, live-check green)
- [x] Released to production with #36 and #37 (PR #40, owner merged 2026-12-26; deploy-production 51963416253, live-check 51963502255); comparison page and merged branches deleted

**Review (2026-12-26):** staging: page checks 0 problems, 293 tests pass, browser checks pass (exact 300 / 280 / 300×600, 320 px and 115 % text, call to action per device, CLS 0); production: 244 tests pass, largest page 93,956 bytes. Two findings while building: the screenshot's width and height attributes gave it an aspect ratio that still sized the rows (fixed with `aspect-ratio:auto`), and on state pages at 1280 px the content column is about 740 px, not 1090, so the three-column layout follows the box's width (container query), not the screen's.

## Income pages: "per capita income of {state}" (owner approved 2026-12-27)

Plan: `docs/superpowers/plans/2026-12-27-income-pages.md`. `income.RELEASED` in the pipeline is the one switch that decides which pages are built.

- [x] Trend chart markup slimmed; pipeline facts, wording and gate for all 32; shared state page; Bihar page
- [x] Trial build of all 32 in production mode: page checks 0 problems, largest income page 92,647 bytes (Uttar Pradesh)
- [x] Checks: pipeline 235 tests, staging and production builds, page checks 0 problems, browser checks; looked at 390 and 1280, light and dark, and the share pictures
- [x] Owner reviewed Bihar on staging and approved it 2026-12-27, after three changes (#47: neighbours instead of the median, links near the top, map leads to income pages)
- [x] All 32 pages built for staging (owner: "you can build all the pages if you want"); 1,374 table figures recomputed from the raw tables, 0 mismatches; every page looked over by script at 360 and 1280 px
- [x] Released to production 2026-12-27 (PR #49, deploy-production 52120400865, live-check 52120512035; IndexNow announced 32 pages; all 74 sitemap addresses answer 200)

## State-wise tables (started 2026-12-27)

Plan: `docs/superpowers/plans/2026-12-27-statewise-tables.md`. `/economy/gsdp/ranking/` and `/economy/per-capita-income/ranking/`.

- [x] Pipeline: `pages/statewise.py`, new kind in text, texts, gate, build; every table and CSV figure tested against the raw tables
- [x] Site: `StatewisePage.astro`, two routes, card, sitemap, llms.txt, links from home, the explore line, ranking and state pages
- [x] Share picture of a wide table draws its first six columns; long names in bar pictures take two lines (one ran off the story image)
- [x] Checks: 242 pipeline tests; staging 304 and production 251 site tests; page checks 0 problems; browser checks; looked at 390 and 1280, light and dark
- [x] Owner approved both pages 2026-12-27; released to production the same day (PR #51, deploy-production 52128683199, live-check 52128773297; IndexNow announced 2 pages; all 76 sitemap addresses answer 200)
- [ ] About 2027-01-02: check indexing in Search Console (Pages report)

## Search Console: missing field "license" (2026-12-27)

- [x] `license` on every content page's `Dataset`, pointing to the Terms page (`docs/decisions.md`); `page_checks` requires it
- [x] Checks: 242 pipeline tests; staging 304 and production 251 site tests; page checks 0 problems; the field is on all 69 content pages in both builds
- [x] Released to production 2026-12-27 (PR #54, deploy-production 52132404717, live-check 52132500527). Live site against the new build before the merge: only the `license` field differs on 69 pages, 8 pages identical; after it: all 77 identical
- [x] Owner started **Validate fix** in Search Console 2026-12-27 (34 affected pages listed)
- [ ] Google's validation result (email to the owner; days to about two weeks). If it fails, check the page it names

## GDP base year of India (owner approved the draft 2026-12-28)

- [x] Status file for all 36 states and union territories; facts, wording and gate; page, card, map, change bars, CSV
- [x] Links from home, methodology, state-wise GDP and every state GDP page
- [x] Checks, merge into staging (#61), release to production 2026-12-28 (PR #62, deploy-production 52320576129, live-check 52320751327; IndexNow announced 1 page; all 78 live pages equal the build)
- [ ] Each month: check the states' websites again (`docs/runbook.md`, Data robot)
