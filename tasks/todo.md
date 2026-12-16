# Todo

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
- [ ] Colour scheme: owner finds the current palette generic ("AI slop"); research and present options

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
