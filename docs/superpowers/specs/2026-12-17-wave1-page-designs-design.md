# Wave 1, step 1: page designs (ranking page, calculator, design system)

Date: 2026-12-17 · Status: for owner review · Part of Cluster 1, wave 1 (`docs/decisions.md`, 2026-12-17)

## Goal

Before any production template is built, settle the look and content of the two wave 1 page types that don't exist yet, and record the full design system. The owner reviews three working prototype pages in the artifact:

1. **GDP of Maharashtra** (existing state page, text revised to the standard below)
2. **Richest state in India** (new ranking page; the poorest-state variant is built from the same template)
3. **Inflation calculator** (new tool page)

Out of scope: production code (Astro), the data pipeline, hosting. Those are steps 2–4.

## Decisions this design rests on

- Atlas style, "ink and one red", share strip under every picture, one ₹ figure per shared image, findings as headings, self-hosted Anek Latin, ad slots (phone anchor ad, desktop sidebar, three in-content). (`docs/decisions.md`, 2026-12-17)
- "Richest state" answers both measures in its first sentence (owner, 2026-12-17).
- Prototypes extend the Python generator in `site/prototype/options/` (owner, 2026-12-17).
- Calculator: compact, like professional calculator pages; no "future cost" mode; no year pages in wave 1 (owner, 2026-12-17).
- Text standard below (owner, 2026-12-17).

## Text standard (all pages)

Text reads like a statistics office or a leading data publisher (Our World in Data, ONS, FT, Reuters graphics): minimal, factual, no commentary about ourselves.

| Element | Form | Example |
|---|---|---|
| Source line | `Source: {publisher}, {dataset} ({base or edition}), {release}.` | Source: MoSPI, National Accounts Statistics, state series (2011-12 base), released {date}. |
| Note line | `Note: {fact}.` One fact per note, at most three. | Note: 2025-26 figures are advance estimates for 15 states. |
| Caption | What is shown, unit, period. | Gross state domestic product, current prices, ₹ lakh crore, 2011-12 to 2025-26 |
| Method block | Short labelled facts: Coverage, Base year, Prices, Revisions, Gaps. One line each. Links to `/methodology/`. | Base year: 2011-12. State series on the 2022-23 base are not yet published. |
| Citation | `IndiaInCharts ({year}). {Title}. {URL} (accessed {date}). Data: {publisher}.` with a copy button, no explanation around it. | |
| Credit on images | `Source: {publisher}. Chart: IndiaInCharts, CC BY 4.0` | |

Rules: no "we", no adjectives, no reassurance, no rhetorical questions, no prototype notes in the page body (the prototype banner is the only place for them). The Atlas page's "Figures you may see" becomes a two-to-three-line **Note** list under the table; the budget projection stays a labelled, unranked line.

## Page 1: ranking page

One template, four wave 1 pages. The prototype builds **Richest state**; **Poorest state** is generated from the same template to prove it.

| Page | Address | Lead |
|---|---|---|
| Richest state in India | `/economy/richest-state/` | Both measures |
| Poorest state in India | `/economy/poorest-state/` | Lowest per capita income + highest MPI share |
| State-wise GDP | `/economy/gsdp/ranking/` | Full table, last 5 years (built in step 4) |
| State-wise per capita income | `/economy/per-capita-income/ranking/` | Full table, last 5 years (built in step 4) |

Order on the page (richest):

1. **Title:** "Richest state in India 2024-25: by GDP and by income per person". H1: "Richest state in India".
2. **Answer:** "Maharashtra has the largest economy (₹46.22 lakh crore) and Sikkim the highest income per person (₹6,46,183), 2024-25." followed by a source line.
3. **Two-measure ledger:** largest economy / highest income per person, each state with its own single figure and rank list (top 3).
4. **Map** with a two-option switch: Total GDP / Income per person. Red marks the leader of the selected measure; others graded ink; no data hatched. Official boundaries, never cropped. Share strip (option C: links to this page).
5. **Bars:** top 10 for the selected measure (same switch). Per capita bars mark the all-India figure; GDP bars show share of India. "Show all" expands to every state.
6. **Ad slot.**
7. **Table:** every state: GSDP, rank, per capita income, rank, year of latest figure. Sortable, CSV. Notes under the table.
8. **Summary:** computed facts only (e.g. Uttar Pradesh's rank by GDP against its rank per person; Sikkim's per capita income as a multiple of Bihar's (9.3× in 2024-25); number of states above the all-India figure). Number-match test applies.
9. **Ad slot.**
10. **Method block** (text standard): ranking year 2024-25 (latest with all states); Assam and Haryana from the RBI Handbook; Nagaland, Ladakh, Lakshadweep, Dadra & Nagar Haveli and Daman & Diu: no published figure.
11. **Related:** poorest state, both state-wise pages, top states' pages.

Poorest variant: measures are lowest per capita income (MoSPI, 2024-25) and highest share of population in multidimensional poverty (NITI Aayog, National MPI 2023, survey data 2019-21), each labelled with its own year. Neutral wording ("lowest", "highest share"). MPI figures are marked "sample" in the prototype until the owner downloads the report.

Differentiation from the state-wise pages: richest/poorest lead with the two measures and the contrast between them; state-wise pages lead with the multi-year table and name the top three.

Data gaps for the prototype: Assam and Haryana (RBI) are not yet in the prototype data; the page shows them as "not yet loaded" in the prototype only. The all-India per capita figure comes from MoSPI NAS national series (fetched for the prototype if available through the API; otherwise omitted and noted in the banner).

## Page 2: inflation calculator

`/tools/inflation-calculator/`, aimed at "inflation calculator rupee".

**Compact layout (first screen on a phone):** one card holding the form and the result.

- Inputs in one row on desktop, two rows on phones: Amount (₹) · From (year, optional month) · To (default: latest month) · Index (default "Best available").
- Result updates as the user types: "₹100 in 2000 = **₹X** in Nov 2026", then one line: "Average inflation {rate}% a year (CPI-IW, Labour Bureau; CPI, MoSPI)".
- No "Calculate" button; no animation; no decorative elements.

Below the card, quieter: a line chart of what ₹100 grew to by year (share strip), a decade table (₹100 in 1970, 1980, …) with CSV, the method block (index coverage by years, linking factors, monthly vs annual), source lines, citation.

**Index chain ("Best available"):** CPI Combined (MoSPI) from Jan 2013, joined at its 2012→2024 rebase with the official linking factor; CPI-IW (Labour Bureau) before 2013, back to 1960, joined with the official factors 2.88 (2016→2001), 4.63 (2001→1982), 4.93 (1982→1960). Other choices: CPI-IW alone, CPI-AL, CPI-RL, WPI (labelled wholesale). The page always states the index and base year used.

**Works without JavaScript:** the default result (₹100 in 2000 → latest) and the decade table are rendered in the HTML; the script (≈10 KB plus ≈5 KB of index data) only recalculates.

**Shared results:** the page address carries the inputs (`?amount=100&from=1990`); the share image states the result with its index and month.

**Inputs handled:** empty, zero, negative, non-numeric, From after To, years outside the chosen index (message names the index's first year).

**Prototype data:** real MoSPI CPI (2013 onward) through the API; years before 2013 marked "sample" until the pipeline (step 3) loads the Labour Bureau series.

## Design system document

`docs/design-system.md` is updated with: palette and the one-red rule (including the ranking-page rule above), type and the self-hosted font, spacing, the share strip and image rules, the text standard, ad slots, and the three page types with their parts in order.

## Checks before the owner review

- Phone (390×844, 360×740) and desktop (1280×800), light and dark: no overflow, no console errors.
- Every share image at its exact size, looked at; map never cropped.
- Each page's HTML+CSS under 100 KB; scripts within the 50 KB budget.
- Summary numbers match the data (number-match check).
- Calculator: known results checked against hand computation from the official index values, including results that cross each join; the invalid inputs listed above.
- Text: every caption, note, method line and citation read against the text standard.

## Review

The artifact shows the three pages, linked to each other. The owner's feedback is recorded in `docs/decisions.md`; the approved pages become the reference for the Astro templates in step 4.
