# SEO opportunity: volume vs competition (2026-12-14)

A fresh look at where IndiaInCharts can realistically win search traffic. It combines search demand (Keyword Planner, India, Sep 2025–Aug 2026) with a check of who ranks on page one today.

## How this was done

- **Demand.** The 743 keywords with any demand from `keywords/2026-10/` were grouped into 34 families, such as "GDP of {state}". Volumes are Planner ranges (10–100, 100–1K, 1K–10K, 10K–100K, 100K–1M), counted at their midpoints.
- **Competition.** For each family, 78 queries were checked: the top keyword plus a mid-volume one. For each query we recorded who ranks on page one, how well they answer, how old their data is, and how likely Google is to answer in its own box. Three independent reviewers each took a third, without seeing our earlier view. Details are in `keywords/2026-10/serp-check.csv`.
- **Winnability.** Each query got a score from 1 to 5 for a new domain within 12 months.
  - 5: page one is PDFs and thin pages.
  - 3: strong sites, but their answers are stale or messy.
  - 1: live data, an answer box, or dominant sites.
- **Rough clicks.** Each keyword was scored using the result for the sampled query nearest its volume in the same family. The formula is volume × an assumed share of clicks by score (5 → 25%, 4 → 10%, 3 → 4%, 2 → 1%, 1 → 0), × a discount for Google's answer boxes (high risk 0.5, medium 0.8, low 1). These are assumptions, used only to rank families against each other, not as a forecast.

**Limits.**
- The search tool is US-based. Google India probably shows more edtech and Indian news, so scores for exam-style ("GK") queries and news-driven queries are likely optimistic.
- Google's AI Overviews take a growing share of clicks on factual queries. This model doesn't count them.

## Big picture

- **The demand:** the sampled families total about 3.4 million searches a month.
- **What we could realistically capture:** about 53,000 clicks a month, if we built every family and reached the positions scored. That's about 1.6% of the searches.
- **What it means:** tens of thousands of visits a month, built up over 6–12 months. Not millions.
- **Where it comes from:** a few families carry most of it, and most of the high-volume head terms are not winnable.
- **Our only defensible edge is presentation, not data.** The data is public, so anyone can use it. We win by being fresher (release-day updates), clearer (explaining which survey or measure a number comes from), and more complete (series, ranking, CSV) than what ranks now.

## Opportunity map

| Family | Searches/mo | Winnability (top / mid query) | Est. clicks/mo | Data | Verdict |
|---|---:|---|---:|---|---|
| GDP of {state} | 312K | 3 / 4 | **15,300** | ready | **Build first.** ClearTax and Wikipedia are strong at the top; smaller states are open. Label the 2011-12 base year clearly. |
| Population of {state} | 670K | 2 / 3 | 5,200 | licence check | Build second. Wikipedia and census2011.co.in are strong, but only have 2011 figures and projections. |
| Commodity "price today" (national) | 581K | 2–3 | 5,400* | licence check | **Only with a daily price pipeline.** *Driven by "sugar price today" (500K); the US search couldn't verify the Indian results. |
| National labour (unemployment, salary) | 107K | 2 / 4 | 4,400 | ready | Mostly from "average salary in india" (50K, score 4: blogs with unsourced figures). Unemployment head terms score 2. |
| Literacy rate of {state} | 161K | 3 / 3 | 3,200 | licence check | Build second. Results are stuck on Census 2011 Kerala; newer surveys put Mizoram first, which is a real freshness gap. |
| Sex ratio of {state} | 36K | 4 / 4 | 2,900 | licence check | Build second. Page one is PDFs with conflicting measures. |
| National population and ranking queries | 616K | 1 / 4 | 2,800 | licence check | Skip "population of india". "State wise population" (score 4) is the win. |
| National GDP and state rankings | 267K | 1 / 4 | 2,300 | ready | Skip "gdp of india" and "growth rate". **"State wise per capita income" scores 4.** |
| Per capita income of {state} | 54K | 3 / 4 | 2,100 | ready | **Build first.** |
| Crop production rankings | 63K | 2–4 | 1,900 | licence check | Edtech-dominated, but their figures are 2013–21 and contradict each other. A later cluster. |
| Trade headlines | 114K | 2 / 3 | 1,300 | ready | Hard (Trading Economics, OEC, news). "Top exports" and "trade deficit" are possible. |
| Unemployment rate in {state} | 14K | 4 / 4 | 1,100 | ready | Cheap, winnable long tail. Add to the first cluster. |
| Inflation rate and calculator | 78K | 1 / 3 | 850 | ready | "Inflation calculator **rupee**" (3) beats "calculator **india**" (2: finance portals). Still worth building to earn links. |
| Bilateral trade by country | 35K | 2–4 | 1,000 | ready | Trading Economics and OEC have every country pair. Only less-covered pairs and commodity splits. |
| Small state families (GDP growth, schools, VAT, GST, vehicles, state inflation) | 11K | 4–5 | ~900 | mostly ready | Winnable but tiny. Build only from data we already fetch. |
| Petrol and diesel price today | 171K | 1 / 1 | 0 | ready | **Drop.** A wall of daily-price pages from finance portals. |
| Average salary in {city} | 1K | 2–3 | ~30 | ready | **Drop.** People want job-portal salary lookups, not survey wages. |
| State vs state comparisons | 0.5K | 3 | ~20 | ready | **Drop.** No demand. |

## What this changes

1. **The first cluster stands, with two changes.**
   - Keep: GDP of {state}, per capita income of {state} and the inflation calculator.
   - **Add:** the "state wise" ranking tables (state-wise per capita income and GSDP; scored 4) and unemployment rate by state (scored 4, data ready).
   - **Change:** aim the calculator at "inflation calculator rupee" (scored 3), not "inflation calculator india" (scored 2, finance portals). Round 2 showed "value of 100 rupees in {year}" phrasings have almost no searches.
2. **Second cluster: Census-based population, literacy and sex ratio by state.** Together that's about 11,000 estimated clicks a month, comparable to the GDP family. **Start the Census 2011 and population-projection licence checks now**, so the cluster isn't blocked later.
3. **Decision for the owner: a daily food-price pipeline** (Department of Consumer Affairs retail prices, about 75 centres). It has the largest uncertain upside ("sugar price today", "onion price today"), and a daily GitHub Actions job is free. It needs a licence check, and the Indian page one needs checking first, because the US search couldn't show it.
4. **Treat national head terms as hubs, not traffic bets.** "gdp of india", "inflation rate in india" and "population of india" score 1–2. Build them for internal links and AI citations, without expecting search traffic.
5. **Drop:** petrol and diesel "price today", "salary in {city}", and state-vs-state comparisons.

## Round 2 results (Planner export 2026-12-14)

**What was tested:** 686 new keywords plus the 743 from round 1 that showed demand. All 1,429 came back (Dec 2025–Nov 2026); 1,290 have some demand. Volumes are in `keywords/2026-12/volumes.csv`.

**Location.** The export has no "India" location row, so it is probably the "All locations" run; the owner to confirm. It makes little difference here: 712 of the 743 repeat keywords fall in the same Planner range as round 1 (India), because the ranges are 10× wide. **A second Planner run is not worth doing.**

**What people do and don't type**

| Pattern | Searches/mo | Verdict |
|---|---:|---|
| Year or unit added ("gdp of bihar 2025", "in dollars", "in lakh crore", "compared to countries") | ~6K across 107 keywords | **Dead.** People type the plain question. One page per plain query, with the latest year in its title. No year-variant pages. |
| "How many districts in {state}" | **368K** (5 states at 10K–100K, most at 1K–10K) | **Biggest new family.** Page one is Wikipedia and exam-prep sites, and the sources disagree (West Bengal: 23, 27 or 30). An official, dated count from LGD is a real edge, though Google often answers in a box. Winnability about 3. Needs the LGD licence check, which was already planned. |
| "{state} economy" | 64K (most big states 1K–10K) | **Use as the state hub page.** Page one is Wikipedia, StatisticsTimes, PRS, news and PDFs (about 3). It fits our profile pages and links GDP, per capita income, growth and debt. |
| Superlatives ("poorest state", "most literate state", "least literate", "smallest by population") | 138K | Exam-prep sites, with answers that disagree by measure (MPI vs per capita income vs the old poverty line). Winnability about 3 if we show each measure clearly. Build as ranking pages. |
| Glossary ("what is per capita income" 10K–100K; about ten at 1K–10K) | 108K | Wikipedia, BYJU'S, ClearTax and Angel One rank (about 2). Low traffic, but worth short explainers linked from data pages, for AI citations. |
| National population ("india population 2026" 100K–1M, "current population of india" 10K–100K) | ~560K | Worldometer and Wikipedia territory (1–2). The year-labelled query resets every January. Needs the official projections (licence check). |
| "census 2027" | 100K–1M, up ~100× in a year | News intent now, no data yet. **Get templates ready for when Census 2027 results are released.** That's the one moment a new site can win population queries. |
| Health ("total fertility rate in india", "life expectancy in india" 10K–100K; IMR, MMR 1K–10K) | ~115K | Page one is Wikipedia, FRED and Economic Survey PDFs (about 3). The latest figures come from SRS (the Registrar General's Sample Registration System), not NFHS, so **SRS needs a licence check**. State fertility queries are small. |
| India vs world ("india gdp per capita", "india economy ranking", "india vs china population" 10K–100K) | 181K | IMF, World Bank, Wikipedia and Worldometer territory (1–2), and needs a new international source. Low priority. |
| Trade by commodity (textile, rice, basmati, defence: 1K–10K each); "india china trade deficit" 1K–10K | ~40K | Ready data. Worth adding to the trade pages. iPhone and smartphone exports get almost no searches. |
| "{state} debt" | 11K (Tamil Nadu 1K–10K, others 100–1K) | News-driven (Tamil Nadu white paper). Page one is news and NITI/CAG PDFs (3–4). Needs the RBI licence check. A small add-on to the state hub. |
| "petrol price in 2014", "dollar to inr in 2014" (1K–10K each; other years 100–1K) | ~17K | 2014 is the political comparison year. Currency-history sites own the exchange-rate queries (2). A petrol price history page from PPAC is a better fit. |
| Crime ("state wise crime rate" and "crime rate in delhi" 1K–10K; most states 100–1K) | ~16K | Sensitive topic (§12). NCRB licence unchecked. Park it. |
| District probe (45 districts, "{district} district population") | ~10K in total, 10–1K each | **Confirms: no district pages yet.** "District information" gets nothing. |
| Release months ("cpi inflation november 2026" and similar) | 50–500 each; GST months 100–1K | Low on 12-month averages, which hide release-week spikes. "latest inflation rate in india" (10K–100K) is the release head term, answered in Google's box. |

**Effect on the estimate.** The new families add roughly 15–20K realistic clicks a month on the same rough assumptions: about 7K from district counts, 3K from superlatives, 2K from state hubs, 2K from health, 3K from national population, and 1K from India vs world. The total ceiling moves from about 53K to about **70K a month**.

**Changes to the plan**
1. **First cluster (state economy):** add the 36 "{state} economy" hub pages as the parent of each state's GDP, per capita income and growth pages.
2. **Licence checks to do now, in order of the demand they unlock:** LGD (district counts, ~370K searches), Census 2011 plus the official population projections (population, literacy, sex ratio and superlatives, ~1M+), SRS (fertility, life expectancy, mortality, ~115K), RBI state finances (debt).
3. **Candidate second cluster:** "India's states and districts". It covers how many districts in each state, the population, literacy and sex ratio of each state, and the related superlatives. It would be built after the LGD and Census licence checks.
4. **Census 2027 readiness** goes on the roadmap (templates ready before results are published).
5. **No year- or unit-variant pages, and no district pages yet.**

## Round 3: data.gov.in as a data mine (2026-12-14)

**What was checked:** the data.gov.in catalogue (API back up; `docs/data-inventory.md` B7), then a page-one check of 28 queries from the families it unlocks (`keywords/2026-12-dgi/serp-check.csv`). Search demand for the 500 new keywords is still to come from Planner.

**The honest summary.** data.gov.in is a mine for **fresh official numbers on topics where page one is PDFs and stale pages**. It doesn't help where live apps or answer boxes own the query. Ranked by fit:

| Family | Best competition score | What wins | Verdict |
|---|---|---|---|
| **MSME registrations by state/district** (Udyam, live) | 5 ("number of msme in gujarat") | Page one is old PDFs with contradictory totals | **Build.** Cheap, live, clean definitions (micro/small/medium). |
| **FDI by sector, FCI wheat/rice stock, cyber crime counts, foreign tourist arrivals, most accident-prone state** | 4 each | PDFs, paywalled newswires, conflicting provisional figures | **Build.** One clearly defined, dated number with a trend beats all of them. |
| **LGD administrative changes** ("new districts in west bengal", "how many tehsils in rajasthan") | 3 | Sources disagree after reorganisations; news mixes "announced" with "done" | **Build as a tracker:** official count, date of change, announced vs notified. Bare counts ("how many districts in UP") score 1 because of the answer box. |
| **Named mandi markets and state crop prices** ("lasalgaon onion price today", "cotton price in gujarat") | 3 | Rivals copy the same Agmarknet feed, but their "today" pages carry old data | **Build named-market and state pages** with daily min/max/modal prices, a 30-day chart and arrivals. The head terms ("mandi bhav today", "wheat price today") score 1–2: they are owned by agri apps and futures sites, and Google re-crawls a new site too slowly for "today". |
| **Crime by city** (NCRB) | 3 | News one-offs with raw counts and sensational headlines | Possible, as a neutral crime-rate-per-lakh page. Sensitive topic (§12): owner decision. |
| **VB-G RAM G / MGNREGA wage rates** | 4 for states, 2 for the national query | Parliament PDFs, stale tables | ⚠ **MGNREGA was repealed on 1 July 2026** (replaced by VB-G RAM G, 125 days). People search the *notified* rate, but the feed has the *average paid* wage. Build only once the new scheme's notified rates are sourced. |
| Air-quality history | 2 | — | Only worth it if we archive CPCB data daily from now on (cheap); it pays off in a year or more. |
| Live city AQI, dam water level today, "most polluted city" | 1 | IQAir, aqi.in, Google's AQI card; the reservoir feed lags about 8 months | **Drop.** |

**What changes**
1. Licence: **LGD is available under GODL via data.gov.in.** The district-count and village-count families no longer need a separate licence check.
2. The "daily food-price pipeline" decision becomes **"daily mandi pipeline from Agmarknet"**: the free API returns about 16,700 rows a day. Target named markets and states, not "price today" head terms.
3. New quick wins outside the economy cluster: MSME, FDI by sector, FCI stock and tourist arrivals. Each is a small set of pages with live or quarterly data and weak competition.

### Round 3 demand (Planner export 2026-12-14, India)

**Coverage:** all 500 keywords came back (`keywords/2026-12-dgi/volumes.csv`). Planner reported four "{crop} price today" / "{crop} rate today" pairs (soybean, cotton, chana, guar seed) as one merged figure, so those are counted once below.

| Family | Searches/mo (de-duplicated) | Biggest keywords | Competition | Rough clicks/mo |
|---|---:|---|---|---:|
| **Crop and mandi prices** | **~990K** (about 1.6M with round 1–2 "price today" terms: sugar, onion, wheat…) | turmeric/haldi, sarso/mustard, chana/gram, soybean, cotton, coconut, onion, wheat "rate/price today" (10K–100K each); "mandi bhav today" 10K–100K; **"neemuch mandi bhav today" 10K–100K**; Indore, Kota, Mandsaur and Bikaner mandi bhav 1K–10K | Crop head terms 2; named markets and crop × state 3 | **~10–15K** (the single largest family) |
| LGD lists and changes | ~240K (about 600K with round 2's "how many districts") | "list of districts in rajasthan" 10K–100K (after the 2023–24 reorganisation), most states 1K–10K; "largest district in india" 10K–100K; "new districts in AP/Haryana/WB" 1K–10K | Lists 2, change trackers 3, bare counts 1 | ~4–5K |
| Crime | ~71K | "safest city in india" 10K–100K; "safest state", "crime against women", "murder rate" 1K–10K; city crime rate 100–1K each | 3 (news, listicles) | ~1.5–2K, sensitive topic |
| Air quality | ~57K | "most polluted city in india" 10K–100K | 1 (IQAir, answer box) | ~0 |
| "vb g ram g" | 100K–1M | Scheme name searches (news and how to apply), not data. State wage-rate queries get no searches | — | Not a data fit |
| **The "quick wins": MSME, FDI by sector, FCI stock, tourism, road accidents** | **under 6K combined** | Mostly 10–500 each | 4–5 | **Tiny.** Easy to rank, but almost nobody searches. Build only as cheap add-ons |
| MGNREGA wage rate by state, reservoirs | ~1K | — | — | Drop |

**What people type:** "{crop} **rate** today" gets more searches than "{crop} price today", and both far more than "{crop} mandi bhav". Hindi crop names typed in Latin script are real searches ("haldi", "sarso", "makka", "lahsun", "dhaniya"), so pages should carry both names.

**What changes**
1. **The daily mandi pipeline becomes the top new opportunity.** One page per crop (national, with state and market tables), one per major market (Neemuch, Indore, Kota, Mandsaur, Bikaner, Unjha, Nizamabad…), and crop × state pages where there is demand. Daily min/max/modal prices with a 30-day chart, credited to Agmarknet via data.gov.in. The heads score only 2, so the market and state pages carry the early traffic.
2. **Downgrade the "quick wins"** (MSME, FDI, FCI, tourism): they are winnable, but nobody searches for them.
3. **LGD pages:** lead with "list of districts in {state}" plus a change tracker ("new districts in {state}"), not bare counts.
4. The overall ceiling rises from about 70K to roughly **85–90K clicks a month**, driven mainly by mandi prices. Same rough model as before.

## Competition teardown (2026-12-15)

The page-level teardown of 15 deciding queries is in `docs/competition-teardown.md` (details in `docs/competition/A–C.md`). Changes to the scores and plan above:
- **Scores revised:** per capita income of Bihar 3 → 4; state-wise per capita income 4 → 3; poorest state 3 → 3.5; mandi bhav today 2 → 1; Neemuch mandi bhav 3 (the feed covers it same-day). Others unchanged.
- **Freshness gap:** Google's AI Overview and Wikipedia lead with 2026-27 state budget projections; MoSPI-only pages look 1–2 years older. Decision pending on a labelled budget-projection card.
- **Build order inside Cluster 1:** ranking pages first (richest/poorest/per capita), then per capita by state, then GDP by state, then the calculator with year pages, then economy hubs.
- The click ceilings above still use the old scores; refresh them once the owner's Google India check is complete.

## Next

- Round 2 done (see above). Next keyword refresh: quarterly, or after launch from Search Console queries.
- Owner spot-check: search about 10 of the queries above in Google India on a phone, to confirm the US-based scores, especially the exam-style and price queries.
