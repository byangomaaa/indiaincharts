# State-wise tables: plan

Two pages of the approved first cluster (owner, 2026-12-17 and 2026-12-27: "start the state-wise tables").

| Page | Address | Searches (Planner, a month) |
|---|---|---|
| State-wise GDP of India | `/economy/gsdp/ranking/` | about 5,000 |
| State-wise per capita income of India | `/economy/per-capita-income/ranking/` | about 5,000 |

Addresses follow the brief's pattern (CLAUDE.md 6.1). No new data, source or licence.

## What makes them different from the richest and poorest pages

Those pages answer "who is first". These give **every state in every year from 2011-12**, and what changed: growth after inflation, the share of the five largest, the biggest rise and fall in rank.

## Page, top to bottom

Answer · map (states link to their page on the same measure) · three key figures · **the state × year table, all rows open** · ten fastest-growing (real, a year) · summary · method · related · list of states. CSV: one row per state and year, at both prices, with rank.

## Rulings

- **Jammu and Kashmir** is in the table and ranks, but not in growth or rank-change comparisons: figures before 2019-20 include Ladakh.
- **Combined GSDP** of the 32 is never called India's GDP.
- **2025-26** is shown where a figure exists; ranks use 2024-25, the latest year with all 32.
- Plain words only (lesson of 2026-12-27): no "median", "CAGR" or similar.
- "All 32 ranked" on state pages, and the map's share link, now lead to the table of the same measure.

## Tasks

- [x] Pipeline: `statewise.py`, new kind in text, texts, gate, build; tests against the raw values
- [x] Site: `StatewisePage.astro`, two routes, card, sitemap, llms.txt, promo variant, links from home and the explore line
- [x] Checks: both builds, browser checks on both pages, look at 390 and 1280, light and dark, share pictures
- [x] PR into staging (#50); owner approved; released with #51
