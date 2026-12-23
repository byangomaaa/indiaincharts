# Design check — 2026-12-23

**Method.** Each built page was compared with its prototype at the same width and theme, using the full-page shots in `design-report/`: `built-{page}-{390|1280}-{light|dark}.png` against `proto-{a-atlas|richest-state|poorest-state|inflation-calculator}-…png`, plus `built-gsdp-assam-*`, `built-home-*`, the four `card-*.png` and `heights.json`. The shots were viewed side by side (390 px at full size, 1280 px at half size, crops at 2×). The same pages were also served locally and measured in the DOM: position, size, font size, weight, width, line height, colour, background and border of every heading, caption, table, share strip, ad slot and method block. Red pixels were counted in every shot, and empty rows were scanned for in the main column.

**Overall.** The four content templates match their prototypes almost to the pixel. Every matched element has the same type size, weight, width and line height in both themes. The two sets of computed colours (text, background, border) are identical, light and dark. The red areas are in the same places (map subject, first or own bar, card), and nowhere else. Built pages are 1.6–6.6 % shorter. All of that is explained by the intended changes below: no banner, no demo anchor ad, ad slots 23 px shorter, no notes block on the GDP page, and a shorter method block. No new empty bands were found on content pages. Each share strip is 48 px from the next ad box on phones and 56 px on desktop, which meets the rule. The problems are on the home and site pages, on half of the state charts and in the new cards.

## Regressions

**R1. Home and all six site pages: on desktop, the main content sits in the 300 px right rail.**
Home, About, Contact, Methodology, Corrections, Privacy, Terms · 1280 · light and dark.
- Built: `<main>` is placed at x 884, 300 px wide, beside the hero.
- Home: the 32-state list becomes one 1,547 px column in the rail. The left column has two empty bands: 554 px between the hero and "Headline answers" (y 476–1030) and 752 px below them (y 1429–2181). The in-content ad sits top right, beside the H1.
- About, Methodology and the other site pages: all text sits in the 300 px column, and the left 740 px is empty under the H1.

Phones (390) are fine.
Cause: `site/src/layouts/Base.astro` line 65 renders the `.rail` aside only when `toc` is given. Home and `SitePage.astro` pass none. `site/src/styles/atlas.css` lines 21–22 make `.page` two columns from 1000 px, so `<main>` auto-places into column 2. Fix: CSS and layout only (for example, give `.main` `grid-column:1` and render the rail or drop the second column when there is no table of contents).
Status: fixed — after: built-home-1280-light.png, built-home-1280-dark.png (site pages: `<main>` now in the content column, checked on /about/ at 1280)

**R2. Trend chart: 17 of 32 state pages show only the first and last year on the time axis.**
GDP pages whose series ends in 2024-25 (Andaman and Nicobar, Assam, Chandigarh, Delhi, Goa, Haryana, Himachal Pradesh, Jharkhand, Kerala, Manipur, Meghalaya, Mizoram, Puducherry, Punjab, Sikkim, Tripura, Uttar Pradesh) · 390 and 1280 · both themes.
- Built (Assam): the axis is labelled only "2011–12" and "2024–25" on both phone and desktop.
- Approved Maharashtra chart: a label every two years on desktop (8 labels) and three on phones.

Cause: `site/src/lib/trend.ts` lines 70–72. These take the smallest step that divides the span, and a 14-year series has a prime span (13), so only the two ends get a label. Fix: code only, no change to the approved design. For example, label every 2nd (desktop) or 4th (phone) year counted back from the last year, and drop a first label that would collide.
Status: fixed — after: built-gsdp-assam-1280-light.png, built-gsdp-assam-390-light.png. One rule for every span (first, last, every 2nd year on desktop and every 4th on phones, none next to the last), so the Maharashtra phone axis now shows 2011–12, 2015–16, 2019–20, 2025–26 (four labels; the prototype had three)

**R3. The calculator card uses red for its value line and end dot.**
`card-inflation-calculator.png`, the build-time PNG and `og:image`.
`docs/design-system.md` (one-red rule) says that on the calculator "Nothing" is red. The page itself has no red, as the prototype had none. The card's line and dot are `#e54f3d`.
Cause: `site/src/cards/card.ts` (calculator card drawing). Fix: draw the line in the card's light text colour (`#f1f1ef`) or in `#a9a9a6`. This is code only and keeps the poster style.
Status: fixed — after: card-inflation-calculator.png

## Polish

**P1. State card: the bar caption wraps to two lines and the bars are shorter than in the approved card.**
GDP pages, in-page card at 1280 and `card-gsdp-*.png` · both themes.
- Built: "Five largest state economies, 2024-25, / ₹ lakh crore" runs over two lines, and the longest bar is 380 px wide in card units.
- Prototype: the caption is one line and the longest bar is 420 px. In the page at 1280, the leader bar ends 25 px earlier (x 672 vs 697 in the crop).

Cause: `site/src/lib/poster.ts` line 16 (`bars: [700, 236, 64, 44, 24, 380]`) and `capSvg` wrapping to `W − m − bx`. Both came in with the "fit every state" change (commit 5fd71fb). The prototype caption actually ran about 26 px past the right margin.
Fix: code (`poster.ts`), not CSS. Fitting the caption on one line (`fitSize` down to about 20 px) would restore the approved look. **Question for the owner:** keep two lines, or fit to one?
Status: fixed — after: card-gsdp-maharashtra.png, built-gsdp-maharashtra-1280-light.png (caption on one line at 20 px; bars start from 420 and give way only as far as the rank label needs: 394 on Maharashtra)

**P2. Home and site pages have no theme switch.**
Home and the six site pages · 390 and 1280. The ◐ button is missing from the masthead. Content pages have it.
Cause: `site/src/components/Masthead.astro` shows the switch only where `share.js` loads. A reader who switches theme on a content page cannot switch back on the home page (the choice persists through `theme.js`).
Fix: not CSS-only. It needs the switch's handler on those pages: a small script, or moving it into `theme.js`.
Status: fixed — after: built-home-390-light.png, built-home-1280-light.png

**P3. Home "Headline answers": the year breaks at its hyphen.**
Home · 390 and 1280 · both themes. "Largest economy, 2024- / 25". The wide figure "₹46.22 lakh crore" squeezes the label column.
Fix: CSS or markup only, for example `white-space:nowrap` on the period or a non-breaking hyphen (U+2011) in financial-year strings.
Status: fixed — after: built-home-390-light.png, built-home-1280-light.png

**P4. Home map: no brand, no boundary credit, one flat grey.**
Home · 390 and 1280.
- Built: there is no "IndiCharts" inside the map and no "Boundaries: Survey of India." line under it. Every state has one fill (class `g2`): mid-grey in light, and a light grey in dark that is the brightest block on the page.
- This breaks two rules: the brand inside every map (`tasks/lessons.md`, 2026-12-18) and the map credit line (`docs/design-system.md`, Map).

Cause: `site/src/components/HomeMap.astro`. Fix: the brand and credit are markup plus CSS. The dark-mode fill is a CSS token choice (for example `--bar`). **Question for the owner:** flat fill, or the GDP ramp?
Status: fixed — after: built-home-1280-dark.png, built-home-390-light.png (brand and boundary credit added; dark fill is --bar). Ramp or flat fill: question for the owner

**P5. Assam (and any state outside the top 10): its own bar is added after the 9th bar with no break.**
GDP pages for states ranked 11th–32nd · 390 and 1280 · both themes. On the Assam page, "Andhra Pradesh ₹15.9" (9th) is followed directly by "Assam ₹6.4" (17th), the same row gap, with no gap marker. The H2 says "17th of 32", but the list reads as a top 10. There was no prototype for this case.
Fix: CSS plus a small markup change (for example a dotted separator row or a rank before the name). This changes the approved bars, so it is a **question for the owner**.
Status: question for the owner

**P6. Carried over from the prototype (not regressions; listed because they are visible on phones).**
- At 390, ranking-page bar values wrap ("₹46.22 lakh / crore").
- At 390, the table share strip wraps: copy link and CSV on one row, the logos on a second row.
- At 390, the page credit line breaks inside "CC / BY 4.0".
- At 1280, the ranking hero leaves a 113 px gap between the answer and "The two measures".

The first and third are CSS or markup fixes (`nowrap`, `&nbsp;`). The other two would change the approved layout.
Status: items 1 and 3 fixed — after: built-richest-state-390-light.png, built-gsdp-maharashtra-390-light.png; items 2 and 4: question for the owner

## Intended changes

These match the spec (`docs/superpowers/specs/2026-12-22-phase1-site-design.md`), the design system or the owner's 2026-12-18 review.

- **I1. No prototype banner.** Every page starts higher: by 150 px at 390 (173 px on the calculator) and 61 px at 1280. Status: intended, no change
- **I2. Two-level breadcrumbs.** "Home / GDP of Maharashtra" instead of "Home / Economy / State GDP"; the calculator loses "Tools". Status: intended, no change
- **I3. The masthead nav lists only Economy and Prices.** The prototype also had Jobs, Education and Trade. The spec does not name this change, but it fits the release scope ("only pages in this release"). Status: intended, no change
- **I4. No demo anchor ad on phones.** The prototype's 90 px overlay box is gone; Google places the real one. Status: intended, no change
- **I5. Dashed staging ad boxes.** The "Advertisement" label (12 px) sits centred inside the dashed 280 px box, not above it, so each in-content slot is 280 px instead of 303 px. The slot counts (3 / 2 / 2 / 1) and the 300×600 sidebar position are unchanged. Status: intended, no change
- **I6. No budget card and no notes block where there is nothing to note.** Maharashtra loses its three-line notes block (including the budget note), saving about 140 px at 390. Assam keeps its one note ("no 2025-26 figure"). The ranking pages keep two notes. Status: intended, no change
- **I7. Shorter method block.** It now has Coverage, Base year, Prices, Growth, Ranks, Sources and Updated. Revisions, Gaps and Next update are gone (owner review 2026-12-18): on Maharashtra at 390 the list is 136 px shorter (558 vs 694 px). Status: intended, no change
- **I8. The share links on the map (and on the GDP rank bars) point to `/economy/richest-state/`.** Previously they pointed to `#map` and `/economy/gsdp/ranking/`. Status: intended, no change
- **I9. Short captions with RBI added where it applies.** For example "Data: 2024-25. Source: MoSPI; RBI. Boundaries: Survey of India." The card credit is now "Data: 2024-25 and 2025-26. Source: MoSPI. Chart: IndiCharts, CC BY 4.0". Status: intended, no change
- **I10. The answer sentence no longer ends with a source** ("(MoSPI, 2011-12 base)"), per the design system's Answer row ("Nothing follows it in the hero"). Status: intended, no change
- **I11. The footer uses the spec's three lines,** and Related questions link only to pages in this release (the per capita question and the "vs" link are dropped). Status: intended, no change

## Cards

All four cards keep the approved poster frame:
- ink field;
- title in `#a9a9a6`, 600 weight;
- the condensed figure;
- the unit line, then the address directly under the figure;
- a 1.5 px rule;
- the credit at the bottom left and "IndiCharts" at the bottom right.

Bars use `#343434`, with the subject in red. The state card (`card-gsdp-maharashtra.png`) matches the approved design except for P1. Calculator red: see R3.

**C1. Ranking cards: empty band at lower left.** `card-richest-state.png`, `card-poorest-state.png`.
- Built: below the address (y ≈ 440) the left column is empty down to the rule (y ≈ 583), about 140 px.
- The approved state card fills that space with its claim line. The ranking cards have the leader's name as an extra 40 px line instead.

Fix: code (`card.ts`). **Question for the owner:** add a one-line claim (for example the gap to second place, with its year), or move the figure block down.
Status: question for the owner

**C2. Ranking cards: the leader's bar has no label.**
- Built: the other four bars show values; the red leader bar (Maharashtra, Bihar) shows nothing.
- On the state card the own bar carries its rank ("1st").

Fix: code. **Question for the owner:** add a rank label ("1st", or "Lowest" on the poorest card)?
Status: question for the owner

**C3. Poorest card: one word alone on the caption's second line.** "Lowest income per person, 2024-25, ₹ per / person" leaves "person" by itself. The design system's text rules forbid a lone last word in image headlines.
Fix: code (`capSvg` in `poster.ts` should pull a word down) or a shorter caption (see Copy).
Status: fixed — after: card-poorest-state.png (the caption now fits one line; a wrapped caption is balanced)

**C4. Calculator card: empty left column and a floating line.**
- Below the address (y ≈ 385) the left column is empty for about 195 px.
- The chart has no value labels, and its 0 baseline sits about 150 px below the line's start. The axis from 0 is correct, but most of the right half is empty.

**Question for the owner:** add a claim line (for example the average inflation rate with its years), as on the state card.
Status: question for the owner

## Assam and home

- **Assam** (390 and 1280, light and dark): nothing is broken.
  - The red is only on Assam: map, own bar and card bar.
  - The map label is dropped at 390, where it does not fit, and shown at 1280 ("6.4"), as the fit rule intends.
  - The card claim has no red, because there is no ratio phrase; that is correct.
  - The one note and the RBI source lines are present, and the RBI address is plain text.
  - Issues found: R2 (axis) and P5 (own bar after the 9th).
- **Home:** R1 (desktop layout), P2 (no theme switch), P3 (year break) and P4 (map brand, credit and fill). On phones the order is: hero, map, headline answers, ad, 32 links, calculator. The ad comes after the answers, so nothing sits above the answer.
- **Site pages:** they are not in the shot set, but a DOM check found them affected by R1 (About, Methodology, Corrections and Contact measured: `main` at x 884, 300 px wide; Privacy and Terms use the same `SitePage` layout).

## Copy observations

These are outside the design scope; listed because they look wrong.

- In the method block, some values start in lower case: "current prices are each year's rupees…", "computed from GSDP at 2011-12 prices.", "an annual figure is the average…" (GDP pages and the calculator).
- The calculator mixes two price bases:
  - the result is in latest-month prices: "₹190.54 in Nov 2026";
  - the chart, table and card use annual 2025 prices (₹177.29 / ₹177), with the table headed "in 2025 prices";
  - the note under the table still says "Results use the latest month, Nov 2026";
  - the design system says the table is "in latest-month prices".
- The poorest card caption says "per person" twice ("Lowest income per person, 2024-25, ₹ per person").

Status (copy observations): passed to controller
