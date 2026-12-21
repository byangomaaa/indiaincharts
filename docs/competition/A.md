# Teardown A: state economy pages (page-one competition)

Checked 2026-12-14/15.

## Sources and caveats

**Two kinds of SERP evidence are used:**
1. **WebSearch tool (US-based, not Google India).** Used for all five queries. Positions follow the tool's order, with exact-duplicate URLs merged. It shows no SERP features.
2. **Google India, owner's phone, 15 Dec 2026** (logged in, not incognito). Available for "gdp of maharashtra" only, and treated as ground truth for that query (§1a). The empty template in `docs/review/2026-12-google-india-check.md` covers the other queries and should be filled the same way.

**Authority proxy:** Tranco top-1M rank (list dated 2026-12-15, `data/raw/tranco/2026-12-15/top-1m.csv`), registrable domain; lower rank = stronger.

| Tranco rank | Domain |
|---|---|
| 36 | wikipedia.org |
| 522 | statista.com |
| 602 | slideshare.net |
| 1,588 | pw.live |
| 2,031 | testbook.com |
| 3,600 | lse.ac.uk |
| 3,786 | business-standard.com |
| 5,173 | maharashtra.gov.in |
| 5,732 | telegraphindia.com |
| 5,929 | wikiwand.com |
| 6,379 | angelone.in |
| 15,246 | globalsecurity.org |
| 33,058 | s3waas.gov.in |
| 33,362 | mapsofindia.com |
| 34,091 | assam.gov.in |
| 39,913 | cleartax.in |
| 45,038 | niti.gov.in |
| 46,464 | drishtiias.com |
| 47,685 | ibef.org |
| 71,527 | prsindia.org |
| 100,132 | data.gov.in |
| 165,127 | statisticstimes.com |
| 477,009 | midcindia.org (301 to midc.maharashtra.gov.in) |
| 646,644 | geofactbook.com |
| not in top 1M | nedfi.com, des.assam.gov.in, eparlib.nic.in, rsdebate.nic.in, nic.in, mls.org.in |

**Our own MoSPI snapshot,** used as the yardstick for how current competitors are: `data/raw/prototype/nas-state-2011-12.csv` (eSankhyiki NAS, fetched 2026-10-09, base 2011-12).
- It has 30 states/UTs. **Assam and Haryana are absent.**
- 2025-26 GSDP exists for 15 of the 30 states, including Maharashtra, MP, Bihar and West Bengal.

| State | Measure | MoSPI latest | Previous year |
|---|---|---|---|
| Maharashtra | GSDP, current prices | ₹51,00,597 cr (2025-26) | ₹46,22,138 cr (2024-25) |
| Madhya Pradesh | GSDP, current prices | ₹16,69,750 cr (2025-26) | — |
| West Bengal | GSDP, current prices | ₹19,90,896 cr (2025-26) | — |
| Bihar | Per-capita NSDP, current prices | ₹76,300 (2025-26) | ₹69,211 (2024-25) |

For context, Uttar Pradesh is ₹1,09,844 and Jharkhand ₹1,16,663 per capita in 2024-25; Bihar is the lowest of the 30.

Legend: y = yes, n = no, — = unknown, CNF = could not fetch. I did not bypass any 403s, logins or redirects.

---

## Freshness gap: budget projections vs the MoSPI series

This applies to every query. Google and the top competitors lead with **FY27 (2026-27) figures**. These are **state budget projections** (budget estimates), taken from the 2026-27 state budget and economic-survey documents and passed on through Wikipedia infoboxes, IBEF and PRS. **They are not statistical estimates.** The MoSPI state series tops out one year earlier (2025-26 advance estimates), or has no data at all (Assam).

| Query | Latest figure competitors lead with (source) | Latest MoSPI figure (our snapshot) | Gap | Notes |
|---|---|---|---|---|
| gdp of maharashtra | **₹54.08 trillion, FY27.** Google AI Overview, IBEF (https://www.ibef.org/states/maharashtra, "estimated at Rs. 54.08 trillion (US$ 577.41 billion) in FY27", no source named), Wikipedia infobox ("2026 est.", citing the Maharashtra budget 2026-27) | ₹51,00,597 cr, 2025-26 AE | **1 year;** the FY27 figure is a budget projection | MoSPI's 2025-26 value equals the state Economic Survey AE (5 Mar 2026), so MoSPI does carry the state's latest statistical estimate. Google's AI Overview shows both (FY27 headline, "FY26 estimate ₹51,00,597 crore" under highlights). |
| gdp of madhya pradesh | ₹18.48 lakh crore, "2026-27 est." (Wikipedia infobox); IBEF "As of FY26 … Rs. 16,94,477 crore" | ₹16,69,750 cr, 2025-26 | 1 year | IBEF and the Wikipedia list give **₹16,94,477 cr** for FY26; MoSPI gives **₹16,69,750 cr**. These are different vintages (budget RE vs AE, inferred), and no competitor explains the difference. |
| gdp of assam | ₹8,71,451 cr (Wikipedia infobox, citing the PRS 2026-27 budget analysis; year unlabelled); sentinelassam "expected to rise 16.93% in 2026-27" | **None: Assam is not in the MoSPI NAS series** | **Structural** | IndiaInCharts would need DES Assam, the RBI Handbook of Statistics on Indian States or budget documents. Each needs a licence record. geofactbook uses the RBI Handbook. |
| per capita income of bihar | Wikipedia infobox ₹105,200 "2026-27 est." (probably GSDP per capita from the budget, inferred); statisticstimes ₹69,321 (2024-25, MoSPI vintage of Dec 2025) | ₹76,300 per-capita NSDP, 2025-26 | **None.** MoSPI is fresher than every accessible statistical competitor | The 2024-25 value was revised from ₹69,321 (statisticstimes) to ₹69,211 (our snapshot), so revisions should be shown. |
| west bengal economy | ₹21.48 lakh crore, "2026-27 FY est." (Wikipedia infobox, citing the state budget 2026-27) | ₹19,90,896 cr, 2025-26 | 1 year | Wikipedia's own table matches MoSPI for 2025-26 (₹1,990,896 cr) but contradicts its infobox (see §5). |

**Who uses which source for the latest year (observed):**
- **Budget documents (FY27):** IBEF, Wikipedia infoboxes and the Google AI Overview.
- **MoSPI, lagged by a few months:** statisticstimes (MH data dated 28 Sep 2025, so 2024-25 is its latest year) and ClearTax (its snippet figure ₹45,31,518 cr equals statisticstimes' MoSPI value for 2024-25).
- **State DES PDFs:** the 2024-25 provisional estimate (31 Oct 2025, ₹45,48,721 cr).
- **USD figures from the RBI Handbook:** geofactbook ("2024", fiscal year unspecified).

The same year therefore circulates in three versions. For Maharashtra 2024-25: ₹45,31,518 cr (older MoSPI), ₹45,48,721 cr (DES provisional estimate) and ₹46,22,138 cr (current MoSPI).

**Implication (recommendation):**
- Lead with the latest *statistical* estimate (MoSPI 2025-26 AE), labelled.
- Add a clearly labelled **"State budget projection 2026-27: ₹X (budget estimate, not a statistical estimate)"** card, so the page answers the FY27 number that Google and searchers expect without mixing it into the series.
- This needs a licence/source check for state budget documents (and PRS, if used). Neither is in the current source register. **Owner decision.**

---

## 1. "gdp of maharashtra"

### 1a. Google India (owner, phone, 15 Dec 2026): ground truth

**SERP top to bottom:**
1. **AI Overview:** "₹54.08 trillion (around US$577–580 billion) in FY27 at current prices", citing Wikipedia +2; "Key Economic Highlights" include the FY26 estimate ₹51,00,597 crore.
2. **People also ask:**
   - Who is the no. 1 GDP state in India?
   - Is Maharashtra a 1 trillion economy?
   - Can Tamil Nadu beat Maharashtra GDP?
   - Which city has the highest GDP in India?
3. **#1** en.wikipedia.org, Economy of Maharashtra
4. **People also search for:** "gdp of maharashtra in trillion / in billion / in rupees / in billion 2027 / in billion 2026 / in 2030"
5. **#2** ibef.org, Maharashtra (Rs 54.08 trillion, US$577.41 bn, FY27)
6. **#3** midcindia.org (MIDC), State Industry & Economic Overview
7. **Videos** (WION on Facebook, Instagram)
8. **#4** statisticstimes.com, Economy of Maharashtra
9. **#5** mls.org.in PDF, Economic Survey of Maharashtra 2025-26 (5 Mar 2026)
10. **#6** telegraphindia.com news (5 Mar 2026)
11. **#7** en.wikipedia.org, List of Indian states and union territories by GDP
12. **#8** drishtiias.com, Maharashtra Economic Survey 2025-26

**Compared with the US tool (§1b):**
- Only the two Wikipedia pages appear in both.
- The US tool's ClearTax, the DES PDF and Testbook are **not** in Google India's top 8.
- Google India instead favours official/state sources (IBEF, MIDC, the Legislature PDF), a data site (statisticstimes) and news/edtech on the Economic Survey.

**Google India organic results I fetched:**

| Field | G#2 IBEF | G#3 MIDC | G#4 statisticstimes |
|---|---|---|---|
| URL | https://www.ibef.org/states/maharashtra | https://www.midcindia.org/?p=1365 (301 to https://midc.maharashtra.gov.in/?p=1365) | https://statisticstimes.com/economy/india/maharashtra-economy.php |
| Tranco | 47,685 | 477,009 (midcindia.org); maharashtra.gov.in 5,173 | 165,127 |
| Type | Other (govt-trust promo site) | Govt (state industrial corporation) | Statistics site |
| Title / H1 | "Tourism, Economy, Infrastructure Growth & Industries in Maharashtra \| IBEF" / "Maharashtra" | "Maharashtra State Industry & Economic Overview" / no H1; Marathi section heading | "Economy of Maharashtra - StatisticsTimes.com" / same |
| Direct answer | Economy section: "gross state domestic product was estimated at Rs. 54.08 trillion (US$ 577.41 billion) in FY27." No source, no estimate type. | Says Maharashtra's share of national income is 13.5% (about US$550 bn) in 2024; no source | **None.** Tables only, no prose |
| Latest year / current? | FY27 budget projection, unlabelled | 2024 / 2023-24 (per capita "$३,३५०", incomplete) | 2024-25 (₹45,31,518 cr; older MoSPI vintage); now one year behind MoSPI |
| History | CAGR FY16–FY27 only | none | 14 yrs (2011-12 to 2024-25), current and 2011-12 prices. Owner saw "series from 2018-19", probably the visible or snippet portion (inferred) |
| HTML table / chart / CSV | n / static PNGs / n | n / icon cards / n | y: 4 tables, ~69 rows / n / n |
| Source | Not named for GSDP | Not named | MoSPI, linked |
| Last updated | "Oct, 2026" | 9 Mar 2026 | 28 Sep 2025 |
| ~Words | — | ~400 | tables only |
| Rank / share | "15.65% of all states' GSDP in FY26" | Claims #1 with no comparison data | No rank or India share |
| JSON-LD / FAQ | — / FAQ present | — / n | none (curl, Bihar page of same template) / n |
| Sibling-state links | y ("Explore Other States") | n | y (Gujarat, MP, Goa, Karnataka, Telangana, Chhattisgarh) |
| Errors | FDI "US$ 107.09 billion" (to Mar 2026) vs "US$ 111.31 billion" (to Jun 2026); education budget converted as "US$ 11.63 billion" and "US$ 11.58 billion"; implied ₹/US$ rates of ~81–94 | FDI share "29%" (2000-20) vs "31%" (2000-2025) | "Tertairy Sector" |

**What this shows:**
- **Statisticstimes ranks #4** with an older MoSPI year, no prose, no chart, no rank and Tranco 165,127. A low-authority but data-complete page can reach page one on Google India.
- The AI Overview takes the headline from **Wikipedia's infobox**. It is the first thing users see, so clicks below it will be limited (inferred).
- **Getting cited in the AI Overview needs a quotable, dated sentence that includes the FY27 projection as well as the FY26 estimate.**
- The "People also search for" units show what a page must state up front: trillion, billion, rupees and US$, plus 2026/2027 and a 2030 target. The page should not project 2030 itself. At most, it can cite the state's official target with its source.
- The People-also-ask questions map directly to FAQ items and sibling pages: a ranking page, "Tamil Nadu vs Maharashtra GDP", city GDP (no data, so skip).

### 1b. US WebSearch tool, top 5

Other results in the tool's list:
- #7 wikiwand mirror
- #9 angelone.in news
- #13 worldatlas.com
- #14 geofactbook.com/countries/india/states/maharashtra/gdp

With "2025-26 india" appended, the list is news (newsonair, outlookbusiness, freepressjournal, tribune), PRS and the Economic Survey PDF (mls.org.in).

| Field | #1 Wikipedia (Economy of MH) | #2 ClearTax | #3 Wikipedia (List by GDP) | #4 DES Maharashtra press note PDF | #5 Testbook (#5 raw = wikiwand mirror) |
|---|---|---|---|---|---|
| URL | https://en.wikipedia.org/wiki/Economy_of_Maharashtra | https://cleartax.in/s/maharashtra-gdp | https://en.wikipedia.org/wiki/List_of_Indian_states_and_union_territories_by_GDP | https://cdnbbsr.s3waas.gov.in/s349d4b2faeb4b7b9e745775793141e2b2/uploads/2025/11/202511101037203617.pdf | https://testbook.com/mpsc-preparation/maharashtra-gdp |
| Tranco | 36 | 39,913 | 36 | 33,058 | 2,031 |
| Type | Wikipedia | Other (fintech blog) | Wikipedia | Govt PDF | Edtech |
| Title | Economy of Maharashtra - Wikipedia | "Maharashtra GDP 2026: Growth Rate, Sector-Wise Contribution & Economic Overview" (SERP) | List of Indian states and union territories by GDP | Press note: Provisional Estimates of GSDP for 2024-25 (dated 31.10.2025) | "Maharashtra GDP: Know The State's Contribution" |
| H1 | Economy of Maharashtra | CNF (HTTP 410 to WebFetch and curl) | same | — | "Maharashtra GDP: Sector-Wise, Year-Wise Contributions & More" |
| Direct answer | **n.** Lead is qualitative; infobox "₹54.08 trillion (US$580 billion)" (2026 est.) | CNF. Snippet: ₹45,31,518 cr, 2024-25, 7.3% growth (search summary) | n (definitional lead) | **y:** "The Nominal GSDP for 2024-25 (PE) is estimated at 45,48,721 crore, while the Real GSDP is estimated 26,22,673 crore." | **n.** First figure is far down: "The Maharashtra GSDP for 2022 - 2023 is expected to be rupees 35,27,084 crore" (no source) |
| Latest year / current? | 2026 est. (budget projection, no base year); per capita ₹394,477 nominal 2025-26; history ends 2019 | 2024-25, older MoSPI vintage. Title says "2026" | "2025" column (FY2025-26); history table ends 2022-23 (gap) | 2024-25 PE; base 2011-12 labelled; superseded by the Mar 2026 AE | 2019-20; base labelled |
| History | 9 points 1980–2019 ("millions of INR") | — | 12 yrs + 2025 | 14 yrs (chart) | 9 yrs |
| HTML table | y (~4) | — | y (3 × 33 rows) | n (annex statements) | y (8 tables, ~50 rows) |
| Chart | n | — | 1 static image | static bar+line | 1 static image (2019-20) |
| CSV | n | — | n | (PDF) | login-gated PDF |
| Source | Many footnotes | — | Footnotes, not read | DES (NSO method) | Named, not linked |
| Last updated | n | — | n | 31.10.2025 | n ("© 2014-2024") |
| ~Words | 5,000+ | — | ~150 + tables | short | ~1,500 |
| Rank / national | GDP 1st, per capita 10th | — (snippet ~14% of India) | the page is a ranking | n (pages read) | Claims only |
| JSON-LD | Article, ImageObject, Organization (curl) | — | Article (inferred) | — | FAQPage, BreadcrumbList, WebPage, WebSite (curl) |
| FAQ | n | — | n | n | y: 5 Qs, partly off-topic ("which country has the highest world GDP") |
| Sibling links | n | — | y | n | n |
| Ads / UX | Wall of text | — | — | PDF | Upsell "₹79999 → ₹34999", app popup, login walls |
| Errors | Infobox "Industry: 26.8%" vs body "Almost 46% of the GSDP is contributed by industry"; "20%" vs "18.4%" of national industrial output | — | Header "(in lakh crore)" but values are crore (e.g. 4,939,355); Punjab links to "Economy of Punjab, Pakistan"; Manipur ranked below smaller Puducherry | — | ₹35,27,084 cr called the 2022-23 GSDP in text and "Potential GDP" in a table; agriculture "12.1%" vs "10.2%" |

### Assessment
- **Dominant:** Wikipedia (#1 on both engines, and it feeds the AI Overview).
- **Weakest on Google India:**
  - statisticstimes: no prose, data one year stale.
  - MIDC: ~400 words, no data table, Marathi headings.
- **Gaps:**
  - No page gives FY26 AE + FY27 budget projection + 2024-25 PE in one labelled answer.
  - No page reconciles ₹45.3 / ₹45.5 / ₹46.2 lakh crore for 2024-25.
  - No page offers a CSV or an SVG chart.
  - No page shows share of India or rank over time, or compares MH with TN (a PAA question).
  - No page states the figure in trillion, billion and US$ together, as "People also search for" asks.
- **Winnability: 3/5.** Slots #3–#5 on Google India (MIDC, statisticstimes, a PDF) are beatable. But the AI Overview plus Wikipedia take most clicks, and the slots are contested on Economic Survey day.

---

## 2. "gdp of madhya pradesh" (US tool only)

Other results in the tool's list:
- #8 data.gov.in catalog "gross domestic product all india and madhya pradesh"
- #10 and #13 niti.gov.in PDFs
- #15 statista
- #16 geofactbook.com/countries/india/states/madhya-pradesh/gdp

| Field | #1 Wikipedia (Economy of MP) | #2 wikiwand (mirror) | #3 Wikipedia (List by GDP) | #4 community.data.gov.in | #5 IBEF |
|---|---|---|---|---|---|
| URL | https://en.wikipedia.org/wiki/Economy_of_Madhya_Pradesh | https://mobileapps.wikiwand.com/en/Economy_of_Madhya_Pradesh | (as §1b #3) | https://community.data.gov.in/?p=2088 | https://www.ibef.org/states/madhya-pradesh |
| Tranco | 36 | 5,929 | 36 | 100,132 | 47,685 |
| Type | Wikipedia | Mirror (not fetched) | Wikipedia | Govt data-portal blog | Other (promo) |
| Title / H1 | Economy of Madhya Pradesh | — | — | SERP title "Important Note" / CNF (HTTP 500) | "Madhya Pradesh Tourism, Economy, Agriculture & Industries \| IBEF" / "Madhya Pradesh" |
| Direct answer | **n.** Lead says "It grew 12% in GDP for the year of 2011–12"; infobox "₹18.48 lakh crore (US$200 billion) (2026-27 est.)" | — | n | CNF | **y:** "As of FY26, Madhya Pradesh's Gross State Domestic Product (GSDP) at current prices stood at Rs. 16,94,477 crore." No source |
| Latest year / current? | Budget projection 2026-27; body series ends 2005; no base year | — | FY2025-26: 16,94,477 | — | GSDP FY26; per capita FY24 (Rs 1,56,381); the gap is not flagged |
| History | 6 points 1980–2005 (pre-2000 includes Chhattisgarh, not flagged) | — | 12 yrs | — | CAGR only |
| HTML table / chart / CSV | y (4; agriculture table broken, wiki markup leaks) / n / n | — | y / 1 image / n | — | n / 2 static PNGs / State Report Apr 2026 (format unknown) |
| Source | PRS, MoSPI (archived), MP DES, IBEF, news | — | — | — | DPIIT/TRAI named, unlinked |
| Last updated | n | — | n | — | "Apr, 2026" |
| ~Words | 2,000–2,500 | — | — | — | ~1,200 |
| Rank / national | GDP 10th, per capita 25th | — | y | — | n |
| JSON-LD | Article (inferred) | — | — | — | WebPage, Organization, DefinedTerm (curl) |
| FAQ / sibling links | n / n | — | n / y | — | n / y |
| Errors | "Bina refiniry by bpcl 1st centrol india refiniry"; district GDPs mix 2019-20, 2020-21 and 2024-25, and lakh vs crore | — | see §1b | — | A Dec 2023 item under "recent developments"; ₹/US$ rates of 83–90 implied |

**Model competitor:** geofactbook (#16), https://geofactbook.com/countries/india/states/madhya-pradesh/gdp
- First sentence: "Madhya Pradesh's GDP was $163 billion in 2024, the 9th highest of any state."
- 13-row table (year, GDP, change, rank); static PNG chart with download; RBI Handbook cited and linked; 3-question FAQ.
- JSON-LD: `Dataset` (license CC BY 4.0, temporalCoverage 2012/2024, isBasedOn RBI) and `FAQPage`.
- **Weaknesses:**
  - USD only.
  - Does not say whether "2024" is FY2023-24 or FY2024-25.
  - No CSV.
  - Its change column does not match its own values: "+4.7%" for 2023, but $147B→$153B is about +4.1%.

### Assessment
- **Dominant:** Wikipedia, which with its mirror takes 3 of the top 5.
- **Weakest:** community.data.gov.in (HTTP 500).
- **Gaps:**
  - No result has an INR series with nominal and real figures, rank, share of India and a CSV.
  - The ₹16,94,477 vs ₹16,69,750 FY26 discrepancy goes unexplained.
- **Winnability: 4/5.**

---

## 3. "gdp of assam" (US tool only)

Other results in the tool's list:
- #7 assam.gov.in/node/440
- #9 NITI summary PDF
- #10 geofactbook ("$68.7 billion in 2024")
- #12 sentinelassam ("expected to rise 16.93% in 2026-27")
- #15 gktoday
- #16 indiatodayne

| Field | #1 Wikipedia (Economy of Assam) | #2 Statista | #3 DES Assam | #4 NITI Aayog PDF | #5 NEDFi NER Databank |
|---|---|---|---|---|---|
| URL | https://en.wikipedia.org/wiki/Economy_of_Assam | https://www.statista.com/statistics/1394301/india-gsdp-of-assam/ | https://des.assam.gov.in/taxonomy/term/5696 | https://www.niti.gov.in/sites/default/files/2025-03/Macro-and-Fiscal-Landscape-of-the-State-of-Assam-1.pdf | https://databank.nedfi.com/assam-economy/gross-state-domestic-product-assam |
| Tranco | 36 | 522 | not in top 1M (assam.gov.in 34,091) | 45,038 | not in top 1M |
| Type | Wikipedia | Statistics site (paywalled) | Govt portal | Govt PDF | Statistics site (gated) |
| Title / H1 | Economy of Assam | "india gsdp of assam" / CNF (403) | "I am now accessing as a :" / CNF (**HTTP 404**) | Macro and Fiscal Landscape of the State of Assam / CNF (403) | "Gross State Domestic Product of Assam \| NER DATABANK" / same |
| Direct answer | **n.** Infobox "₹871,451 crore (US$93 billion)" with **no year** | CNF (search summary: FY2022, $56.8 bn) | CNF | CNF | **n.** No figures: "as on 01.08.2025", then login |
| Latest year / current? | Level undated (cited to PRS 2026-27 budget analysis); growth "15% (2025-26 est.)"; price bases mixed (1980-81, 1999-2000, 2011-12) | Stale (inferred) | Dead link | ~2022-23 (inferred) | Not stated; labels "current" and "constant (2011-12)" |
| History | 5 points 1980–2000 | — | — | — | Gated |
| HTML table / chart / CSV | y (4 small) / 1 static image / n | — | — | n / (PDF) / PDF | n / n / login |
| Source | MoSPI, PRS, statisticstimes, academic | — | — | — | None |
| Last updated | n | — | — | Mar 2025 (path) | "© 2025" |
| ~Words | ~1,300 | — | — | — | ~150 |
| Rank / national | GDP 17th, per capita 28th | — | — | — | n |
| JSON-LD / FAQ | Article (inferred) / n | — | — | — | none (curl) / n |
| Sibling links | **y** ("By state" navbox, ~24 states) | — | — | — | y (NE states) |
| Errors | Growth "15% (2025-26 est.)" unexplained against "7.2 percent annually"; "more than a third" agriculture vs infobox 25%; citation "Geneva Wasabi" | — | Result points to a 404 | — | "steady improvement" claimed without numbers |

### Assessment
- **Dominant:** Wikipedia alone. The rest of the top 5 is paywalled, dead, PDF or login-gated.
- **Gap:** no free, dated INR series exists on page one.
- **Data constraint for IndiaInCharts:** MoSPI's NAS API has **no Assam series** (our snapshot). The page needs DES Assam, the RBI Handbook or a budget source first. Each needs a licence record, so this is an **owner decision**.
- **Winnability:**
  - **4/5 on competition:** the weakest page one of the five; geofactbook (Tranco 646,644) is #10.
  - **2/5 until a licensed source is in place.**

---

## 4. "per capita income of bihar" (US tool only)

Other results in the tool's list:
- #6–9 NITI PDFs and NCAER ("30% of national average")
- freepressjournal, deccanherald (2020), telanganatoday
- **#18 statisticstimes Bihar**
- #20 state.bihar.gov.in Table-046 PDF

The variant "… 2025" adds betastate.bihar.gov.in, statedata.bihar.gov.in DataLab, drishtiias and peoplematters. Per search summaries (not fetched), the Bihar Economic Survey 2025-26 (2 Feb 2026) gives per-capita NSDP at constant prices of ₹36,342, 31.7% of the all-India figure.

| Field | #1 Wikipedia (Economy of Bihar) | #2 Lok Sabha library PDF | #3 Business Standard Datanomics | #4 Statista | #5 Rajya Sabha PDF |
|---|---|---|---|---|---|
| URL | https://en.wikipedia.org/wiki/Economy_of_Bihar | https://eparlib.nic.in/bitstream/123456789/595276/1/98583.pdf | https://www.business-standard.com/economy/news/datanomics-challenges-galore-as-bihar-celebrates-foundation-day-125032100961_1.html | https://statista.com/statistics/1117488/india-per-capita-income-bihar | https://rsdebate.nic.in/bitstream/123456789/750062/1/PQ_265_30072024_U874_p337_p338.pdf |
| Tranco | 36 | not in top 1M | 3,786 | 522 | not in top 1M |
| Type | Wikipedia | Govt PDF | News (~21 Mar 2025, inferred from URL) | Statistics (paywalled) | Govt PDF (Q&A 30 Jul 2024, per filename) |
| H1 | Economy of Bihar | CNF (DNS failure) | CNF (403) | CNF (403) | CNF (302 to sansad.in/rs/debates/officials) |
| Direct answer | **n.** Lead "lowest GDP per capita in India", no number. First figure: "The state has a per capita income of $610 a year against India's average of $2,200" (no year, USD, not NSDP-labelled) | — | — | — | — |
| Latest year / current? | Infobox ₹105,200 "2026-27 est." (budget-based, inferred); NSDP table to 2024, **spliced across bases** 1999-2000 / 2004-05 / 2011-12 | — | ~2023-24 (inferred) | FY2025 (title) | ≤2022-23 (inferred) |
| History | GSDP 26 rows (2000–2025); NSDP ~25 rows; no per-capita series | — | — | FY2012–2025 | — |
| Table / chart / CSV | y (4 + infobox) / static images / n | — | — | gated (inferred) | — |
| Source | RBI handbook, MoSPI, Economic Survey, PRS | — | — | — | — |
| ~Words | 6,000–7,000 (first half read) | — | — | — | — |
| Rank / national | GDP 14th, per capita 35th; poverty 30.6% vs 22.15% | — | — | — | — |
| JSON-LD / FAQ / sibling links | Article (inferred) / n / n | — | — | — | — |
| UX | Conflict-of-interest and NPOV banners (Jul 2024) | — | — | paywall | dead redirect |
| Errors | 2024-25 GSDP lead "₹9,91,997 crore" vs table "₹9,76,514"; rank "14th" vs "11th out of 28 states"; population "13,000,0000"; "$120 billion" vs US$140 bn | — | — | — | — |

**Best answer on the SERP, but only #18:** statisticstimes, https://www.statisticstimes.com/economy/india/bihar-economy.php
- Says "Bihar has the 14th largest economy among Indian states". Per-capita NSDP 2024-25 is ₹69,321, "almost one-third of the national average". MoSPI is linked.
- Four 14-row tables (2011-12 to 2024-25, nominal and real). No chart, CSV or schema. Updated 23 Dec 2025.
- About 50 adsbygoogle/googletag references in the HTML (curl).
- **One year behind MoSPI (2025-26: ₹76,300).**

### Assessment
- **Dominant:** Wikipedia. Nothing else in the top 5 is accessible.
- **Gaps:**
  - No page has a sentence like "₹76,300 (2025-26, NSDP per capita, current prices), x% of India, lowest of 30 reporting states".
  - Nobody explains NSDP vs GSDP per capita vs constant prices (₹69k / ₹76k / ₹36k / ₹105k all circulate).
  - Nobody charts Bihar against UP, Jharkhand and India.
- **Winnability: 4/5.** It is also **the one query where MoSPI makes us fresher than every accessible competitor.**

---

## 5. "west bengal economy" (US tool only)

Other results in the tool's list:
- #8 slbcbengal.pnb.bank.in
- #10 silpasathi.wb.gov.in
- #11 mapsofindia
- #12 wbpolice.gov.in
- #15 statisticstimes WB
- #17 business-standard (NSDP +9.86% in 2024-25)
- #21 pw.live
- #23 prsindia budget analysis 2026-27

| Field | #1 Wikipedia (Economy of WB) | #2 wikiwand (mirror) | #3 GlobalSecurity | #4 EPW paper (LSE-hosted PDF) | #5 IBEF report on SlideShare |
|---|---|---|---|---|---|
| URL | https://en.wikipedia.org/wiki/Economy_of_West_Bengal | https://www.wikiwand.com/en/articles/Economy_of_West_Bengal | https://www.globalsecurity.org/military/world/india/west-bengal-economy.htm | https://personal.lse.ac.uk/ghatak/Chakraborty_Ghatak_Jain_Mookherjee_EPW_2026.pdf | https://www.slideshare.net/slideshow/west-bengal-state-report-december-2018/126439133 |
| Tranco | 36 | 5,929 | 15,246 | 3,600 | 602 |
| Type | Wikipedia | Mirror | Other | Academic PDF | Other (slide deck) |
| Title | Economy of West Bengal | — | "West Bengal - Economy" / CNF (403) | "West Bengal's Relative Economic Trajectory: A Long-run Perspective" (EPW, 29 Aug 2026) | West Bengal State Report - December 2018 |
| Direct answer | **n.** Lead "the largest Eastern Indian economy"; infobox "₹21.48 lakh crore (US$230 billion) (2026-27 FY est.)" | — | CNF | Thesis: decline "depends on how performance is measured"; real per-capita NSDP "matching the national average" | "Gross State Domestic Product (GSDP) of US$ 158.40 billion in 2017-18" |
| Latest year / current? | 2026-27 budget estimate (infobox and table); no base year in table | — | — | 1961–2024 | **8 years stale** |
| History | **47 rows, 1980-81 to 2026-27** | — | — | 63 yrs | ~6 yrs |
| Table / chart / CSV | y (5+, incl. district per capita) / n / n | — | — | n / many static / PDF | n / slide charts / sign-in prompts |
| Source | RBI, NITI, budget, PRS, TRAI, CEA | — | — | Academic | IBEF/Aranca |
| Last updated | n | — | — | 29 Aug 2026 | Dec 2018 |
| Rank / national | GDP 6th, per capita 21st; poverty 8.60% vs 11.28% | — | — | y | some |
| JSON-LD / FAQ / sibling links | Article (inferred) / n / n | — | — | — | — |
| Errors | Infobox "₹21.48 lakh crore" vs table "₹2,178,244 crore" (2026-27); body "₹20.3 lakh crore" vs table "₹1,990,896 crore" (2025-26); 2024-25 NSDP "₹18.8 lakh crore" exceeds GSDP ~₹18.1 lakh crore; per capita "₹203,095" vs "₹198,451" | — | — | — | Stale |

**Below the top 5:**
- **statisticstimes (#15)** is titled West Bengal, but its lead is about another state: "Telangana has the 8th largest economy among Indian states, as the GDP of the state in the year 2024-25…" (verified with curl). Source: https://statisticstimes.com/economy/india/west-bengal-economy.php
- **mapsofindia (#11):** latest data 2005, no GDP figure, pre-2011 ministers named in the present tense. Source: https://www.mapsofindia.com/west-bengal/economy.html
- **pw.live (#21):** data to 2023-24, no source. Per capita is labelled "(in INR Crore)" with values like "1,18,192". Has FAQPage JSON-LD. Source: https://www.pw.live/current-affairs/exams/economy-of-west-bengal

### Assessment
- **Dominant:** Wikipedia and its mirror.
- **Weakest:** the 2018 IBEF deck.
- **Gap:** the query is broad, and no result offers a dashboard answer with current figures, the nominal-vs-real per-capita-vs-India chart (the EPW framing) and sector shares.
- **Winnability: 3/5.** Broad intent needs a substantial hub page, and authority matters more here (inferred).

---

## Patterns across queries

**What the top results share**
- **Wikipedia is #1 on all five queries (US tool) and on Google India for Maharashtra, where it also feeds the AI Overview.** Its infobox is the de facto answer source.
- **The latest-year figure is a budget projection for FY27, not a statistical estimate, and is labelled loosely:** "2026 est.", "FY27", "2026-27 est.". IBEF gives no source for its FY27 number. Searchers ask for it ("in billion 2027"), so it has to be answered, and labelled honestly.
- **Most results do not give the figure in their first sentence.** Of the pages read, only the DES PDF and IBEF do. Wikipedia keeps it in the infobox.
- **Data is mixed in vintage and unlabelled.** Four of five Wikipedia economy articles contradict themselves (quoted above). Base year 2011-12 is labelled only by the DES PDF, Testbook and statisticstimes.
- **Access is poor.** About 8 of the 25 US-tool slots could not be fetched or show no data.

**What none of them do well**
- One sentence with the latest statistical estimate, its stage (AE/PE), price basis and base year, plus the budget projection labelled as such.
- Explaining why figures differ (vintages, NSDP vs GSDP, budget vs statistics, INR vs USD).
- A crawlable SVG chart. Every chart observed is a static image.
- A free CSV.
- Rank and share of India over time.
- "Next release" dates.
- Answering the units searchers ask for (₹ lakh crore, ₹ trillion, US$ billion) in one place.

**Table stakes**
1. The latest INR figure with its year in the first sentence.
2. A 2011-12-to-latest table at nominal and real prices.
3. Rank among states.
4. A linked source.
5. A clean mobile page.

**Differentiators**
- A labelled FY27 budget-projection card.
- Revision history.
- A CSV download.
- An SVG chart and infographic.
- Dataset JSON-LD.
- Neighbour and national comparison.
- A "why figures differ" box.
- Answers to the People-also-ask questions.

**Low authority can rank:**
- On Google India, statisticstimes (Tranco 165,127; tables only, a year stale) is #4 for "gdp of maharashtra".
- geofactbook (Tranco 646,644; programmatic, Dataset + FAQPage JSON-LD) appears in the US tool for 3 of 5 queries.

---

## Beat-this spec: IndiaInCharts state GDP / per capita / economy page

### 1. Title and H1

| Query type | Title pattern | Example |
|---|---|---|
| GDP | `GDP of {State} {FY}: ₹{X} lakh crore (${Y} billion)` | GDP of Maharashtra 2025-26: ₹51.0 lakh crore ($… billion) |
| Per capita | `Per capita income of {State} {FY}: ₹{X} (lowest/rank {n} of {N} states)` | (no example given) |
| Economy hub | `{State} economy {FY}: GDP, growth, per capita, sectors` | (no example given) |

The H1 is the query itself. Never put a later year in the title than the data supports; ClearTax ("Maharashtra GDP 2026" with 2024-25 data) is the example to avoid.

### 2. First two sentences (target for AI-Overview and snippet citation)

> "Maharashtra's GSDP is ₹51.0 lakh crore (about ₹51 trillion / US$… billion) in 2025-26, at current prices (advance estimate, 2011-12 base), the largest of any state and about 14% of India's GDP. The state budget projects ₹54.08 lakh crore for 2026-27; this is a budget estimate, not a statistical estimate. Source: MoSPI / DES Maharashtra."

Two things to check before using this sentence:
- ₹54.08 trillion = ₹54.08 lakh crore. The wording must be careful, because Google's AI Overview shows "₹54.08 trillion" (1 trillion = 1 lakh crore).
- The "14%" share must be computed from our own data before it goes on a page.

### 3. Metric cards

- Latest value, with nominal and real growth.
- Rank among reporting states. Say "rank among 15 states reporting 2025-26" where coverage is partial, and rank on the latest complete year otherwise, per `docs/decisions.md`.
- Share of India.
- Per-capita gap to India.
- **The FY27 budget-projection card.** Gated on the source/licence decision.

### 4. Data depth

- Every year from 2011-12 to the latest, at current and constant prices.
- Label each year AE, PE or QE.
- Show revisions: "2024-25 revised from ₹45,48,721 cr (PE, Oct 2025) to ₹46,22,138 cr".
- Never splice 2004-05-base data (Wikipedia Bihar does).
- For Assam and Haryana, use a separately licensed source, or ship no page.

### 5. Table and CSV

- Sortable HTML table: year, nominal, real, growth (both), per capita, rank, stage.
- CSV with a credit line.
- One unit (₹ crore) stated in the header. Units are muddled on the Wikipedia list, statisticstimes and pw.live.

### 6. Charts

- SVG trend chart (nominal vs real).
- Rank or share of India over time.
- On per-capita pages, state ÷ India ratio, nominal vs real (the EPW framing).
- On the Bihar page, Bihar vs UP, Jharkhand and India.

### 7. "Why figures differ" box

It should cover:
- Budget estimate vs AE/PE.
- MoSPI vintages.
- GSDP vs NSDP per capita.
- INR vs USD, with the exchange rate stated.
- Trillion = lakh crore.

No competitor has this. It serves AI citation and trust.

### 8. Freshness signals

- "Data updated {date}".
- "Next expected: state Economic Survey / budget (Feb–Mar), MoSPI state GSDP update".
- Revision line.
- Source release date.
- Build the release-day refresh for budget and Economic Survey week. That is when Google India adds news (Telegraph, Drishti) to the SERP.

### 9. Summary

- 100–250 words of computed facts: CAGR since 2011-12, rank change, best and worst years (including 2020-21), gap to India, sector shares.
- Every number is checked by the number-match test. This removes the infobox-vs-body contradictions that all five Wikipedia articles show.

### 10. Schema

- `Dataset`: creator, license, temporalCoverage, spatialCoverage, variableMeasured with unit, distribution = CSV, isBasedOn = source URL. This matches geofactbook and adds the CSV.
- `BreadcrumbList`.
- `FAQPage` only for real, on-topic questions.

### 11. FAQ, from Google India PAA and "People also search for"

- "Which state has the highest GDP in India?" (link to the ranking page)
- "Is Maharashtra a $1 trillion economy?" (answer with the current US$ figure only; no projection)
- "Maharashtra vs Tamil Nadu GDP" (link to the comparison page)
- "{State} GDP in US$ billion / in ₹ trillion"

### 12. Internal links

- State hub ↔ GDP ↔ per capita ↔ growth.
- Ranking page.
- Neighbours: MH ↔ GJ/KA/TN/MP; MP ↔ CG/UP/RJ; Bihar ↔ UP/JH/WB; Assam ↔ NE states.
- National GDP page.

Only Wikipedia's Assam article, IBEF and statisticstimes link to sibling states.

### 13. UX

- No login walls or upsell modals (the Testbook/pw.live pattern).
- Ads only in reserved slots. statisticstimes carries about 50 ad-script references.
- HTML, not PDF.

### 14. Build order

| Priority | Query | Score and reason |
|---|---|---|
| 1 | Bihar per capita | 4, and we are fresher than every accessible competitor |
| 2 | MP GDP | 4 |
| 3 | Maharashtra GDP | 3: AI Overview + Wikipedia; still worth it for the ranking cluster |
| 4 | West Bengal economy hub | 3 |
| — | Assam GDP | 4 on competition, but blocked until a non-MoSPI source is licensed |

Launch all states together so sibling links and the ranking page reinforce each other.

**Owner decisions raised:**
- Whether to show state budget projections (FY27), and from which source (state budget documents / PRS), with a licence record.
- The source for Assam (and Haryana) GSDP.
