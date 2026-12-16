# Design system

Owner decision 2026-12-16 (`decisions.md`): pages use the **Atlas** style; share images use the **Poster** card. Reference builds: `site/prototype/options/a-atlas.html` (page) and `c-poster.html` (card). This file is the contract for the Astro build. When code and this file disagree, fix one of them in the same change.

## Principles

1. **The answer first.** H1 is the query; the next line is the number, its year, its unit and its source.
2. **One picture per page, taken from the data.** On state pages it is the India map with the state picked out. Everything around it stays quiet.
3. **Every number is checkable.** Units and years sit next to the number. Charts carry their source. Nothing is rounded differently in two places.
4. **Phone first.** Design at 390 px, then widen. Charts have a phone and a desktop drawing; neither is a scaled copy of the other.
5. **Light and dark are both designed**, from the same tokens. Neither is an automatic inversion.

## Colour

Text tokens never carry series colours. Ratios are WCAG contrast, checked 2026-12-16.

| Token | Light | Dark | Use | Contrast on page bg (light / dark) |
|---|---|---|---|---|
| `--bg` | `#f5f7f6` | `#14191c` | Page | — |
| `--surface` | `#ffffff` | `#1b2226` | Header, cards, chart surface | — |
| `--ink` | `#17252b` | `#e8eef0` | Text, headings | 14.6 / 15.1 |
| `--ink2` | `#3f5157` | `#c0ccd0` | Secondary text, chart labels | 7.7 / 10.8 |
| `--muted` | `#5a6b70` | `#93a3a8` | Captions, axis ticks, dates | 5.2 / 6.8 |
| `--line` | `#d6dedd` | `#2d383d` | Rules, grid lines, borders | — |
| `--s1` | `#1d5c96` | `#5f9fe0` | Series 1, links, primary button, "this state" | 6.5 / 6.3 |
| `--s2` | `#b5651d` | `#cf7f3a` | Series 2, budget-projection marker. **Not for text** (4.0 on light bg) | 4.0 / 5.7 |
| `--bar` | `#c9d3d4` | `#3a474c` | Bars for other states | — |
| `--nd` | `#e3e8e8` | `#2a3337` | "No data" on maps | — |
| `--note` / `--noteb` | `#7a4a12` / `#fbf1e4` | `#f0c58c` / `#2a2115` | Caveats, unverified labels | 6.7 / 9.9 (on `--noteb`) |

- **Chart series** (two lines): `--s1` + `--s2`. Passes the dataviz validator in light (on `#f5f7f6`) and dark (on `#14191c`): lightness band, chroma, colour-blind separation (ΔE 20.8 protan), contrast ≥ 3:1. Re-run `validate_palette.js` before adding a third series.
- **Map ramp** (sequential, one hue, 5 steps by quintile):
  - light `#cce3fd #84b9f3 #338ced #1b64be #0e3d7e`, labels dark on the two lightest steps;
  - dark `#1d3550 #1f4f86 #2f7fd6 #6aabf1 #cce3fd` (more = lighter at night).
- **Never**: the national flag's colours together, government blues with an emblem, red/green for good/bad.

## Type

- **Family:** Anek Latin (Ek Type, Mumbai; OFL; Devanagari sibling Anek Devanagari for `/hi/`). One variable file: `wdth 75–100`, `wght 400–700`.
- **Production:** self-host a Latin + ₹ subset as WOFF2 with `font-display: swap` and a metric-matched system fallback; no Google Fonts request. Preload the one file.

| Role | Size | Line-height | Weight / width |
|---|---|---|---|
| H1 | `clamp(2.4rem, 7vw, 3.6rem)` | 1.02 | 700 / 75% |
| H2 | 1.7rem | 1.15 | 700 / 80% |
| Key figure | 1.9rem | 1.1 | 700 / 85%, tabular |
| Answer sentence | 1.25rem | 1.5 | 400 / 100% |
| Body | 1.0625rem (17 px) | 1.6 | 400 / 100% |
| Caption, tick | 0.875–0.9rem; ticks 12–13 px in SVG | 1.45 | 400 |

- Tabular figures for every number in tables, figures and charts; proportional in prose.
- Sentence case everywhere. No all-caps labels, no monospace labels, no "·" joined meta strings, no "→" on links.
- Measure: body ≤ 64 characters; the answer sentence ≤ 34 characters per line at desktop widths.
- Indian number formatting: lakh/crore grouping (`3,47,903`), `₹51.01 lakh crore`, financial years `2025-26`, ranges with an en dash in charts (`2011–12` axis ticks only).

## Layout

- Container 1120 px, 16 px gutters. Phone: one column. ≥ 760 px: hero splits text | map. ≥ 1000 px: reading column + 280 px sticky right rail.
- **Hero:** breadcrumbs, H1, answer sentence, "Data for {FY}. Updated {date}. Next update …", and the map (right on desktop, below on phone).
- **Facts strip** (not cards): 2 × 2 on phone, 4 across from 640 px, divided by rules. Value above, label below.
- **Rail (desktop) / end of page (phone):** "On this page", rank box, budget projection card, "Figures you may see".
- Section gap 44 px; within a section 14 px.
- **Ad slots:** after the share section and after the summary, fixed 250 px height, dashed outline until filled. Nothing may shift when an ad loads.

## Components

| Component | Spec |
|---|---|
| Answer sentence | Number in bold, never wrapped (`white-space: nowrap` on the figure). Ends with source and base year. |
| Rank box | 3 px `--s1` top rule; "1st of 30" large; then basis year, share of reporting states, rank by income per person; link to the ranking page. |
| Budget projection card | 4 px `--s2` left rule on `--surface`. Value, one-sentence explanation ("the state government's estimate, not a statistical one, so it is not ranked"), source note. Never in tables, ranks or CSV. |
| Figures you may see | Definition list: figure → what it is (year, publisher, kind of estimate). |
| Trend chart | Two lines, 2.5 px, round joins; legend above and direct labels at line ends; dotted crosshair + tooltip on hover/touch; y-axis from 0 with "nice" steps (1, 2, 2.5, 5 × 10ⁿ); phone drawing 400 × 300, desktop 720 × 340. |
| Ranking bars | Other states `--bar`, this state `--s1` and bold label; value at bar end; top 10, with this state added if outside it. |
| Table | Sortable headers (click/Enter), year as row header, numbers right-aligned and tabular, caption with units and source, 2 px ink rules top and bottom; scrolls sideways on phones. Copy CSV + Download CSV. |
| Buttons | 6 px radius; primary `--s1` with `--surface` text (6.9 / 5.8 contrast); secondary surface + line border. |
| Prototype/caveat note | `--note` on `--noteb`. |

## India map

- **Boundaries:** only an officially sourced file showing the whole of India as per the Government of India (CLAUDE.md §7). Source and terms: `docs/licences/india-boundaries.md`. Until that is settled, pages use the tile map (`site/prototype/options/common.py`), which is an abstract grid, not a boundary map.
- **Processing:** `pipeline/geo/india_map.py` (standard library): Lambert conformal conic (12.47° N / 35.17° N, origin 24° N 80° E), shared borders simplified once so neighbours stay identical, rings under 2 px² dropped, one SVG path per state/UT. The external boundary is never edited by hand.
- **Encoding:** quintile shade of the page's metric for the comparison year; this state outlined 2.5 px in `--ink`; borders 0.75 px in `--surface`; no-data units in `--nd` with the reason in the tooltip and the legend.
- **Small units** (Delhi, Chandigarh, Puducherry, Goa, Lakshadweep, Dadra & Nagar Haveli and Daman & Diu, Andaman & Nicobar): a dot marker with a tap target ≥ 24 px, labelled in the tooltip.
- **Caption** under every map: what the shade means, the year, and the boundary source credit.

## Share image (Poster card)

- Sizes: 1200 × 675 (X, link previews, OG image) and 1080 × 1350 (LinkedIn, Instagram). Rendered at build time to PNG.
- Field `#123f45`, text `#ffffff` (11.5:1) and `#c9dfe0` (8.3:1), highlight marigold `#f2b035` (6.1:1 on the field; dark text `#0d3136` on marigold 7.3:1).
- Type: Khand 700 for the number and claim, Hind for labels (both Indian Type Foundry, OFL).
- Content, top to bottom:
  1. "GDP of {State}, {FY}";
  2. the number with its unit;
  3. one claim with its year ("India's largest state economy: 1.48 times the size of Tamil Nadu in 2024-25");
  4. top-5 bars with this state in marigold;
  5. source line, page URL and brand.
- At most ~25 words of text.
- The claim must be computed from the data and pass the number-match test, like the summary.

## Accessibility and performance

- Focus ring 2 px `--s1`; every control reachable by keyboard; sortable headers are buttons in behaviour.
- Charts: `role="img"` with title and description giving first and last values; the table is the text alternative.
- `prefers-reduced-motion`: no motion beyond the hover crosshair.
- Budget per page (phone, 4G): HTML + CSS < 100 KB (Atlas prototype: 54 KB with the tile map), JS < 50 KB (prototype: ~3 KB inline), LCP < 1.8 s, CLS < 0.05.
