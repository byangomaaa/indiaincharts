# Teardown C — Mandi prices (Agmarknet family)

Checked 2026-12-14. Five queries: `soybean rate today`, `turmeric rate today`, `neemuch mandi bhav today`, `cotton price in maharashtra`, `mandi bhav today`.

## Method and caveats (read first)

- **The search tool is US-based (a Bing-style index), not Google India.** Rankings below are a proxy for what a user in India would see on Google. For `soybean rate today` the US index returned only US futures sites (CBOT soybeans), which says nothing about Google India.
- Each query was run twice. **S** = standard run on the exact query. **E** = "extended" run (a fresher, deeper search). For two queries the exact query returned India-irrelevant or single-domain results, so I also ran a close India-intent variant, marked **V** (e.g. `soybean rate today mandi`). Positions are labelled S1…, E1…, V1….
- Pages were opened with WebFetch, which returns page text converted to markdown. So **JSON-LD/schema and page weight could not be checked** (scripts are stripped). A raw-HTML download with curl was blocked by the session's permission policy, and I did not retry it another way. "Schema: —" means "not checkable", not "absent".
- **Many leading sites return HTTP 403 to automated fetches**: commodityonline.com, kisandeals.com, napanta.com, business-standard.com and timesbull.com. They are recorded as "could not fetch". For those rows, facts come from the search result title or snippet and are marked "(snippet)". I made no attempt to get round the blocks.
- Authority proxy = Tranco top-1M rank of the registrable domain (lower = stronger). "absent" = not in the top 1M.
- Today = 2026-12-14 (Monday). "Stale" = the latest price date shown is earlier than the date the page claims to be "today".
- Google SERP features (price OneBox, AI Overview) **cannot be observed** with this tool. Anything said about them is (inferred).

Abbreviations: m/M/Mo = min/max/modal; qtl = quintal (100 kg); CO = commodityonline.com; KD = kisandeals.com; NP = napanta.com; MK = maikisaan.com; KW = khetiwadi.com.

---

## 1. `soybean rate today`

**S run (exact query, US index):** S1 feedstuffs.com/commodities/soybean (Tranco 248,066), S2 commodity.com/soft-agricultural/soybean/price/ (183,820), S3 finance.yahoo.com/quote/ZS=F (68), S4 nasdaq.com/articles/soybeans-rally-mode-monday (2,904), S5 tradingeconomics.com/commodity/soybeans (3,233). All are **US CBOT futures in cents/bushel**, so the query is read as US intent. Not useful for India. (On Google India the results are almost certainly Indian mandi sites — (inferred) from the V run and from `keywords/2026-12` volumes.)

**V run (`soybean rate today mandi`), used as the India proxy:**

| Pos | URL | Domain (Tranco) | Type | Lang | Title / H1 | First price above fold | Latest date vs 14 Dec | Markets | m/M/Mo rows | History | Source | CSV | Updated stamp | URL pattern / est. pages | Words | Schema | UX / ads | Errors |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | https://www.commodityonline.com/mandiprices/soyabean | commodityonline.com (61,861) | commodity price site | EN (Hindi twin at /hi/mandibhav/soyabean) | "Soyabean market price Today (08 December 2026)" (snippet) | "the average Soyabean price is ₹10125/Quintal" (snippet) | 8 Dec: **6 days stale, labelled "Today"** | all-India | yes (snippet) | — | — | — | 8 Dec (title) | /mandiprices/{crop}, /{crop}/{state}, /district/{state}/{district}/{crop}, /hi/mandibhav/{crop}/{state}/{market}: tens of thousands (inferred) | — | — | could not fetch (403) | ₹10,125 average with an ₹8,000–12,000 range, against ₹7,200–7,500 on other sites the same week (snippet) → likely outlier contamination |
| V2 | https://www.commodityonline.com/mandiprices/soyabean/madhya-pradesh | CO (61,861) | commodity price site | EN | "Soyabean mandi price today in Madhya Pradesh" (snippet) | — | age tags **37–118 days** (snippet) | state | yes (snippet) | — | — | — | age tags | crop × state | — | — | 403 | "today" page carrying 37–118-day-old rows |
| V3 | https://www.commodityonline.com/mandiprices/district/madhya-pradesh/ujjain/soyabean | CO (61,861) | commodity price site | EN | "Soyabean Price Today in Ujjain District - Latest Market Rates & Trends" (snippet) | — | stale (snippet) | district | — | — | — | — | — | crop × district | — | — | 403 | stale under "Today" |
| V4 | https://www.kisandeals.com/mandiprices/SOYABEAN/MAHARASHTRA/CHATTRAPATI-SAMBHAJINAGAR-APMC | kisandeals.com (313,104) | commodity price site | EN | "Soyabean (Soya) Rate/Price Today in Chattrapati Sambhajinagar Mandi: ₹6,900/Qtl…" (snippet) | ₹6,900/Qtl in title; "₹1,192 above the 2026-27 MSP of ₹5,708" (snippet) | 3 Dec: **11 days stale** | one market | — | — | — | — | — | /mandiprices/{CROP}/{STATE}/{MARKET or ALL} + /district/: tens of thousands (inferred) | — | — | 403 | stale under "Today"; MSP context is a good idea |
| V5 | https://www.kisandeals.com/mandiprices/SOYABEAN/KARNATAKA/APMC-HUBBALLI | KD (313,104) | commodity price site | EN | "…Hubballi (Hubli) Mandi: ₹7,249/Qtl…" (snippet) | "₹7,249 / quintal ₹72.49/kg" (snippet) | 12 Dec: 2 days | one market | — | — | — | — | — | crop × market | — | — | 403 | **min ₹604 vs modal ₹7,249** (snippet): impossible-looking raw value passed straight through |

Also seen: https://www.maikisaan.com/mandi-bhav/soyabean/ (ranked V4 on `soyabean bhav aaj ka`; maikisaan.com absent from Tranco) is the **best page observed in this teardown**. Title "Soyabean Bhav Today (14 Dec): ₹7,535/qtl – Mandi Rate". First sentence: "The average modal price on 14 Dec 2026 is ₹7,535 per quintal (₹75.4/kg) across 80 markets." "Updated 14 Dec, 2:00 PM". Columns: Market, Variety, Grade, Min, Max, Modal (₹/qtl) and Per kg. It shows a 7-day average but no chart. Credits "Agmarknet, Govt. of India". Has en/hi/mr versions. App-install prompts. Agmarknet itself did not appear in the top results for `agmarknet soyabean price today`; NP pages did (https://www.napanta.com/commodity-agri-market/gujarat/soyabean/vyra).

- **Who dominates:** Agmarknet re-publishers with a page for every crop × state × market: CO (Tranco 61,861), KD (313,104), NP (202,780) and MK (absent). None is a high-authority domain.
- **Weakest on page one:** the CO MP and Ujjain pages (https://www.commodityonline.com/mandiprices/soyabean/madhya-pradesh) are labelled "today" while showing data 37–118 days old (snippet).
- **Gaps:** honest dates (most "today" pages are days to months old); outlier filtering (KD Hubballi ₹604 min; CO ₹10,125 average); history charts (none visible on MK); an MSP line (only KD does it); Hindi naming ("soyabean bhav") in one bilingual page.
- **Winnability: 2/5.** A head term with heavy re-crawl demand. Rivals are weak on quality but have years of indexed pages and daily freshness, and Google re-crawls a new domain too slowly for "today" (inferred).

---

## 2. `turmeric rate today`

| Pos | URL | Domain (Tranco) | Type | Lang | Title / H1 | First price above fold | Latest date vs 14 Dec | Markets | m/M/Mo rows | History | Source | CSV | Updated | URL pattern / est. pages | Words | Schema | UX / ads | Errors |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | https://www.business-standard.com/article/pti-stories/turmeric-eases-on-reduced-offtake-118052800537_1.html | business-standard.com (3,781) | news (PTI wire) | EN | "Turmeric eases on reduced offtake" (snippet) | — | **article from 2018**, but the page header shows the current date ("Tuesday, December 16, 2025 \| 04:16 PM IST", snippet) | futures/spot | no | no | PTI | no | header date is the render date | news archive | — | — | 403 | **8-year-old article ranking for "today"**; the live header date makes it look fresh |
| S2 | https://in.tradingview.com/symbols/NCDEX-TMCFGRNZM1! | tradingview.com (358) | futures/finance | EN | "Turmeric Futures Chart & Price — NCDEX:TMCFGRNZM1!…" / H1 "Turmeric Futures" | header "No trades"; FAQ "trades at 22,374 INR / 100KGM" | no quote timestamp | one contract (NCDEX) | no | full chart, performance 1D–all time | ICE Data Services / FactSet | no | none | per symbol | ~1,000–1,500 | — | "Get started"/"Go Pro" prompts | technical summary "Neutral" vs FAQ "sell"; expiry list inconsistent |
| S3 | https://procurementtactics.com/turmeric-prices | procurementtactics.com (363,600) | other (procurement blog) | EN | "Turmeric Prices – Historical Graph [Realtime Updates]" | "The current price is and is last updated on ." (**blank**) | none | none | no | empty chart placeholder | none for prices | no | blank | one page per commodity | ~1,000 | — | course upsells | **empty price fields under a "Realtime" title**; kg vs pound units conflict |
| S4 | https://www.napanta.com/agri-commodity-prices/gujarat/turmeric-raw/ | napanta.com (202,780) | commodity price site | EN | "Turmeric(raw) Mandi Price in Gujarat Today" (snippet) | "On 03 November 2026, Turmeric(raw) traded between ₹2,000 and ₹4,500 per quintal…" (snippet) | 3 Nov: **41 days stale** | state | yes (snippet) | — | Agmarknet (search summary) | — | — | /agri-commodity-prices/{state}/{crop}/[{DD-Mon-YYYY}] + /commodity-agri-market/{state}/{crop}/{market}: very large, 100k+ (inferred from dated URLs back to 2024) | — | — | 403; titles push the app ("Download NaPanta Smart Kisan Agri App") | stale under "Today"; ₹2,000–4,500 is several times lower than other states (raw vs dried turmeric, not explained) |
| S5 | https://www.napanta.com/agri-commodity-prices/odisha/turmeric/ | NP (202,780) | commodity price site | EN | "Turmeric Mandi Price in Odisha Today" (snippet) | "On 24 August 2026, Turmeric traded between ₹13,500 and ₹15,100…" (snippet) | 24 Aug: **112 days stale** | state | yes | — | — | — | — | crop × state | — | — | 403 | stale under "Today" |

E run (`turmeric rate today mandi india`) brought in: CO state and district pages (https://www.commodityonline.com/mandiprices/turmeric/maharashtra, https://www.commodityonline.com/mandiprices/district/tamil-nadu/erode/turmeric, both 403; **per-kg units**: "₹202.24 per kg as of 02 Dec '26", snippet; age tags 17–110 days); KD (https://www.kisandeals.com/mandiprices/TURMERIC(RAW)/ALL/ALL, 68-day age tag, snippet); https://farmer.in/mandi-bhav/turmeric/ (absent from Tranco; fetched: title "Turmeric Price: ₹9,100/quintal - हल्दी भाव", H1 "Turmeric Price (last reported 24 September 2026)", table header "Agmarknet · 2026-06-01", **headline ₹9,100 is below every one of its 11 table modals** (lowest ₹9,750), "LIVE Today's Turmeric Arrivals" empty, WhatsApp/callback prompts); https://khetisetu.com/mandi-bhav/turmeric (absent; title "Turmeric Mandi Bhav Today: ₹17,300/qtl (8 Dec 2026)", range "₹1000 and ₹30000" (snippet); fetch returned **HTTP 404**).

- **Who dominates:** a mix of brands (Business Standard, TradingView) with no current mandi data, plus Agmarknet re-publishers (NP, CO).
- **Weakest on page one:** S3 procurementtactics (blank price) and S1 (a 2018 news story). **Page one is genuinely poor in this index.**
- **Gaps:** no page states which turmeric it is (raw/finger/bulb; Erode, Nizamabad, Sangli, Warangal); ₹/kg vs ₹/qtl differs between sites; nobody shows a clean national snapshot with an explicit "latest report date"; there is no Hindi "haldi" pairing except on farmer.in.
- **Winnability: 3/5.** The bar is low (stale news, empty pages), but it is still a head term. Google India's page one probably differs and favours KD, CO, NP and news (inferred). Big markets (Erode, Nizamabad, Sangli) are likely easier routes than the head term.

---

## 3. `neemuch mandi bhav today`

S run: **all 17 results were dated khetiwadi.com pages** (e.g. https://khetiwadi.com/mandi/neemuch-mandi-bhav/30-01-2026, …/26-08-2025, …/09-05-2025). The newest dated URL in the results was 07-03-2026 (search summary). E run:

| Pos | URL | Domain (Tranco) | Type | Lang | Title / H1 | First price above fold | Latest date vs 14 Dec | Markets | m/M/Mo rows | History | Source | CSV | Updated | URL pattern / est. pages | Words | Schema | UX / ads | Errors |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | https://khetiwadi.com/mandi/neemuch-mandi-bhav/30-01-2026 | khetiwadi.com (absent) | agri app + Hindi mandi reports | HI (EN toggle) | "Neemuch Mandi Bhav 30 Jan 2026 \| नीमच मंडी भाव…" / H1 "नीमच मंडी भाव" | "ऊटी लहसुन में ₹21,351 तक भाव और अच्छी लेवाली देखने को मिली।" | URL 30 Jan; banner "इस तारीख के लिए रिपोर्ट उपलब्ध नहीं है"; shows the "मंडी रिपोर्ट 14 December 2026" body; stamp "अपडेट 15 Mar 2026" | one market | **min/max only, no modal**; ~80–90 commodity cards | per-crop chart links /mandi/chart/{crop}/Neemuch%20Mandi | **own reporting from mandi video/audio** ("वीडियो में … ऑडियो स्पष्ट नहीं है") | no | conflicting | /mandi/{mandi}-mandi-bhav/{DD-MM-YYYY}: ~40 mandis in sitemap × daily archive back to 2023 ≈ tens of thousands of dated URLs (inferred) | 1,000+ HI | — | app install, WhatsApp | **3 conflicting dates; अकरकरा min ₹27,000 > max ₹23,000**; cards contradict the report (garlic max ₹10,000 vs ₹23,200) |
| E1 | https://dailymandibhav.net/neemuch-mandi-bhav/ | dailymandibhav.net (932,761) | Hindi mandi blog (WordPress) | HI | "Neemuch Mandi Bhav Today - आज के नीमच मंडी" | "आज के नीमच मंडी में सोयाबीन के भाव 4300 के आस पास है।" | chart dated 10 Dec 2026: **4 days stale, labelled "आज"** | one market | **the price table is a JPG** (IMG-20261210-WA0036.jpg, a WhatsApp image of the mandi chart) | none | "कार्यालय कृषि उपज मंडी समिति नीमच" | no | post date 10 Dec | /{mandi}-mandi-bhav/ (one evergreen URL per mandi, ~7 linked) | ~1,000–1,300 | — | app + WhatsApp group prompts | "soybean ~4,300" conflicts with ~₹7,450 elsewhere (search summary, 30 Nov); poppy "135550" |
| E2 | https://indiamandi.in/ | indiamandi.in (absent) | app-style aggregator (homepage) | HI/EN | "India Mandi - सभी मंडियों के दैनिक भाव \| Mandi Bhav Today \| Live APMC Rates" | **nothing rendered** (JS shell) | — | all-India claimed | — | — | — | — | — | — | ~12 (title only) | — | — | ranks with an empty client-rendered page (title/meta only) |
| E3 | https://ekisan.net/neemuch-mandi-bhav/ | ekisan.net (absent) | Hindi mandi blog | HI | "Neemuch Mandi Bhav Today \| आज के नीमच मंडी भाव" / H1 "Neemuch Mandi Bhav नीमच मंडी भाव" | table; footnote "भाव रुपये प्रति क्विंटल में हैं।" | **14 Dec 2026: today** | one market | **24 rows, min/max/modal** in HTML | none | **none cited** | no ("Image शेयर करें") | "December 14, 2026 by admin" | /{mandi}-mandi-bhav/ (~10 MP mandis) | ~350–450 | — | ad banner, WhatsApp popup (link "#"), farmer registration form | wide spreads (garlic 5,100–26,551) left unexplained |
| E4 | https://www.kisanupaj.com/MandiBhav/mp/Neemuch/neemuch-mandi-bhav-today-list | kisanupaj.com (absent) | Hindi mandi site | HI/EN | "नीमच-Neemuch Mandi Bhav Today List - Kisan Upaj" (snippet) | — | Sep–Oct 2026 data (search summary): **stale** | one market | — | — | — | — | — | /MandiBhav/{state}/{Mandi}/{Mandi}-mandi-bhav/{Crop}-bhav-today-{Mandi} (crop × market) | — | — | **could not fetch (HTTP 522)** | stale under "Today" |

- **Who dominates:** small Hindi sites run by people who **get the Neemuch mandi committee's daily chart (often as a WhatsApp image) or film the auction**: KW (https://khetiwadi.com/mandi/neemuch-mandi-bhav/30-01-2026), dailymandibhav (https://dailymandibhav.net/neemuch-mandi-bhav/), ekisan (https://ekisan.net/neemuch-mandi-bhav/). None is in Tranco's top ~900K, so authority is very low.
- **Weakest:** indiamandi.in (empty JS shell) and kisanupaj (stale, and down at fetch time).
- **Their edge we can't copy from Agmarknet:** Neemuch's commodity list includes poppy, ashwagandha, chia, kalonji, akarkara and isabgol (https://dailymandibhav.net/neemuch-mandi-bhav/, https://ekisan.net/neemuch-mandi-bhav/). Whether Agmarknet reports Neemuch daily, and for these minor crops, **must be checked in the feed before committing** (inferred risk: Agmarknet covers fewer commodities or reports late for this mandi).
- **Gaps:** nobody shows history (trend charts, 30-day tables) on the evergreen URL. Sources are missing or vague. The tables contain errors (min > max at KW).
- **Winnability: 2/5.** Authority is low, but these sites post same-day, in Hindi, with coverage Agmarknet may lack. A once- or twice-a-day Agmarknet build would likely be a day behind on the crops searchers care about (garlic, soybean, poppy). It is winnable only if the feed covers Neemuch on the same day (verify).

---

## 4. `cotton price in maharashtra`

S run: **all 16 results were dated napanta.com pages** (e.g. https://www.napanta.com/agri-commodity-prices/maharashtra/cotton/21-May-2025/, …/09-Sep-2025/, …/04-Feb-2024/). Every title is "For Todays Live AMC Mandi Market Prices - Download NaPanta Smart Kisan Agri App". E run (`…today`):

| Pos | URL | Domain (Tranco) | Type | Lang | Title / H1 | First price above fold | Latest date vs 14 Dec | Markets | m/M/Mo rows | History | Source | CSV | Updated | URL pattern / est. pages | Words | Schema | UX / ads | Errors |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | https://www.napanta.com/agri-commodity-prices/maharashtra/cotton/21-May-2025/ | NP (202,780) | commodity price site | EN | app-promo title (above) | "average of about ₹8,500 per quintal … on 21 May 2025" (search summary) | **May 2025: 19 months old** | state | yes (snippet) | dated archive URLs | Agmarknet (inferred) | — | — | state × crop × **date** URLs back to Feb 2024: very large (inferred) | — | — | 403 | archive pages outrank the live page; duplicate titles on every dated URL |
| E1 | https://www.commodityonline.com/mandiprices/cotton/maharashtra | CO (61,861) | commodity price site | EN | "Cotton Price Today in Maharashtra - Latest Market Rates & Trends" (snippet) | "average of about ₹9,396 per quintal" (search summary) | date unclear | state | yes | — | — | — | — | crop × state | — | — | 403 | — |
| E2 | https://www.napanta.com/agri-commodity-prices/maharashtra/cotton/ | NP (202,780) | commodity price site | EN | "Cotton Mandi Price in Maharashtra Today" (snippet) | "On 06 December 2026, Cotton traded between ₹8,500 and ₹9,885 per quintal … average modal price of ₹9,249" (snippet) | 6 Dec: **8 days stale** | state, per-market rows (Nagpur cited) | yes | — | — | — | — | crop × state | — | — | 403 | stale under "Today" |
| E3 | https://www.commodityonline.com/mandiprices/district/maharashtra/pune/cotton | CO (61,861) | commodity price site | EN | "Cotton Price Today in Pune District…" (snippet) | — | — | district | — | — | — | — | — | crop × district | — | — | 403 | Pune is not a cotton district (a thin page, inferred) |
| E4 | https://hellokisaan.com/mandirates/maharashtra/cotton | hellokisaan.com (absent) | agri/tractor marketplace | EN (+HI labels) | "Cotton Mandi Rates Today in Maharashtra" (title = H1) | "Today Cotton mandi prices in Maharashtra range between **₹0** and **₹0** per quintal" | "Last Updated 2026-10-09": **66 days** | 0 markets | none | none | "Official APMC Data" | no | 2026-10-09 | /mandirates/{state}/{crop} (36 states) | ~500 | — | WhatsApp/SMS alert, enquiry and OTP login modals | **₹0 prices described as "Stable"** |
| E5 | https://www.maikisaan.com/mandi-bhav/cotton/maharashtra/ | maikisaan.com (absent) | agri app + price pages | EN (+/hi/, /mr/) | "Cotton (Kapus) Bhav Maharashtra Today (14 Dec): ₹9,281/qtl" / H1 "Cotton (Kapus) Mandi Bhav Today in Maharashtra" | "Cotton in Maharashtra averages ₹9,281/qtl, 2.6% above the India average of ₹9,048." | **14 Dec: today** | **2 markets** (Akola Desi ₹9,612; Hingoli ₹8,950) | yes + ₹/kg | none (district "latest report" dates 22 Nov–12 Dec) | "Agmarknet, Govt. of India" | no | "Updated 14 Dec, 2:00 PM" | /mandi-bhav/{crop}/{state}/{district}/ + /mandi-bhav/market/{state}/{district}/{market}/; sitemap-mandi.xml **>10 MB** ⇒ tens of thousands of URLs (inferred) | ~900–1,000 | — | app prompts, QR codes, Buy & Sell | "Hingoli had the most markets" (tie: 1 each); lowest/highest labels use modal not min/max; timestamp without a year |

Also seen: https://cottonprice.in/ (absent from Tranco). "Data sourced from data.gov.in". The whole table loads client-side, and the fetch showed "Fetching live data…", ₹0 everywhere and "Last Updated: Loading...". There are "728x90 Ad Space" placeholders. It is a **client-side data.gov.in app that still gets indexed**. https://www.cmv360.com/emandi/cotton/maharashtra (64,580) and https://www.kisandeals.com/mandiprices/COTTON/MAHARASHTRA/ALL (403) also appeared; the search summary called their data 2025 / early 2026.

- **Who dominates:** NP (archive pages) and CO, followed by app-backed sites (MK, hellokisaan, cmv360).
- **Weakest:** hellokisaan (₹0) and cottonprice.in (₹0, JS). Two of roughly ten results show no data at all.
- **Data reality:** Agmarknet reporting for Maharashtra cotton is thin. MK found only 2 reporting markets on 14 Dec, and other districts' latest reports ran from 22 Nov to 12 Dec (https://www.maikisaan.com/mandi-bhav/cotton/maharashtra/). Cotton (kapas) here sells mostly through CCI procurement and private ginners. A page built only on "today" will often be near-empty, so **it must show "latest report per market" with dates plus a 30/90-day trend, and the CCI MSP for kapas.**
- **Gaps:** there is no trend chart anywhere. No page explains kapas vs lint, ₹/qtl vs ₹/candy, or Desi vs long-staple. No district ranking.
- **Winnability: 3/5.** This is not a "today" query, so freshness matters less. The current results are stale archives or empty pages, and a well-structured state page with history and honest per-market dates can compete within 12 months (inferred).

---

## 5. `mandi bhav today`

S run: S1–S2 https://khetiwadi.com/mandi/mandsaur-mandi-bhav/07-06-2023 and …/28-07-2023 (**June/July 2023 Mandsaur archive pages** ranking for "today"); S3–S4 https://www.timesbull.com/?p=666922 and https://www.timesbull.com/today-latest-mandi-bhav-strong-price-rise-in-cotton-moong-guar-and-sesame/amp (Tranco 338,166; Hindi news; the search summary dated it 27 Nov 2025; 403). E run:

| Pos | URL | Domain (Tranco) | Type | Lang | Title / H1 | First price above fold | Latest date vs 14 Dec | Markets | m/M/Mo rows | History | Source | CSV | Updated | URL pattern / est. pages | Words | Schema | UX / ads | Errors |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | https://www.kisantak.in/mandi-bhav | kisantak.in (absent; India Today group farm channel, inferred) | news (Hindi agri) | HI/EN | "Mandi Bhav Today \| आज का मंडी भाव \| All India APMC Mandi Rates" / H1 "Mandi Bhav Today" | "यहां आपको मिलेगी पूरे देश की … ताजा रेट की रियल टाइम जानकारी।" (no number) | "Trending Detail from 22-04-2026 to 22-04-2026": **~8 months stale** | all-India (filters) | **no rows rendered**; columns are arrivals/trade in quintals, **no price columns** | none | none | no | none | no crop/market URLs seen | ~200 | — | several ad slots, "Add to Home Screen" | **headline promises prices; the table has none** |
| E2 | https://www.facebook.com/MandibhavToday/ | facebook.com (5) | social page | HI | "Mandi Bhav Today" | not fetched (social platform) | — | — | — | — | — | — | — | — | — | — | login wall (inferred) | — |
| E3 | https://www.youtube.com/c/MANDIBHAVTODAY | youtube.com (9) | YouTube channel | HI | "MANDI BHAV TODAY - YouTube" | not fetched | — | Punjab/Haryana/UP (search summary) | — | — | — | — | — | daily videos (inferred) | — | — | — | — |
| E5 | https://gyanwani.com/42097 | gyanwani.com (786,289) | local Hindi news | HI | "Betul Mandi Bhav 14 December 2026 : आज 14 दिसंबर 2026 के बैतूल कृषि मंडी भाव, 16 हजार बोरे रही उपज की आवक" | "उपज के दामों में भी उतार चढ़ाव देखने को मिल रहा है।" (**no number**) | **14 Dec: today** | one market | **no prices at all** | none | none | no | 14 Dec | one numeric post per mandi per day (/42045/, /42072/ …) | ~70–80 body | — | "Advt" blocks | headline says 16,000 sacks, body says 14,265 |
| E6 | https://manditoday.com/?lang=en | manditoday.com (absent) | app + aggregator | EN/HI | "Mandi Today - Today's Mandi Bhav \| Live Mandi Bhav" | ticker "Brinjal₹3600▲ 80.0%" | **no date anywhere** | claims "4,000+ Indian APMC mandis" | no table on the homepage | claims 7D/30D/1Y charts (not rendered) | "government and private sources" | no | none | /commodity/{crop}-{market}-{district}-{state}-{id}, /browse-mandi/{state}/{district}, /articles/{slug}: large (inferred) | ~1,500–1,800 | — | app prompts, "Sell Crop" | ticker duplicated; % changes without a period |

E4 was Wikipedia "Bhaarat Today" (irrelevant). E9 https://mandibhavtoday.net/ (absent; "Copyright © 2023", no prices on the homepage, logo alt text "Movie prime").

- **Who dominates:** brands and channels, not data pages: India Today's Kisan Tak, a YouTube channel, a Facebook page, local Hindi news, and stale KW archives. On Google India, apps and big Hindi news (Dainik Bhaskar, News18 Hindi, TV9 Hindi, Krishi Jagran) are likely to be strong (inferred; not observed).
- **Weakest:** Kisan Tak's empty table (https://www.kisantak.in/mandi-bhav) and the 2023 KW archive.
- **Gaps:** almost no result answers the query with numbers. A national "today's mandi summary" (top movers, key crops, arrivals) would be the only page with real data, but the query is navigational (the user wants their own mandi).
- **Winnability: 1/5.** A generic head term owned by brands and channels. Intent is ambiguous ("which mandi?"), and a new domain cannot win the freshness race. Treat it as a hub/nav page, not a target.

---

## Official sources: do they rank, and are they usable?

- **agmarknet.gov.in** (Tranco 915,130) and **enam.gov.in** (507,321) **did not appear in any top-10** across all 12 search runs, including `agmarknet soyabean price today` (NP pages ranked instead).
- https://agmarknet.gov.in/ ("Agmarknet 2.0") returned **only a title** to the fetcher: a client-rendered app with no price data in the HTML, so there are no crawlable per-crop or per-market pages (inferred). https://enam.gov.in/web/dashboard/trade-data returned navigation and a "Commodity Parameter" widget but **no prices without JS**. The project inventory notes Agmarknet's robots.txt allows crawling. The problem is rendering, not blocking.
- Mobile usability could not be rendered with this tool. From the structure (filter forms, JS dashboards, no per-crop URLs), both are poor for a farmer arriving from search (inferred).
- **Consequence:** the government source is invisible in search, so every result is a re-publisher. That is exactly the gap a clean, credited Agmarknet page fills, but it is also why ~15+ re-publishers already exist.

## Google price features / AI Overview

Not observable with this tool. (Inferred) For Indian mandi queries Google does not have a structured commodity-price OneBox like the one for stocks and currencies. AI Overviews may appear for "{crop} rate today" and would quote an aggregator. GEO-friendly direct-answer sentences (MK's "The average modal price on 14 Dec 2026 is ₹7,535 per quintal … across 80 markets") are the format such summaries quote.

---

## 2. Patterns across queries

**Error census (observed):** of ~25 India-relevant pages opened or seen in snippets:
- **≥ 12 were labelled "today" but showed data 4 days to 19 months old** (CO MP/Ujjain/national, KD Sambhajinagar, NP Gujarat/Odisha/Maharashtra, NP dated cotton pages, farmer.in, dailymandibhav, kisanupaj, hellokisaan, Kisan Tak, KW Mandsaur 2023).
- **5 pages showed no data at all**: procurementtactics, hellokisaan, cottonprice.in, indiamandi.in, Kisan Tak.
- **Impossible or suspicious values passed through unchecked:** KD Hubballi min ₹604 vs modal ₹7,249; KW min > max; CO soybean average ₹10,125; farmer.in headline below every table row.
- **Units are not standard across sites** (CO turmeric in ₹/kg, others ₹/qtl; Kisan Tak table in quintals of arrivals, not prices).
- Only maikisaan was same-day, consistent, sourced and bilingual: https://www.maikisaan.com/mandi-bhav/soyabean/.

**Table stakes (to be on page one at all)**
| Item | What winners do |
|---|---|
| Freshness | Daily. MK stamps "Updated 14 Dec, 2:00 PM", i.e. a fixed batch time rather than live, which shows a once- or twice-daily static build can match the best competitor. Local Hindi sites post same-day for named mandis. |
| Page set | crop (national) + crop × state + crop × district + crop × market + market hub, often ×2–3 languages. NP and KW also keep **dated archive URLs** per day. |
| Language | Hindi or bilingual for market and "bhav" queries (KW, dailymandibhav, ekisan, gyanwani are Hindi-first). English plus a Hindi crop name works for "{crop} rate/price" (MK, CO, KD). MK ships en/hi/mr. |
| Coverage | All-India Agmarknet re-publishers (CO, KD, NP, MK) vs single-mandi specialists (Neemuch). |
| Answer in title | Price and date in the `<title>` ("Soyabean Bhav Today (14 Dec): ₹7,535/qtl"; KD "…: ₹6,900/Qtl"). This is now the norm for CTR. |

**Differentiators (nobody does these well; observed absence)**
- Honest "latest report date" per market instead of a blanket "today"
- Validation: min ≤ modal ≤ max, outlier rejection, a single unit plus a per-kg conversion
- **History on the same URL**: 30/90/365-day modal chart and an arrivals trend (MK shows only a 7-day average; none observed with a chart)
- MSP comparison (only KD); seasonality ("best month to sell" exists on farmer.in but is empty)
- CSV download and an embeddable chart (none)
- Clear crop definitions (raw vs dried turmeric; kapas vs lint)
- Proper credit (Agmarknet via data.gov.in, GODL)

**Scale (it is a scale game)**
| Site | Observed URL patterns | Est. indexed price pages |
|---|---|---|
| napanta.com | state×crop×**date**, crop×market | 100k+ (inferred: dated URLs from Feb 2024 to now × states × crops) |
| maikisaan.com | crop, crop×state, crop×district, market, ×en/hi/mr | sitemap-mandi.xml > 10 MB ⇒ ~50k–80k URLs (inferred at ~150 bytes/entry) |
| commodityonline.com | crop, crop×state, crop×district, crop×market, + /hi/ twin | tens of thousands (inferred) |
| kisandeals.com | crop×state×market, crop×state/ALL, district | tens of thousands (inferred) |
| khetiwadi.com | ~40 mandi hubs (sitemap) + daily dated archive since 2023 + crop×mandi charts | ~40k dated URLs (inferred: 40 × ~1,000 days) |
| ekisan / dailymandibhav | 7–10 evergreen mandi URLs | < 50 (inferred) |

Agmarknet supplies about 16,700 rows a day (see `docs/seo-opportunity.md`). The full crop × market space is in the tens of thousands of pairs. **Matching the big four 1:1 would need ~20k–50k pages**, which breaks the project's Cloudflare Pages free cap (20,000 files; switch at ~15,000) and makes daily full rebuilds expensive in GitHub Actions minutes. **We should not try to match them on count.** The small single-mandi sites prove that **one excellent evergreen URL per named mandi can rank with almost no authority** (ekisan.net, dailymandibhav.net: absent or ~930K in Tranco).

---

## 3. Beat-this spec: IndiaInCharts mandi page family

**Page set (phased; all evergreen URLs, no dated archive URLs)**
| Level | URL | Launch set | Later | Notes |
|---|---|---|---|---|
| Crop (national) | `/mandi/{crop}/` e.g. `/mandi/soybean/` | top 40 crops by Planner volume | ~150 | Answers "{crop} rate today", "{crop} bhav" |
| Crop × state | `/mandi/{crop}/{state}/` | ~150 pairs with demand and ≥ 5 reporting markets in 30 days | ~1,000 | Answers "cotton price in maharashtra" |
| Market hub | `/mandi/market/{state}/{market}/` e.g. `/mandi/market/madhya-pradesh/neemuch/` | ~100 named mandis with Planner demand (Neemuch, Indore, Mandsaur, Kota, Bikaner, Unjha, Nizamabad, Erode, Lasalgaon, Rajkot…) | ~500 | All crops reported at the market that day |
| Crop × market | `/mandi/{crop}/{state}/{market}/` | only where demand exists (e.g. garlic-neemuch, onion-lasalgaon, turmeric-erode, jeera-unjha) ~100 | ~2,000 (with quality gate) | Biggest near-duplicate risk |
| Hub | `/mandi/` ("mandi bhav today" summary: movers, key crops, state links) | 1 | — | Nav and internal-link hub, not a ranking bet |

**Minimum credible launch: ~400 pages**, growing to ~3–4k. Stay below the 15k Pages threshold, or move the family to Worker + R2 with owner approval (§4). Quality gate per page (§6.4): ≥ 1 report in the last 7 days and ≥ 20 report-days in the last 90 days. Otherwise `noindex`, or show a "no recent reports" page with history.

**Title pattern** (bilingual, answer in the title, date always explicit):
- Crop: `Soybean Rate Today (14 Dec 2026): ₹7,535/qtl | सोयाबीन भाव आज`
- Market: `Neemuch Mandi Bhav Today (14 Dec 2026) | नीमच मंडी भाव – Garlic, Soybean, Wheat`
- Crop × state: `Cotton (Kapas) Price in Maharashtra Today: ₹9,281/qtl (14 Dec 2026) | कापूस भाव`
- If the newest data is older than today, the title says "Latest" with the real date, never "Today". This is the trust differentiator.

**First sentence** (direct answer, GEO-quotable): "On 14 Dec 2026 the average modal price of soybean was ₹7,535 per quintal (₹75.35/kg) across 80 mandis reporting to Agmarknet. That is 0.1% below its 7-day average and ₹1,827 above the 2026-27 MSP of ₹5,708." (MSP value to verify; the number-match test applies.)

**Freshness cadence:** build at least twice a day (~14:00 and ~21:00 IST, (inferred) when most markets have reported; check against the feed's actual arrival times). Show "Data as of {date}, built {time} IST". An extra early build (~11:00) only for the market hubs if feed timing supports it. Pages for live URLs auto-promote (existing §11 rule).

**History depth:** 30-day daily table + 1-year modal chart on the same URL. Seasonal "average by month" from ≥ 3 years once backfilled (data.gov.in daily resource only holds current data, so **start archiving our own snapshots on day one**; any backfill source needs a licence check).

**Table:** Market · District · Variety · Grade · Min · Max · Modal (₹/qtl) · ₹/kg · Arrivals (t) · Report date. Rows older than today are greyed out with their date. Sortable, with CSV download. Validation: min ≤ modal ≤ max, outliers beyond ±3 MAD from a market's 30-day median are flagged rather than shown silently, and one unit throughout.

**Chart:** SVG at build time. Modal-price line (30d/1y toggle as a small island) with a min–max band and an MSP reference line. On market hubs, a "today vs 7-day average" bar per crop. 1080×1350 and 1200×675 infographic per crop page ("Soybean, 14 Dec: ₹7,535/qtl, +x% w/w").

**Schema:** `Dataset` (creator Agmarknet/DMI, licence GODL-India, temporalCoverage, spatialCoverage, distribution = CSV), `BreadcrumbList`, `Organization`. FAQ markup optional (MSP, units, "which market is highest today"). No `Product`/`Offer` (these are not offers to sell).

**Internal links:** crop ↔ crop×state ↔ market hub ↔ crop×market; "highest/lowest market today" links; neighbouring mandis (same district or state); links to state profile hubs and the inflation/CPI-food pages; Hindi crop-name aliases in visible text (haldi, sarso, kapas, lahsun, makka).

**Copy / summary:** 100–250 words generated from facts: rank of markets, w/w and y/y change, arrivals vs 30-day average, MSP gap, spread across markets. No boilerplate "tips for farmers".

**Honest verdict**
- **Head terms ("soybean rate today", "mandi bhav today"):** a static site rebuilt 1–2× a day will **not** beat established apps and news within 12 months. Google refreshes new domains too slowly for "today" intent, and those results are held by brands with thousands of aged URLs (inferred). Scores 1–2.
- **Crop × state and named-crop pages ("cotton price in maharashtra", "turmeric price erode"):** **competitive.** Page one here is full of stale archives, ₹0 pages and wrong values. A twice-daily build matches the best competitor's cadence (MK "Updated … 2:00 PM"), and history, validation and honest dates are clear wins. Scores 3.
- **Named mandis ("neemuch mandi bhav today"):** feasible **only if Agmarknet reports that market same-day for its key crops.** Local Hindi blogs post the mandi's own chart and cover minor crops the feed may miss. Check feed coverage for the top 20 named mandis before building. Score 2, rising to 3 where coverage is good.
- **Minimum page set to matter:** ~400 pages at launch (40 crops, ~150 crop × state, ~100 markets, ~100 crop × market), every one with history. Grow to ~3–4k pages under the quality gate. Don't chase the competitors' 50k–100k: their extra URLs are mostly dated or empty pages that the quality gate would reject anyway.
- **Prerequisites before building:** Agmarknet licence check (`docs/licences/`); a feed-coverage audit (markets per day, report lag, Neemuch and Maharashtra cotton specifically); start snapshotting the daily feed now (no history otherwise); confirm the file-count and Actions-minutes budget for twice-daily rebuilds of ~4k pages.
