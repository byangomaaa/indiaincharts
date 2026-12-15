# Teardown B: ranking pages and the inflation calculator

Run 2026-12-14/15 for IndiaInCharts (a new domain with no authority yet).

**Method and limits**
- **Search results.** These come from the WebSearch tool. It is **US-based, not Google India**, and positions follow the tool's order. Google.co.in will differ. The owner's phone check on 15 Dec 2026 confirmed that India shows an AI Overview and "People also ask" for "gdp of maharashtra", and the same is likely for the ranking queries (inferred). Positions are approximate; recheck them from an Indian IP before deciding anything.
- **Duplicates.** AMP and duplicate URLs of one page count as one position. A second page from a domain already listed keeps its own position.
- **How pages were read.**
  - Page text: WebFetch.
  - JSON-LD types, `<title>` and chart libraries: one plain `curl` GET of the raw HTML each, with a generic user agent and no bypass.
  - "Could not fetch" means the server returned 403, 404 or 410. No other route was tried.
- **Authority proxy.** Tranco top-1M rank of the registrable domain, from the 2026-12-15 list (`data/raw/tranco/2026-12-15/top-1m.csv`). Lower is stronger; "—" means not in the top 1M.
- **Estimates.** Word counts and some layout notes are estimates from the fetch model, so treat them as approximate. Anything not observed directly is marked **(inferred)**.
- **Abbreviations.**
  - PCI: per capita income
  - NSDP / GSDP: net / gross state domestic product
  - cur: current prices
  - const: constant 2011-12 prices
  - LC: lakh crore

**Reference points for "is it current?"** (all observed in this run unless marked)
- **Per capita NSDP.** RBI Handbook Table 10 (constant prices, dated 29 Aug 2025) runs to **2024-25**, but **15 of 33 states/UTs are blank** for that year, including Bihar, UP and Delhi (https://rbi.org.in/Scripts/PublicationsView.aspx?id=23184). 2023-24 is the latest year that is nearly complete (https://rbi.org.in/Scripts/PublicationsView.aspx?id=22484).
- **GSDP/NSDP.** RBI Table 6 (NSDP const, dated 31 Jul 2026) runs to **2025-26**, with **18 of 33 blank**. Its note says "Data for Assam, Haryana and Nagaland is taken as of August 1, 2025, because MoSPI's April 15, 2026 release did not include it" (https://rbi.org.in/scripts/PublicationsView.aspx?id=23831). This confirms our known Haryana gap and shows RBI's workaround.
- **Poverty.** NITI Aayog's National MPI 2023 (data from NFHS-5, 2019-21) is the current official state-wise poverty measure. Bihar's headcount is about 33.8% (inferred from memory; **verify before use**).

---

## 1. "richest state in india"

| Pos | URL | Domain (Tranco) | Type | H1 | Direct answer in first ~100 words? | Metric (stated?) | Latest data yr / current? | States |
|---|---|---|---|---|---|---|---|---|
| 1 | https://testbook.com/static-gk/richest-state-in-india | testbook.com (2,031) | Edtech/exam-prep | "Richest State in India – Get List of 10 Richest & Most Powerful GDP States in India" | Yes: "In India, Maharashtra is considered to be the richest state in India" | GSDP total, in USD bn. Doesn't say nominal or real. Switches to PCI for "poorest" | **No year stated** and no source. Stale (inferred: MH "$400 bn" ≈ 2022-23) | 10; no UTs, no Haryana |
| 2 | https://zeenews.india.com/web-stories/travel/10-richest-states-in-india-2621016 | india.com (10,951) | News web story | **Could not fetch** (WebFetch 404, curl 403) | — | — | — | — |
| 3 | https://blog.mysiponline.com/richest-state-in-india | mysiponline.com (—) | Finance blog (mutual-fund distributor) | "Richest State in India 2025 \| Updated GDP Ranking by Experts" | Yes: "The answer is Maharashtra, which stays on top as India's richest state by GDP" | Mixes GDP share and PCI with no definition; nominal or real not stated | "As on 01-11-2025", plus cells marked "FY 2023–24". Years are mixed | 10 |
| 4 | https://vedantu.com/general-knowledge/indias-richest-and-poorest-states | vedantu.com (9,173) | Edtech | "India's Richest and Poorest States: Statewise GDP & Income" | No; opens "India is a land of contrasts…" | PCI (stated). The FAQ instead uses GSDP for richest and MPI for poorest | Labelled "2023-24". Mixes RBI constant-price values with "approx*" values (see errors) | 10 richest + 10 poorest |
| 5 | https://www.adda247.com/school/top-10-richest-states-in-india/ | adda247.com (7,754) | Edtech | "Richest State in India- Check Top 10 Powerful, Most Developed, Highest GDP States" | Yes: "Maharashtra, is the Richest State in India with a Gross State Domestic Product (GSDP) of 38.79 Lakh Crores." | GSDP total (stated), plus a per capita NSDP column. Nominal or real not stated | GSDP is "FY 2023-24" projected; NSDP is FY 2022-23. 1–2 years stale | 10 |

| Pos | HTML table | Chart/map | CSV | Source cited / linked | Visible date | ~Words | JSON-LD | FAQ | Ads / UX | Errors spotted |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Y, 10×4 (USD bn) | None; photos and banners only | No (PDF behind login) | None | None ("© 2014-2024") | ~2,000 | FAQPage(10), BreadcrumbList, WebPage, Organization | Y (10) | Heavy: SuperCoaching promos, app overlay, ~10 "Download PDF" login gates; 822 KB of HTML | See note R1 |
| 3 | Y, 10×4 (PCI ₹ lakh, GDP share %) | Images only; "State-wise GDP Growth Trends" is a picture | No (PDF) | None | Published 10 Nov 2025 | ~1,500–2,000 | BlogPosting, WebPage, Organization | Y (5) | Digital-gold and mutual-fund promos inside the article | See note R3 |
| 4 | Y, 2 tables of 10×3 | None | No (PDF) | Names NITI Aayog, MoSPI and RBI; **none linked** | None ("© 2026") | ~1,100 | FAQPage(12), Article, BreadcrumbList, ItemList, AggregateRating | Y (12) | Course and coupon banners | See note R4 |
| 5 | Y, 10×4 | None | No | None | Published 23 May 2024 | ~3,000 | NewsArticle, FAQPage(5), BreadcrumbList | Y (5) | App banners, Rs 9,999 course cards, unrelated sidebar posts | See note R5 |

Errors spotted, by position:
- **R1 (Testbook).**
  - The intro says Tamil Nadu "is third"; the table puts it second.
  - GSDP claims in the body contradict the table:
    - Tamil Nadu: "over $300 billion" in the body, 265.49 in the table.
    - Gujarat: "over $150 billion" in the body, 259.25 in the table.
    - Andhra Pradesh: "over $150 billion" in the body, 138.19 in the table.
  - The body's order (Telangana 7th, West Bengal 8th) differs from the table's.
- **R3 (mysiponline).**
  - The text says Maharashtra contributes "3% of India's GDP"; the table says 13.30%. Gujarat is "1%" in the text against 8.1%.
  - UP (8.4% share) is ranked below Karnataka (8.2%).
  - It says "Karnataka takes the lead … by per capita income", but the table lists Telangana (3.83) and Tamil Nadu (3.50) above Karnataka (3.31).
- **R4 (Vedantu).**
  - Goa is 3,57,611 in the table but "Over ₹5,10,000" in the FAQ.
  - Bihar is 32,227 in the table but "₹43,000 (2023–24)" in the FAQ.
  - Puducherry (1,45,921) is ranked above Karnataka (1,91,000).
  - Sikkim's 2,92,339 and Bihar's 32,227 match RBI's **constant-price** 2023-24 values (292,339 and 32,174; https://rbi.org.in/Scripts/PublicationsView.aspx?id=22484). They are mixed with rounded "approx" values, so price bases are mixed (inferred).
- **R5 (Adda247).**
  - Maharashtra's GSDP appears three ways: "38.79 Lakh Crores", "over $400 billion" and "$28,18,55,457" (no unit).
  - The FAQ names UP and West Bengal among the top per-capita states, but the table gives them 0.83 and 1.41 lakh.
  - One table mixes GSDP for FY24 with NSDP for FY23.
  - It contains "the United States has a large number of power plants".

- **Who dominates.** Exam-prep and edtech sites (Testbook, Adda247, Vedantu) and one mutual-fund blog. All are listicles with no linked primary source. No government page and no Wikipedia appear in the top 5 (US results).
- **Weakest result.** mysiponline (https://blog.mysiponline.com/richest-state-in-india): not in the Tranco list, self-contradicting and unsourced. Testbook ranks #1 despite many contradictions and no data year.
- **Gaps we can exploit.**
  - No page gives both readings in one sentence: largest economy is Maharashtra; highest income per person is Sikkim, Goa or Delhi, depending on the year and price basis.
  - No page has a table of all states, a source link, a data year in the answer, a chart or a CSV.
- **Ranking questions inside state queries.** India shows "Who is the no. 1 GDP state in India?" in the PAA box for "gdp of maharashtra" (owner check). State pages should carry a "Rank among states" box that links here.
- **Winnability: 3/5.** Content quality is very weak. However, the sites have high authority and FAQ markup, and an AI Overview probably sits above them in India (inferred).

---

## 2. "poorest state in india"

| Pos | URL | Domain (Tranco) | Type | H1 | Direct answer in first ~100 words? | Metric (stated?) | Latest data yr / current? | States |
|---|---|---|---|---|---|---|---|---|
| 1 | https://testbook.com/static-gk/poorest-state-in-india | testbook.com (2,031) | Edtech | "Poorest States in India – Get List of Underdeveloped States with Highest Poverty Rate in India" | Hedged: "On Poverty Indexes, Bihar is one of the poorest states in the country." | No single metric. The table shows "% below poverty line" with a note "MPI 2021", but uses Tendulkar poverty lines from 2009-10 / 2011-12 | Mixes the MPI 2021 baseline with 2011-12 BPL. **Not MPI 2023** | 28 states + 8 UTs + All India (many "–") |
| 2 | https://www.mapsofindia.com/answers/states/which-is-the-poorest-state-in-india/ | mapsofindia.com (33,362) | Reference/answers | "Which is India's Poorest State?" | Yes, but **outdated**: "As per the Annual Report of Reserve Bank of India published in 2013, Chhattisgarh is the poorest state in India" | % below poverty line (Tendulkar), stated | **2011-12**, about 14 years stale | 36 + India |
| 3 | https://blog.mysiponline.com/poorest-states-in-india | mysiponline.com (—) | Finance blog | "Top 10 Poorest States in India (2026): Detailed Analysis" | No; opens "India has experienced remarkable economic growth…" | Claims NITI's MPI, but the table ranks by "Approx. Per Capita Income (₹)" with no year | PCI year not stated | 10 |
| 4 | https://www.mapsofindia.com/answers/india/indias-poorest-state/ | mapsofindia.com (33,362) | Answers | **Could not fetch** (404) | — | — | — | — |
| 5 | https://vedantu.com/general-knowledge/indias-richest-and-poorest-states | vedantu.com (9,173) | Edtech | Same page as Q1 #4 | No | PCI table. The FAQ uses MPI and "over 33% … below poverty line" | "2023-24" | 10 poorest |

| Pos | HTML table | Chart/map | CSV | Source linked? | Visible date | ~Words | JSON-LD | FAQ | Ads / UX | Errors spotted |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Y, 37×4, plus a GDP table of 11×3 | Infographic image | No (PDF, partly behind login) | Names Tendulkar, OPHI and UNDP; none linked | None | ~2,500 | FAQPage(10), BreadcrumbList | Y (10) | Very heavy: sign-up overlay, ~10 PDF gates; 831 KB of HTML | See note P1 |
| 2 | Y, 37×3 | Static map image of India | No | RBI 2013 and NITI SDG Index 2019-20; not linked | Published 27 Oct 2020 | ~350 + table | Article, BreadcrumbList | No | Light; AdSense present | See note P2 |
| 3 | Y, 10×4, plus an MPI table of 3×2 | Header image only | No (PDF) | Names NITI and Economic Survey 2025-26; none linked | Published 28 Mar 2026 | ~2,500–2,800 | BlogPosting | Y (5) | Fund mega-menus, digital-gold promos | See note P3 |
| 5 | See Q1 #4 | | | | | | | | | See note P5 |

Errors spotted, by position:
- **P1 (Testbook).**
  - The body calls Bihar the "Fifth Poorest State"; the intro and FAQ call it the poorest.
  - Bihar's figure is 33.74% in its section but 51.91% in the table, and six more section-vs-table mismatches exist.
  - Karnataka (13.2%, "240 billion USD") appears among the "10 poorest".
  - The FAQ puts UP among the 5 richest states.
- **P2 (mapsofindia).**
  - Presents 2011-12 data as current.
  - Spells "Jharkand".
  - Shows Andhra Pradesh and Telangana both at 9.2 (the undivided state's figure) with no note.
- **P3 (mysiponline).** It says MPI defines the ranking, but the table uses PCI. It gives **Bihar "~₹60,337"**, against 32,227 and ~43,000 on Vedantu.
- **P5 (Vedantu).** Bihar is both 32,227 and ₹43,000 on the same page. It also mixes MPI with "below poverty line".

- **Who dominates.** Testbook, plus two thin pages from mapsofindia. Further down are Business Standard's 2021 story on NITI's MPI and a Wikipedia poverty list (seen in the result list; not fetched).
- **Weakest result.** mapsofindia #2: it answers "Chhattisgarh" from 2011-12 data in about 350 words.
- **Gaps we can exploit.**
  - No page makes the measure explicit. None uses NITI Aayog MPI 2023 with a link.
  - Bihar's per capita income appears as **32,227, ~43,000 and ~60,337** with no year or price basis. A page that reconciles these figures stands out and is easy for AI answers to quote.
  - No page has a map, a full sortable table or a CSV.
- **Winnability: 3.5/5.** The results are stale and contradict themselves, and two of the five are thin. Use the neutral wording that CLAUDE.md §12 requires: "lowest per capita income" and "highest share in multidimensional poverty".

---

## 3. "state wise per capita income india"

| Pos | URL | Domain (Tranco) | Type | H1 | Direct answer? | Metric (stated?) | Latest data yr / current? | States |
|---|---|---|---|---|---|---|---|---|
| 1 | https://en.wikipedia.org/wiki/List_of_Indian_states_and_union_territories_by_GDP_per_capita | wikipedia.org (36) | Wikipedia | "List of Indian states and union territories by GDP per capita" | No; the lead is a definition | Main table: GSDP per capita, cur, in ₹ and US$. History table: NSDP per capita, cur. The infobox says NSDP | **2024-25 and 2025-26**. Five entities have 2024-25 only; three are blank. Sources: PRS "Analysis of State Budgets", StatisticsTimes and RBI | 36 rows (33 with data) |
| 2 | https://www.indiabudget.gov.in/economicsurvey//doc/stat/tab1.11a.pdf | indiabudget.gov.in (102,254) | Government PDF (Economic Survey appendix, Table 1.11A) | **Could not fetch** (403) | — | Per capita NSDP, cur (per the search snippet) | 2016-17 to 2024-25 (search snippet, inferred) | All (inferred) |
| 3 | https://rbi.org.in/Scripts/PublicationsView.aspx?id=22484 | rbi.org.in (13,739) | Government statistics table (RBI Handbook Table 10) | "Table 10 : Per Capita Net State Domestic Product - State-wise (At Constant Prices)" | No text at all | Per capita NSDP, const (stated) | 2023-24, with 8 blanks; older edition | 33 + All-India |
| 4 | https://rbi.org.in/Scripts/PublicationsView.aspx?id=23184 | rbi.org.in (13,739) | Same table, newer edition | Same | No | Same | 2024-25, with **15 of 33 blank** | 33 + All-India |
| 5 | https://indiabudget.gov.in/budget2022-23/economicsurvey/doc/stat/tab111a.pdf | indiabudget.gov.in (102,254) | Government PDF (Economic Survey 2022-23, inferred from the URL) | Fetched, but the PDF text could not be extracted | — | Per capita NSDP (inferred) | ≤2021-22 (inferred); **stale** | — |

| Pos | HTML table | Chart/map | CSV | Source linked? | Visible date | ~Words | JSON-LD | FAQ | Ads / UX | Errors spotted |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Y: main 36×6, history 33×16 (2011-12 → 2024-25), PPP 33×3 | One static image | No | Yes | Last edited 13 Dec 2026 | ~1,200–1,500 | Article | No | Clean | See note C1 |
| 3 | HTML table, plus XLSX and PDF | No | **XLSX** | NSO named | Table dated 13 Sep 2024 | Table only | — | No | No explanation at all | Blank cells shown as "." with no explanation |
| 4 | HTML table, plus XLSX and PDF | No | **XLSX** | NSO | Table dated 29 Aug 2025 | Table only | — | No | — | See note C4 |

Errors spotted, by position:
- **C1 (Wikipedia).**
  - The title says "GDP per capita", the body says GSDP and the infobox says NSDP. GSDP and NSDP tables are mixed on one page.
  - Number formats are mixed ("₹763,749" vs "₹4,25,099").
  - No exchange rate is given.
  - The "Jammu & Kashmir*" asterisk is never explained.
- **C4 (RBI, newer edition).** The latest column is half empty, so a naive top/bottom read is misleading: Karnataka, TN and Haryana come out top, and MP, Meghalaya and Assam come out bottom.

- **Who dominates.** Wikipedia and primary sources (RBI, Economic Survey). Searchers want the table.
- **Weakest result.** #5, an old Economic Survey PDF. The RBI pages have no text, use constant prices only and have a half-empty latest year.
- **Gaps we can exploit.**
  - No page offers a complete, single-year, current-price, all-state HTML table with the national average, ranks and "% of national average".
  - No page has a map or a direct answer sentence.
  - Wikipedia's mix of GDP, GSDP and NSDP leaves room for a page that defines its metric clearly.
- **Winnability: 3/5.** Wikipedia keeps #1. The government PDFs and text-free RBI tables can be beaten by a fast HTML page with an answer and a CSV.

---

## 4. "state wise gdp of india"

| Pos | URL | Domain (Tranco) | Type | H1 | Direct answer? | Metric (stated?) | Latest data yr / current? | States |
|---|---|---|---|---|---|---|---|---|
| 1 | https://en.wikipedia.org/wiki/List_of_Indian_states_and_union_territories_by_GDP | wikipedia.org (36) | Wikipedia | "List of Indian states and union territories by GDP" | No | Nominal GSDP (stated); US$ at 88.48 per dollar | Main table labelled "2025"; image labelled "FY 2025-26"; history to 2022-23. Year labels are mixed | 33; missing Ladakh, Lakshadweep, DNH&DD |
| 2 | https://www.statisticstimes.com/economy/india/indian-states-gdp.php | statisticstimes.com (165,127) | Statistics site | "Indian states by GDP" | Yes: "Maharashtra has the largest state economy in India, ranking first among states and union territories by GSDP." | GSDP cur (crore) and const 2011-12 (stated) | FY 2025-26 and 2024-25 from MoSPI. **Current** | 34 rows + India |
| 3 | https://rbi.org.in/scripts/PublicationsView.aspx?id=23831 | rbi.org.in (13,739) | Government statistics table (RBI Handbook Table 6) | "Table 6 : Net State Domestic Product - State-wise (At Constant Prices)" | No | **NSDP**, const, ₹ crore. Not GSDP | 2025-26, with 18 of 33 blank | 33 |
| 4 | https://wikiwand.com/en/List_of_Indian_states_by_GDP | wikiwand.com (5,929) | Wikipedia mirror | **Could not fetch** (403); mirrors #1 (inferred) | — | — | — | — |
| 5 | https://en.wikipedia.org/wiki/Comparison_between_Indian_states_and_countries_by_GDP_(PPP) | wikipedia.org (36) | Wikipedia; served the same article as #1 | Same as #1 | No | Same as #1 (has a PPP heading, but no PPP figures were seen) | Same as #1 | 33 |

| Pos | HTML table | Chart/map | CSV | Source linked? | Visible date | ~Words | JSON-LD | FAQ | Ads / UX | Errors spotted |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Y: 33×5, a 33×13 history table and a growth table | Static bar image "FY 2025-26 GSDP in ₹ Lakh Crores" | No | Inline references | Not shown | ~150 of prose | Article (inferred) | No | Clean | See note G1 |
| 2 | Y, 35×8 | **amCharts script loaded**, so probably an interactive chart (inferred) | No | Yes: MoSPI eSankhyiki, linked | "Date: 13 Oct 2026" | ~250 of prose | **None** | No | AdSense (8 `adsbygoogle` references); the 8-column table is hard to use on a phone | See note G2 |
| 3 | HTML table, plus XLSX and PDF | No | XLSX | NSO, with notes | Table dated 31 Jul 2026 | Table only | — | No | — | Wrong metric for the query; more than half of the latest column is blank |

Errors spotted, by position:
- **G1 (Wikipedia).**
  - **The column header says "lakh crore" but the values are in crore.** "₹4,939,355" is ₹49.39 LC.
  - Puducherry (51,785) is ranked above Manipur (54,680).
  - Punjab links to Punjab, Pakistan.
  - The lead carries an "[update]" tag.
- **G2 (StatisticsTimes).**
  - The ranking uses FY24-25, but the first column shown is FY25-26. On FY25-26 figures, Karnataka (3,281,065) would rank above UP (3,100,914).
  - The text says Delhi "ranks 12th"; the table shows 13th.
  - The text calls Ladakh the smallest economy, but its row is blank.
  - Blank cells ("-") are not explained.

- **Who dominates.** Wikipedia (two results plus a mirror) and StatisticsTimes. StatisticsTimes is the realistic model: a small domain (Tranco ~165K) with plain HTML, a MoSPI link and AdSense.
- **Weakest result.** The RBI NSDP table, which answers a different metric from the one asked.
- **Gaps we can exploit.**
  - Wikipedia's crore vs lakh-crore error.
  - No page gives the share of India's GDP with a stated year and a complete list, or explains the blanks (Haryana, via RBI's note).
  - No page shows real growth next to size.
  - No page offers a CSV, an India map or Dataset markup.
- **Winnability: 2.5/5.** Wikipedia takes two slots and StatisticsTimes is fresh, which leaves about one slot open.

---

## 5. "inflation calculator rupee" (and "inflation calculator india")

**The two queries have different intents.**
- **"…rupee"** returns **historical** converters, which use actual CPI history.
- **"…india"** returns **forward-looking** calculators from brokers, which compound an assumed rate.
- One URL can serve both with two modes. Its title should lead with the historical intent.

### 5a. "inflation calculator rupee": top 5

The main table covers each result's identity, data and coverage. Inputs, outputs, sources, markup and errors follow in the notes below it.

| Pos | URL | Domain (Tranco) | Type | Title / H1 | Direct answer | Index / base year stated? | Years | Value-of-₹X-in-year-Y pages |
|---|---|---|---|---|---|---|---|---|
| 1 | https://officialdata.org/india/inflation | officialdata.org (147,969) | Calculator/data site | "India Inflation Calculator: World Bank data, 1958-2026 (INR)" / "India Inflation Calculator" | Yes: "₹100 in 1958 is equivalent in purchasing power to about ₹10,641.31 today" | "OECD and World Bank" CPI. **Neither the series nor the base year is named** | 1958–2026, annual; 2026 marked "not final" | **Yes**: `/india/inflation/{year}` (https://www.officialdata.org/india/inflation/1991, titled "₹100 in 1991 → ₹967.15 today") |
| 2 | https://in2013dollars.com/india/inflation | in2013dollars.com (56,147) | Same operator as #1 | Same as #1 | Same | Same | Same | Yes, plus an `?amount=` parameter (https://www.in2013dollars.com/india/inflation/2017?amount=300, seen in the results) |
| 3 | https://inflationtool.com/indian-rupee | inflationtool.com (534,776) | Calculator site | "INR Inflation Calculator - Indian Rupee (1957-2026)" | Yes, as a worked example (₹100 in Jan 1957 = ₹11,733.53 in Oct 2026) | "CPI" or "RPI" dropdown. **No series, base year or agency named** | Jan 1957–Oct 2026, **monthly** | **Yes**: `/indian-rupee/{YYYY}-to-present-value`, 69 pages |
| 4 | https://sharpely.in/calculators/inflation-calculator | sharpely.in (—) | Fintech calculator | "Inflation Calculator - What Today's Money Is Worth Later" | Example only | **Forward-looking; 6% default rate**. No index | Not applicable (1–15 years) | No |
| 5 | https://www.officialdata.org/india/inflation/1991 | officialdata.org (147,969) | Year page of #1 | "₹100 in 1991 → ₹967.15 today \| India Inflation Calculator" | Yes: "₹100 in 1991 is equivalent in purchasing power to about ₹967.15 today" | As #1 | 1991–2026 | It is one |
| 6 (ref) | https://www.motilaloswal.com/calculators/inflation-calculator | motilaloswal.com (64,633) | Broker calculator | "Inflation Calculator - Check Impact on Value Over Time Online \| Motilal Oswal" | No | Forward-looking. Quotes "6.77% (October 2022)" via Forbes Advisor | — | No |

Details by position:
- **#1 officialdata.org**
  - Inputs: 4 (amount, start year, end year, future rate).
  - Results: cumulative %, average annual rate (7.10%) and the CPI for both years.
  - Charts and data: Chart.js canvas charts, a year-by-year table and a CSV/Excel download.
  - Source and date: links only the OECD homepage. Updated 10 Dec 2026.
  - Size and markup: ~1,000 words. JSON-LD: WebApplication, BreadcrumbList.
  - FAQ and ads: no FAQ; light ads.
  - Errors:
    - The 2026 rate is 6.09% in the headline but 6.06% in the table.
    - The publisher is named inconsistently.
- **#2 in2013dollars.com.** Template, data and output are the same as #1. **Duplicate content:** officialdata.org's `rel=canonical` points to in2013dollars.com, yet both pages rank.
- **#3 inflationtool.com**
  - Inputs: 7 (country, frequency, index, amount, start month/year, end month/year).
  - Explanation: a ratio formula and a compound-growth formula.
  - Charts and data: a timeline chart, a monthly table of 838 rows and no CSV.
  - Source and date: "official government and international reports", not named or linked. No date shown.
  - Size and markup: ~400 words, no JSON-LD, no FAQ, no ads seen.
  - Errors:
    - It labels 0.57% as the "average annual" rate, but that is the monthly rate.
    - The worked result doesn't match 172.65/1.47 × 100 (rounding not explained).
    - It offers an "RPI" option, which is not a series India publishes (inferred).
- **#4 sharpely.in**
  - Inputs and results: 3 inputs; shows future cost and purchasing power lost.
  - Charts and data: a table for years 1–15, no chart.
  - Source: none.
  - Size and markup: ~650 words. JSON-LD: FAQPage(3), SoftwareApplication.
  - Ads: login and referral prompts.
  - Error: claims CPI "has mostly stayed between 4% and 7% over the past decade", unsourced (CPI was below 4% in 2017–19; inferred).
- **#5 officialdata.org/1991.** Same template as #1, with the same 6.09% vs 6.06% inconsistency.
- **#6 motilaloswal.com**
  - Inputs: 3. No chart and no table.
  - Size and markup: ~2,000 words; no JSON-LD found (probably rendered in the browser; inferred); about 12 FAQs.
  - Ads: demat and PMS lead-generation.
  - Errors:
    - Says the RBI "calculates CPI and WPI". In fact NSO/MoSPI and the Office of the Economic Adviser do.
    - Its inflation rate is stale (Oct 2022).

### 5b. "inflation calculator india": top 5 (comparison)

| Pos | URL | Domain (Tranco) | Mode / index | Inputs | Chart / table | Source / date | JSON-LD | FAQ |
|---|---|---|---|---|---|---|---|---|
| 1 | https://anandrathi.com/calculators/inflation-calculator | anandrathi.com (302,417) | Forward-looking (1–50 years). A separate box shows CPI for Aug 2026 (4.83%) and Sep 2026 (5.54%) and says CPI "moved to a 2024=100 base year in 2026" | 3 | No chart; 10-year table | MoSPI named, not linked; "As of 12 November 2026" | WebApplication, FAQPage(8) | 8 |
| 2 | https://www.5paisa.com/calculators/inflation-calculator | 5paisa.com (43,361) | Forward-looking; no index applied | 3 | No chart; "approx" CPI table | None | FAQPage, HowTo, FinancialProduct | 5 |
| 3 | https://cleartax.in/s/inflation-calculator | cleartax.in (39,913) | **Could not fetch: HTTP 410 Gone.** The search index is stale | — | — | — | — | — |
| 4 | https://www.indiafirstlife.com/financial-calculators/inflation-calculator | indiafirstlife.com (409,716) | Not determinable; the calculator isn't in the HTML the server returns (inferred) | — | — | — | — | — |
| 5 | https://www.indiainfoline.com/calculators/inflation-calculator | indiainfoline.com (67,643) | Forward-looking (1–30 years, 6% default) | 3 sliders | None | None | None found | 5 |

Ads and errors, by position:
- **#1 Anand Rathi.** Demat and mutual-fund calls to action. Two outputs show the same figure. The 2024=100 base claim is unsourced. **We must verify this, because it affects the linking factor.**
- **#2 5paisa.**
  - Ads: a sticky OTP sign-up and a "flat ₹20 brokerage" banner.
  - Its output labels ("Total Interest", "Maturity Value") are copied from an FD calculator.
  - The FAQ promises a past-value mode that the tool doesn't have.
- **#4 IndiaFirst Life.** The calculator card's call to action leads to a ULIP (unit-linked insurance) plan.
- **#5 IIFL.** Demat calls to action. The FAQ tells users to "select the start and end years", but the tool has no such fields. It also says calculators "adjust the dollar amount".

The only historical calculator in the "…india" results is officialdata.org, at position 6.

- **Who dominates.**
  - "Rupee": one operator holds **3 of the top 5** through two domains and a year page, and inflationtool has 69 year pages.
  - "India": lead-generation calculators from brokers that only project forward.
- **Weakest result.** For "rupee", inflationtool: no source, an "RPI" option and the monthly-vs-annual mislabel. For "india", ClearTax (410) and IndiaFirst (calculator not rendered).
- **Gaps we can exploit.** No calculator:
  - names an Indian series (CPI-IW from the Labour Bureau, CPI Combined from the NSO, WPI);
  - links a government source;
  - explains how series are joined;
  - offers both historical and forward modes;
  - provides an index CSV under an Indian licence.
- **Winnability.** "Rupee": **3/5**; the long tail of year pages is winnable. "India": **2/5**; broker domains have the authority, and the intent is forward planning.

---

## 6. Patterns across queries

**Table stakes (we must match these)**
- The answer in the H1 or first paragraph.
- A top-10 HTML table, or a working calculator above the fold.
- An FAQ section with FAQPage markup (Testbook, Vedantu, Adda247, Sharpely, Anand Rathi and 5paisa all have one).
- A year in the title.

**Differentiators (absent or rare on page one)**
- **A linked primary source with a release date.** Only StatisticsTimes and Wikipedia link a source.
- **Full coverage.** Every listicle stops at 10. Only Wikipedia, StatisticsTimes and RBI list all states, and none explains the gaps well.
- **A stated price basis** (current or constant) and a stated choice of NSDP or GSDP.
- **Charts.** No listicle has a real chart, and **no result has an India map**.
- **CSV.** Only RBI (XLSX) and officialdata offer one.
- **`Dataset` markup.** None of the results has it.
- **Internal consistency.** **Every listicle fetched contradicts itself at least once**, so our number-match test is a competitive edge as well as a safeguard.

**How results handle the ambiguity of "richest" and "poorest"**
- **Richest.** Four of five name Maharashtra by GSDP, then slide into per capita figures without saying so. Vedantu ranks by per capita instead.
- **Poorest.** Results use different measures:
  - poverty below the line in 2011-12, which gives Chhattisgarh;
  - "MPI 2021" applied to 2011-12 poverty lines;
  - per capita income with no year stated.
- **Bihar's per capita income** is given as 32,227, ~43,000 and ~60,337.
- **No result uses NITI's MPI 2023 with a link.**
- **The opening for us.** A two-line answer that names both measures, with years and a link. That is what AI Overviews and assistants quote.

**Data year and source behind each page's latest figures, and how far behind a MoSPI-only page would be**

| Page | Latest figure used | Source behind it |
|---|---|---|
| Testbook richest | Undated (≈2022-23, inferred) | None |
| Adda247 | GSDP "FY 2023-24 projected"; NSDP FY 2022-23 | None |
| Vedantu | "2023-24" | Matches RBI Table 10, constant prices (inferred) |
| mysiponline | "As on 01-11-2025", mostly FY 2023-24 | None |
| mapsofindia poorest | 2011-12 | RBI 2013 / Tendulkar |
| Wikipedia, per capita | **2025-26** for 28 entities; 2024-25 for the rest | **PRS "Analysis of State Budgets"**, i.e. state budget estimates, not MoSPI |
| Wikipedia, GDP | "2025" / "FY 2025-26" (the round figures, such as UP 3,080,000, look like budget estimates; inferred); history to 2022-23 | Inline references; publisher not visible |
| StatisticsTimes | FY 2025-26 (many blanks) and FY 2024-25 (used for the ranking) | MoSPI eSankhyiki, 13 Oct 2026 |
| RBI Table 6 / Table 10 | NSDP 2025-26 (18 of 33 blank); per capita 2024-25 (15 of 33 blank) | NSO/MoSPI; RBI fills gaps with an older MoSPI vintage (Assam, Haryana, Nagaland) |
| Google India AI Overview ("gdp of maharashtra", owner's phone check, 15 Dec 2026) | **FY 2026-27** | State budget / economic survey documents |

**What this means for a page built only on MoSPI data**
- **Latest year with near-full coverage.** MoSPI's state series has 2024-25 for most states. 2025-26 covers only about half (our known issue: 15 of 30). Haryana is missing from the April 2026 release.
- **The lag.** A fair ranking on one common year would show **2024-25**. That is **one year behind** Wikipedia's per capita table (2025-26, from state budgets). It is **two years behind** the AI Overview's FY27 state-budget figures.
- **The trade-off.** The budget figures are *projections*. Each state makes its own, at different dates and with different methods, so ranking states on them is not like-for-like. MoSPI figures are actuals or estimates made on one common basis.
- **Proposal** (owner decision; needs a licence check for state budget documents and for PRS):
  - Headline ranking: the latest **common** MoSPI year, labelled clearly. This is the accuracy position.
  - Add a clearly labelled column "Latest state government estimate (budget/economic survey, FY27 BE)". Use it on single-state pages, where the AI Overview already cites it.
  - Never rank states on budget estimates. Explain why in one sentence.
- **The cost of skipping it.** Without the extra column, "gdp of {state}" pages will look a year or two staler than the AI Overview, Wikipedia and the state's own documents.
- **Ranking questions inside state queries.** PAA questions show up inside state queries ("Who is the no. 1 GDP state in India?" on "gdp of maharashtra"). Every state page should have a "Rank among states (MoSPI, {year})" box with a sentence answer and a link to the ranking page.

---

## 7. Beat-this spec

### (a) Ranking page (richest / poorest / state-wise per capita income / state-wise GDP)

**Title and URL**
- Title pattern: `Richest State in India 2024-25: All 36 States by GDP & Per Capita Income`, and `State-wise Per Capita Income in India 2024-25 (All States, ₹)`.
- Use the **data year in the title**, not the calendar year. Competitors write "2025" or "2026" over older data.
- Meta description: the answer sentence plus "Source: MoSPI/RBI, released {date}".
- URLs follow CLAUDE.md §6.1: `/economy/per-capita-income/ranking/` and `/economy/gsdp/ranking/`.
- Treat "richest" and "poorest" as separate query pages that link to the metric rankings. Decide on near-duplicates during the cluster review.

**First sentence (H1 = the query; the number-match test applies)**
- **Richest:** "Maharashtra has India's largest state economy (GSDP ₹{x} lakh crore in {FY}, {share}% of India). By income per person, {state} is richest (per capita NSDP ₹{y}, {FY}, current prices). Source: MoSPI, released {date}."
- **Poorest:** "{state} has the highest share of people in multidimensional poverty ({p}%, NITI Aayog MPI 2023, data 2019-21) and the lowest per capita income (₹{y}, {FY})."
- **Per capita:** "{state} had India's highest per capita income in {FY} (₹{y}), {n}× the national average of ₹{z}; {state} the lowest (₹{w})."

**Metric definitions (a visible box above the table)**
- **Per capita income:** per capita NSDP at **current prices**. Show constant prices as a labelled column for real growth.
- **Size:** GSDP at current prices in **₹ lakh crore**, the only unit on the page. If US$ is shown, state the rate and its source.
- **Poverty:** MPI headcount (NITI Aayog 2023). The 2011-12 Tendulkar figures appear only as a labelled historical series.
- State the base year (2011-12 series).
- State-budget estimates appear only in a labelled column, never in the rank.

**Data depth**
- **All 28 states and 8 UTs.** Explain every blank ("not yet released by MoSPI; latest {FY} shown †").
- Explain Haryana the way RBI Table 6 does.
- **Rank on a single year only**, and say which one. StatisticsTimes and Wikipedia both show a different year from the one they rank on.
- Trend from 2011-12 to the latest year: the chart shows the top and bottom states; the CSV has every state.

**Table**
- Sortable HTML columns:
  - Rank
  - State/UT
  - Latest-year value
  - Previous year
  - Year-on-year %
  - % of national average or share of India's GDP
  - Real growth
  - Status (provisional or revised)
  - Optional: latest state-budget estimate (labelled, unranked)
- Pin the national row.
- On mobile, show 3 columns and let users expand the rest.
- Offer a CSV with the credit line.

**Chart and map**
- An SVG bar chart of all states, with the national average marked.
- An **India choropleth map using official boundaries.** No competitor has one.
- Small-multiple trend charts for the top 3 and bottom 3.
- Infographic hook: "Largest economy vs highest income per person".

**Freshness signals**
- Near the H1: "Data: {FY}, MoSPI release {date}. Updated {date}. Next release {month}."
- `dateModified` in the markup.
- A link to the corrections log.

**Structured data**
- `Dataset` (creator, `license`, `temporalCoverage`, `spatialCoverage`, CSV `distribution`).
- `BreadcrumbList`.
- `FAQPage`, only where the FAQ is actually on the page.
- `ItemList`, optional.

**Summary and FAQ (computed facts only)**
- **Summary:** top and bottom states, the gap ratio, the fastest real growth, rank movers since 2011-12, and regional shares.
- **FAQ:**
  - "Is Maharashtra richest by per capita income?"
  - "Why do sites give different per capita figures for Bihar?" (current vs constant prices, NSDP vs GSDP, year)
  - "Which is the richest UT?"
  - "Where is Haryana's latest data?"
  - "Why don't you use FY27 budget figures?"

**Internal links**
- Each row links to `/state/{state}/` and `/economy/gsdp/{state}/`.
- Richest, poorest, per capita and GDP pages all link to each other.
- Comparison pages where there is demand.
- The `/economy/` hub.
- State pages carry the "Rank among states" box that links back here.

**Avoid:** padding written for exam prep, PDFs behind a login, unsourced prose, and "best/worst" labels.

### (b) Inflation calculator (`/tools/inflation-calculator/`)

**Title and first sentence**
- Title: `Rupee Inflation Calculator (1960–2026): Value of ₹ Then vs Now | CPI data`.
- H1: "Rupee inflation calculator".
- First sentence: "₹100 in 2000 has the same purchasing power as ₹{x} in {latest month YYYY}, based on India's Consumer Price Index (CPI-IW to 2012, CPI Combined from 2013). Source: Labour Bureau / NSO (MoSPI)."

**Index**
- **This is the main differentiator: no competitor names an Indian series.**
- Default: a linked series that uses CPI-IW (long annual history) for early years and CPI Combined (2012=100, monthly) for recent years.
- If the CPI series really moved to 2024=100 (claimed by https://anandrathi.com/calculators/inflation-calculator; **verify**), use the official linking factor.
- Let users choose CPI Combined, CPI-IW, CPI-AL/RL or WPI. Show each index's base year and publisher, with a link.
- Mark the points where series are joined on the chart.
- **Licence check needed:** Labour Bureau's CPI-IW is not yet covered in `docs/licences/`.

**Inputs**
- Amount in ₹, with Indian digit grouping.
- "From" year (month optional) and "To" year (default: the latest release).
- Index (default: "Best available").
- Mode toggle:
  - **"Past → today"**, the default.
  - **"Future cost at X%"**, which covers the "…india" planning intent. Its default rate is the 10-year CPI CAGR computed from the data, not an invented 6%.
- Put the state in the URL (`?amount=&from=&to=`) so results can be shared.
- Keep JS under 50 KB, and ship the index as a static JSON.

**Outputs**
- The equivalent amount, cumulative %, average annual % and both index values with their months.
- The formula, shown in words.
- A year-by-year table and an index CSV.
- An SVG chart of the purchasing power of ₹100.
- A computed line such as "Prices doubled between {year} and {year}".

**Year pages**
- `/tools/inflation-calculator/{year}/` for each year from 1960 to last year, titled "₹100 in {year} is worth ₹{x} today ({latest month})". This copies what officialdata (`/india/inflation/{year}`) and inflationtool (69 year pages) already rank with.
- Each page gets unique computed facts.
- `?amount=` variants point their canonical URL to the year page.
- "Embed this calculator" iframe for link-building.

**Freshness**
- Show "Latest data: CPI {month}, released {date}".
- Update automatically on release day (around the 12th of each month).
- Label every rate as monthly or annual. Both competitors mix them.

**Structured data:** `WebApplication`, `Dataset` (the index series, with a CSV), `BreadcrumbList` and `FAQPage`.

**FAQ**
- "Which index does this use?"
- "CPI vs WPI vs CPI-IW"
- "Why do calculators give different answers?"
- "Who publishes CPI in India?" The answer is NSO/MoSPI, not the RBI, which corrects https://www.motilaloswal.com/calculators/inflation-calculator.

**Internal links:** `/releases/cpi/{yyyy-mm}/`, state CPI rankings, the per capita income page (real vs nominal) and the `/economy/` hub.

**No lead generation, no login gates and no false precision.** Every broker page on these results carries calls to open demat or mutual-fund accounts. Clean pages with official sources are what we offer for earning links and AI citations.
