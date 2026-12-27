# Income pages: "Per capita income of {state}"

Status: approved by the owner 2026-12-27, with all four recommendations. Plan: `docs/superpowers/plans/2026-12-27-income-pages.md`.

Naming: these pages are the rest of wave 1 as approved on 2026-12-17. Recent notes call them "wave 2". The original wave 2 (unemployment by state, "{state} economy" hubs) comes after them.

## Goal

32 pages, each answering one search: "per capita income of {state}". About 54,000 searches a month across the family (Planner ranges, October 2026). Bihar scored 4 out of 5 for winnability: when checked in December, no readable competitor was as fresh as MoSPI.

## Data

Already in `/data`, no new source or licence: per capita NSDP at current and at constant (2011-12) prices, 2011-12 onwards, for 30 states and UTs (MoSPI) plus Assam and Haryana (RBI Handbook). 15 places have 2025-26; all 32 have 2024-25, which is the ranking year.

Nagaland, Ladakh, Lakshadweep, and Dadra and Nagar Haveli and Daman and Diu have no figure, so no page.

## The page

Same Atlas design and order as the GDP pages. What is different:

| Part | Content |
|---|---|
| H1 and answer | "Per capita income of Bihar". Figure, year, rank among 32, source |
| Key figures | Income now; per month (the yearly figure divided by 12, labelled as an average); rank; growth after inflation since 2011-12 |
| Map | All states shaded by income, own state in red |
| Trend | Income as published, and with inflation removed |
| Comparison | The state, its neighbours, and the highest state (owner review 2026-12-27: no median) |
| Table | Year, income, growth, income at 2011-12 prices, real growth, rank that year. CSV |
| Summary | Computed facts, for example the change in rank since 2011-12 and the ratio to the highest and lowest state |
| Why figures differ | NSDP per person is not the same as GSDP per person, a budget projection, or what a typical person earns |
| Related | The state's GDP page, neighbours' income pages, richest, poorest |

**Not a copy of the GDP page.** The GDP page keeps one income figure and links here. Rank history, real income growth, the income map and the neighbour comparison appear only here.

## Risks

1. **Page size.** The largest state page is 93,956 bytes against the 94,000 guard. The shared template must be slimmed first, which also settles the slimming task due before the mid-2027 GDP release.
2. **Misreading.** Per capita income is an average of output, not a salary. The page says so beside the figure.
3. **32 similar pages at once on a new domain.** Every page must pass the quality gate with at least three facts of its own. Release in two batches, so Search Console shows how the first is received.

## Order of work

1. Slim the state template by 2 to 3 KB, with no visible change.
2. Facts and checks in the pipeline (number-match, ranks for each year, gate).
3. One finished page, Bihar, on staging. **Owner reviews it.**
4. The other 31 on staging, share cards, links both ways with the GDP pages, sitemap and llms.txt.
5. Release batch 1: the 16 most searched. Batch 2: the rest, about two weeks later if Search Console shows no problem.
6. Then the two approved "state-wise" tables (GDP and income), built as state by year so they do not repeat the richest and poorest pages.

## Decisions for the owner

1. **Words.** H1 and title use "Per capita income", the words people search. The site says "income per person" elsewhere, so the text explains once that they are the same. Recommended.
2. **Address.** `/economy/per-capita-income/bihar/`. Permanent once live. Recommended.
3. **All-India comparison.** We hold no national per capita figure. Recommended: compare with the middle state now, and add India later only if MoSPI's national series can be compared with the state series (same base year and measure).
4. **Batches.** 16, then 16. Recommended over all 32 at once.
