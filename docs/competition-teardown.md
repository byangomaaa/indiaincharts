# Competition teardown: what ranks today and how we beat it (2026-12-15)

Before building any pages, we opened the pages that rank on page one for 15 queries that decide the first two clusters, and checked them one by one.

**Detail per query** (every competitor claim cites its URL):
- [A: state economy pages](competition/A.md)
- [B: ranking pages and the inflation calculator](competition/B.md)
- [C: mandi prices](competition/C.md)

Scores and specs in this summary come from those three files, the owner's Google India screenshot, and our own MoSPI and Agmarknet data.

## How it was done, and its limits

- **Search results.** The search tool is US-based, not Google India. Positions are a proxy.
  - The owner checked "gdp of maharashtra" on Google India (phone, logged in, 15 Dec). See `review/2026-12-google-india-check.md`.
  - That query is the only one with ground truth so far. The other 14 rows of that checklist are still open.
- **Site strength.** Measured with the Tranco top-1M list (`data/raw/tranco/2026-12-15/`). A lower rank means a stronger site.
- **Pages we could not read.** About a quarter of the pages refused automated reading (403, paywall, login, dead link). We did not get round any block. Those rows rely on search snippets and say so.
- **Not checked consistently.** Structured data and page weight. A dash means not checked, not absent.
- **Our yardsticks.**
  - MoSPI state accounts snapshot: `data/raw/prototype/nas-state-2011-12.csv`.
  - Today's full Agmarknet feed (17,267 rows, 15 Dec): `data/raw/data-gov-in/mandi/2026-12-15/current.json`.

## The six findings that matter

1. **Page one is weak on quality almost everywhere, and the weak sites are not strong domains.**
   - Every exam-prep listicle for "richest/poorest state" contradicts itself somewhere. Bihar's per capita income appears as ₹32,227, ~₹43,000 and ~₹60,337 on the same page one.
   - Four of five Wikipedia state economy articles contradict themselves (infobox vs body).
   - At least 12 mandi pages say "today" over data that is 4 days to 19 months old. Five show no prices at all.
   - Low authority can rank. On Google India, statisticstimes.com (Tranco ~165,000; tables only, a year stale) is #4 for "gdp of maharashtra".
2. **Wikipedia is the one strong competitor in Cluster 1, and Google's AI Overview quotes it.**
   - For "gdp of maharashtra", Google India shows an AI Overview first ("₹54.08 trillion … FY27", from Wikipedia's infobox). Then "People also ask", then Wikipedia.
   - Clicks below that are limited. Head-term state GDP pages score 3, not higher.
3. **Freshness gap: Google and Wikipedia lead with state *budget projections* for 2026-27.**
   - MoSPI's latest is 2025-26 (15 of 30 states), and 2024-25 is the last year that covers nearly every state.
   - A MoSPI-only page looks one to two years older than the AI Overview, although its numbers are the statistical estimates.
   - The exception: for Bihar per capita (₹76,300, 2025-26) MoSPI is *fresher* than every competitor we could read.
4. **Nobody does the basics we planned to do anyway:**
   - answer in the first sentence with year, basis and source;
   - name the measure ("richest" by GSDP or by per capita? "poorest" by income or by MPI?);
   - a CSV;
   - a crawlable SVG chart;
   - an India map (none on any ranking page);
   - `Dataset` markup;
   - "why figures differ" (budget projection vs advance estimate vs revised; NSDP vs GSDP; ₹ trillion = ₹ lakh crore).

   Our number-match test and quality gate are a competitive edge as well as a safeguard.
5. **The inflation calculator has a clear gap.**
   - No calculator on page one names an Indian price index or links a government source.
   - One operator holds 3 of the top 5 for "inflation calculator rupee" with **one page per start year** ("₹100 in 1991 → ₹967 today"). We should copy that page set.
6. **Mandi prices: the government feed is good and the re-publishers are bad. Head terms are still out of reach.**
   - Agmarknet and eNAM never rank; they are JavaScript apps with no prices in the HTML. Every result re-publishes the same feed.
   - We checked today's feed ourselves:
     - **Neemuch APMC reported 35 crop rows on the same day**, including the minor crops local Hindi blogs cover: ashwagandha, akarkara, chia, isabgol, five garlic varieties.
     - **Maharashtra cotton: 30 markets.**
     - **No row broke min ≤ modal ≤ max.** The impossible values on competitor pages come from their own processing.
     - **Turmeric is thin: 8 markets today, with no Erode or Sangli.** This is one day only; check again over 30 days.
   - The big sites have 50,000–100,000+ URLs, mostly dated or empty. We should not match that count.
   - The best competitor (maikisaan.com) updates once a day at a fixed time ("Updated 14 Dec, 2:00 PM"). A twice-daily static build can match it.

## Google India check (owner's phone, 15–16 Dec 2026)

Covers 7 of the 8 Cluster 1 queries, plus "inflation calculator india" in place of "…rupee". The mandi queries are not done yet. Rows are in `review/2026-12-google-india-check.md`. Figures marked ≈ there come from shrunken screenshots.

- **Every Cluster 1 query shows an AI Overview with a number.** Zero-click risk is high across the cluster, not just for Maharashtra. The click ceilings in `seo-opportunity.md` should use the "high" answer-box discount for all of them.
- **Google contradicts itself, and that is our opening.**
  - For "richest state in india" the AI Overview says Maharashtra has "around ₹45.3 lakh crore", the older 2024-25 MoSPI figure.
  - For "gdp of maharashtra" it says ₹54.08 trillion, the 2026-27 budget projection.
  - A page that states both, with their years and what each is, is what the "why figures differ" box is for.
- **Weak pages rank on page one:** Reddit (West Bengal economy); a Facebook post, Brainly (2019), a PU college page and Ground Report (poorest state); an X post (state-wise per capita income).
  - This supports scores of 3–3.5 for the ranking pages, even next to Wikipedia.
- **Bihar: a new competitor and a trap.**
  - Bihar's own e-Statistics dashboard ranks #3.
  - The AI Overview quotes the Bihar Economic Survey: ≈ ₹76,490 per capita for **2024-25**. MoSPI's figure is ₹76,300 for **2025-26** (and ₹69,211 for 2024-25).
  - Two near-identical numbers with different years will confuse readers unless the page explains the difference: state DES vs MoSPI vintage, NSDP basis.
  - Score stays 4, but the explanation is mandatory on this page.
- **Inflation calculator ("…india"):**
  - No calculator widget appears. SEBI's investor site is #1, then brokers and mutual funds.
  - in2013dollars is the only site with past price history.
  - The suggested search "inflation calculator india from 2000 to till date" shows that people look for past values under this wording too.
  - Score stays 2 for the head term. Year pages remain the way in.
- **Suggested searches as people type** add "2026", "in rupees", "in dollars / billion dollars", "district wise", and comparisons ("Bihar and Jharkhand", "Bihar and Maharashtra"). This confirms the units box and neighbour comparisons in the state page spec.

## Revised winnability

Scale: 1–5 for a new domain within 12 months; 5 means easy. Earlier scores are from the October and December page-one checks.

| Query | Earlier | Now | Why it moved, or what decides it |
|---|:-:|:-:|---|
| per capita income of bihar | 3 | **4** | Competitors are stale or unreadable. MoSPI gives us 2025-26, fresher than anyone |
| gdp of madhya pradesh | 4 | **4** | Wikipedia ×3 and IBEF. Two published FY26 figures (₹16.70 vs ₹16.94 lakh crore) go unexplained |
| gdp of maharashtra | 3 | **3** | Confirmed on Google India: AI Overview + Wikipedia on top. Slots #3–5 (MIDC, statisticstimes, a PDF) are beatable |
| west bengal economy | — | **3** | Broad intent; needs a real hub page |
| gdp of assam | — | **4 on competition, blocked on data** | Assam (and Haryana) are missing from MoSPI. A second source is needed |
| poorest state in india | 3 | **3.5** | Stale (2011-12) and contradictory. Nobody uses NITI Aayog's MPI 2023 |
| richest state in india | — | **3** | Listicles with FAQ markup. Answer box likely (inferred) |
| state wise per capita income india | 4 | **3** | Wikipedia (budget-based 2025-26) and statisticstimes are fresher than we first thought |
| state wise gdp of india | — | **2.5** | Wikipedia ×2 + statisticstimes; about one slot open |
| inflation calculator rupee | 3 | **3**, year pages 4 | Head term held by one operator. The year-page long tail is open |
| inflation calculator india | 2 | **2** | Broker lead-generation tools that only project forward; different intent |
| cotton price in maharashtra | 3 (Gujarat) | **3** | Stale archives and ₹0 pages. Feed covers 30 markets |
| neemuch mandi bhav today | — | **3** (was 2 in teardown C) | Raised because the feed covers Neemuch same-day, including minor crops. Rivals are tiny Hindi blogs |
| turmeric rate today | — | **3** for the head; market pages depend on coverage | Page one is poor (2018 news, blank pages). Feed coverage is thin |
| soybean rate today | 2 | **2** | Head term needing daily freshness. Aged re-publishers hold it |
| mandi bhav today | 2 | **1** | Brands, YouTube and Facebook; navigational. Build as a hub only |

## How we beat it: specs per page type

These are summaries. Each detail file ends with the full spec.

### State metric page ("gdp of {state}", "per capita income of {state}")

- **Title:**
  - `GDP of {State} {FY}: ₹{x} lakh crore (${y} billion)`.
  - Use the data year, never a later calendar year. ClearTax titles "2026" over 2024-25 data.
- **First sentence:** latest MoSPI value, year, stage (advance/provisional estimate), price basis, rank, share of India, source.
  - Then, *if approved*, one labelled line: "The state budget projects ₹X for 2026-27 (a budget estimate, not a statistical estimate)."
- **Units searchers ask for, stated together:** ₹ lakh crore = ₹ trillion, and US$ billion with the exchange rate named.
- **Table:** every year from 2011-12, nominal and real, with growth, rank and stage. Show revisions ("2024-25 revised from ₹45.49 to ₹46.22 lakh crore"). CSV download.
- **Charts:** SVG trend chart (nominal vs real); rank or share of India over time; for per capita, state vs neighbours vs India.
- **"Why figures differ" box.** No competitor has one.
- **Rank box:** "Rank among states", linking to the ranking page. This answers the "Who is the no. 1 GDP state?" question that Google shows inside state queries.
- **FAQ from Google India's "People also ask":**
  - "Is Maharashtra a $1 trillion economy?" (answer with the current figure only, no projection)
  - "Maharashtra vs Tamil Nadu GDP"
- **Markup:** `Dataset` + `BreadcrumbList`. `FAQPage` only for real questions.

### Ranking page ("richest/poorest state", "state wise per capita income/GDP")

- **The answer names the measure.**
  - "Largest economy: Maharashtra (GSDP). Highest income per person: {state} (per capita NSDP, {FY})."
  - Poorest: lowest per capita income *and* highest MPI share (NITI Aayog 2023), each with its year.
  - Neutral wording ("lowest", not "worst").
- **Rank on one common MoSPI year, and say which.** Cover all 36 states and UTs, and explain each blank (Haryana, Assam, states with no 2025-26 figure).
  - Budget projections, if approved, go in a labelled, unranked column.
- **India choropleth map** with official boundaries. No competitor has a map.
- **Rest of the page:** bar chart with the national average marked, sortable table, CSV, freshness line ("Data: {FY}, MoSPI release {date}; next release {month}").

### Inflation calculator (`/tools/inflation-calculator/`)

- **Name the index.** A linked series: CPI-IW for long history, CPI Combined from 2013. Users can choose CPI, CPI-IW, CPI-AL/RL or WPI. Each index shows its base year and publisher.
- **Two modes:**
  - "Past → today" (default).
  - "Future cost at x%", which serves the "…india" intent. Its default rate is computed from the data, not an invented 6%.
- **Year pages:** `/tools/inflation-calculator/{year}/`, titled "₹100 in {year} is worth ₹{x} today ({latest month})", each with its own computed facts.
- **Monthly update on CPI release day.** State whether each rate is monthly or annual; both page-one calculators mix them.
- **Verify first:** a competitor claims CPI moved to a 2024=100 base in 2026. That changes the linking factor.

### Mandi family (only after the pipeline decision)

- **Launch set of about 400 evergreen pages:**
  - 40 crop pages;
  - about 150 crop × state pages;
  - about 100 named-market hubs (Neemuch, Indore, Mandsaur, Kota…);
  - about 100 crop × market pages where there is demand.
- **Then grow to 3,000–4,000** under the quality gate, staying well under the 15,000-file switch point.
- **No dated archive URLs.**
- **Honest dates.** "Today" only when the data is today; otherwise "Latest ({date})". The title carries price and date, in English plus the Hindi crop name (haldi, sarso, kapas).
- **Validation:** min ≤ modal ≤ max, an outlier flag, and one unit (₹/qtl, plus ₹/kg).
- **History on the same URL:** a 30-day table and a 1-year chart with the MSP line. This needs our own daily snapshots, because the feed holds only the current day.
- **Twice-daily build,** about 14:00 and 21:00 IST. Check against the feed's actual arrival times.

## What to build first (proposed)

Cluster 1 stays first. The order inside it changes:

1. **Per capita income ranking + "richest state" + "poorest state" pages.** These are the weakest page-one results, and they hold the cluster's internal links together.
2. **"Per capita income of {state}" pages,** Bihar first, where we are fresher than anyone.
3. **"GDP of {state}" pages.** MP-type states (score 4) are the early wins. Maharashtra still ships, for the cluster's links.
4. **Inflation calculator + year pages,** after the CPI-IW licence check and the base-year check.
5. **"{state} economy" hubs** last in Cluster 1, because their broad intent needs the other pages to link to.

Launch all states together, so sibling and ranking links reinforce each other. Do not ship Assam or Haryana pages until a second source is approved.

**Cluster 2 (mandi):** on hold. The owner decided not to start saving the daily feed yet (2026-12-15); history will start on the day saving begins.

## Decisions needed from the owner

**Owner's answers (2026-12-15):** 1–3 accepted (licence checks to do); 4: do not start saving the mandi feed yet; 5: in progress. Recorded in `decisions.md`.

**Licence check outcomes (2026-12-16):**
- **Budget projections:** free reuse for Rajasthan, Bihar, West Bengal and UP. Maharashtra, MP, Assam and Karnataka ask for a permission email first, and Gujarat needs approval. Tamil Nadu has no terms. See `licences/state-budgets.md`.
- **RBI:** usable with credit and without modification. Links to RBI pages other than the home page need permission, so source URLs are printed as text. Assam and Haryana coverage is unconfirmed until the Handbook PDF is downloaded by hand.
- **CPI-IW:** blocked until the Labour Bureau gives permission. The calculator launches on MoSPI CPI (from 2013), CPI-AL/RL (from 1999) and WPI (from 1953-54, labelled as a wholesale index). See `licences/labour-bureau.md`.

1. **State budget projections (2026-27).** Show them as a labelled, unranked card on state pages?
   - Recommendation: **yes**, taken from each state's own budget or economic survey documents (not PRS, whose own terms would need checking).
   - Needs a licence check.
   - Without it, our state pages look a year or two out of date next to Google's answer.
2. **Second source for Assam and Haryana** (and blanks in other states).
   - Recommendation: the **RBI Handbook of Statistics on Indian States**. It covers every state in one table, and the RBI licence check is already on the pending list.
3. **CPI-IW (Labour Bureau) licence check** for the calculator's long history.
4. **Mandi:**
   - Approve saving the daily feed from now (a small scheduled fetch; free).
   - Later, decide on the page family.
   - The licence is already covered: GODL via data.gov.in. We only add the dataset to `licences/data-gov-in.md`.
5. **Google India check:** the remaining 14 queries in `review/2026-12-google-india-check.md`. A normal tab is fine; screenshots are enough. These confirm or correct the US-based positions above.
