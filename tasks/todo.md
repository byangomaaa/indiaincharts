# Todo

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
