# Income pages: build plan

**Goal:** 32 "Per capita income of {state}" pages, starting with Bihar on staging for the owner's review.

**Spec:** `docs/superpowers/specs/2026-12-27-income-pages-design.md` (approved by the owner 2026-12-27 with all four recommendations). Run in one session by Claude (native execution), tests first.

## Rulings made while planning

- **One switch releases pages:** `income.RELEASED` lists the states whose page is written. Facts and gate checks run in the tests for all 32 from the start, so a later batch is a one-line change plus review.
- **Middle state (dropped 2026-12-27: the owner found the median hard to understand; the chart now shows the neighbours and the highest state):** 32 is an even number, so there is no single middle state. The comparison uses the median, halfway between the 16th and 17th, and says so.
- **Neighbours** are a fixed table (`neighbours.py`), read off the Survey of India map and checked against it by a test. Puducherry also gets Andhra Pradesh and Kerala (Yanam, Mahe). Andaman and Nicobar Islands has no neighbour: its page compares the states next to it in rank.
- **Links to states without an income page yet** go to their GDP page.
- **A rank is shown only for a year in which all 32 have a figure**, so 2025-26 has none.
- **The robot cannot release a page:** it promotes `/data` only. New pages reach production through the owner's merge.

## Tasks

- [x] 1. Slim the trend chart markup (`trend.ts`, `share.js`): 3 KB less per state page, pictures equal to within 1/255 on the grid lines
- [x] 2. Pipeline: `neighbours.py`, `income.py`, and the `income` kind in `text.py`, `texts.py`, `gate.py`, `build.py`; tests for all 32
- [x] 3. Site: shared `StatePage.astro`, income route, chart, card, embed, sitemap, llms.txt, page checks
- [x] 4. Bihar GDP page links to its income page, and back
- [x] 5. Full checks: both builds, budget, page checks, Node and Python tests, browser checks; look at the page at 390 and 1280, light and dark
- [ ] 6. PR into staging, merge, **owner reviews Bihar**
- [ ] 7. Other 15 of batch 1 after approval: Uttar Pradesh, Gujarat, Maharashtra, Karnataka, Kerala, Haryana, West Bengal, Delhi (about 5,000 searches a month each), then seven of the 500 group chosen with the owner
- [ ] 8. Batch 2 about two weeks later, if Search Console shows no problem; then the two state-wise tables
