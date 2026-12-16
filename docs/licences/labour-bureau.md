# Licence record — Labour Bureau (CPI-IW, CPI-AL/RL)

| Field | Value |
|---|---|
| Publisher | Labour Bureau (attached office, Ministry of Labour & Employment), Chandigarh |
| Terms URL | https://labourbureau.gov.in/websitepolicy (section "6. Copyright Policy") · https://labourbureau.gov.in/termsandconditions · previous version: https://web.archive.org/web/20261121112822/https://www.labourbureau.gov.in/termsandconditions |
| Date checked | 2026-12-15 (fetches ran into the early hours of 2026-12-16) |
| Checked by | Claude Code: **owner to confirm** |
| Evidence | `evidence/2026-12-15/` (checksums in `SHA256SUMS`): `labourbureau-live-copyright-policy-excerpt.txt` (live site is a single-page app; the policy text sits in its JS bundle `index-wEk_DIGv.js`, whose SHA-256 the excerpt records), `labourbureau-termsandconditions-wayback-20261121.html` (old permissive wording), `mospi-cpi-2024-first-press-release-2026-02-12.pdf`, `oea-wpi-linking-factor-2022-23.html`. Full copies of pages whose terms restrict reproduction (the JS bundle, the 24 Nov 2026 archived Website Policy, the live page shell) are kept off the public repo in `data/raw/licence-evidence/2026-12-15/`. |
| Status | ✅ **Usable with credit (owner decision 2026-12-16, `docs/decisions.md`); no permission email.** ⚠ The terms' wording, kept for the record: **Permission needed.** The relaunched Labour Bureau site says its contents "may not be reproduced partially or fully, without due permission". The old "may be reproduced free of charge" clause has been removed. Do not republish CPI-IW taken from labourbureau.gov.in until the Bureau replies, or take it through a licensed route (see below). |

## Terms (quoted)

**Live site (relaunched between 21 Nov and 15 Dec 2026, inferred from Wayback captures), Website Policy → "6. Copyright Policy":**

> "Contents of this website may not be reproduced partially or fully, without due permission from the Labour Bureau, Ministry of Labour and Employment. If referred to as a part of another website, the source must be appropriately acknowledged. The contents of this website cannot be used in any misleading or objectionable context."

**Live site, Website Policy → "1. Hyper Linking Policy":**

> "Prior permission is required before hyperlinks are directed from any website/portal to this site. Permission for the same, stating the nature of the content on the pages from where the link has to be given and the exact language of the Hyperlink should be obtained by sending a request through the contact us page."

**Live site, Terms & Conditions** (disclaimer only; it no longer contains a reproduction clause):

> "Material on this website is provided "as is", without warranty of any kind, either express or implied. … The Labour Bureau, Ministry of Labour and Employment, does not warrant or represent that any material on this website is accurate, complete, adequate, or up to date. Material on this website is not guaranteed to be an exact reproduction of officially adopted text."

Live footer: "© 2026 All Rights Reserved - Labour Bureau."

**Previous site (Terms and Conditions, last Wayback capture 21 Nov 2026). This clause has been removed from the live site:**

> "Material featured on this website may be reproduced free of charge. However, the material has to be reproduced accurately and not to be used in a derogatory manner or in a misleading context. Wherever the material is being published or issued to others, the source must be prominently acknowledged. However, the permission to reproduce this material shall not extend to any material which is identified as being copyright of a third party. Authorization to reproduce such material must be obtained from the department/copyright holder concerned. These terms and conditions shall be governed by and construed in accordance with the Indian Laws."

The old site already had the restrictive "Copyright Policy" in its Website Policy (capture 24 Nov 2026), so the two old pages contradicted each other. The relaunch resolved that in favour of the restrictive wording. Both texts are standard NIC templates (inferred). Nothing mentions commercial use either way.

**data.gov.in (GODL-India) mirror: none that is usable.** A catalogue API search on 2026-12-15 found **no Labour Bureau-published CPI-IW or CPI-AL/RL series** on data.gov.in. It found only fragments:
- `f00da296-4647-4e84-bcb8-3413a93da6b0` "Consumer Price Index For Industrial Workers upto 2013" (listed under MoSPI; centre × item weights, years 2007–2013)
- Tamil Nadu DES (tn.data.gov.in): `783b97e6-dd1e-4b23-8807-6ac20be55c28` time series 2001–2015 (TN centres only), `0af20722-b9b9-420d-822f-137173d5d118` all-India 2006–2014, `b78951aa-a2d3-4e06-8943-3f9e7dc9f81c` all-India (2001=100), from the Statistical Handbook 2018
- Rajya Sabha answer tables, e.g. `24654665-92a9-42c5-b40e-8ffd10d5fe4b` month-wise all-India CPI-IW 2017-18 to 2019-20
- CPI-AL: `76b23d5f-1dd2-4294-ab3a-5946abe45076` all-India CPI-AL (1986-87=100) 1995-96 to 2014-15 (Dept of Animal Husbandry & Dairying)

None of these gives a continuous, current all-India series. Resource URL pattern: `https://www.data.gov.in/resource/<slug>`. The data.gov.in website returned 403 to automated fetches, so the IDs above come from the official catalogue API.

## Datasets covered

| Series | Base | Linking factors (official) | Years available | Publisher URL | Format | data.gov.in mirror |
|---|---|---|---|---|---|---|
| **CPI-IW** (current) | 2016=100, effective Sep 2020 | **2.88** to 2001=100 ("linking factor for the conversion of new series index to previous series on base 2001=100 is 2.88"; old = new × 2.88) | Monthly from Sep 2020; released "on the last day of the ongoing month" for the previous month | labourbureau.gov.in → Leaps & Schemes → CPI-IW (monthly press notes, PDF; "Linking Factor & Monthly Index Letter … [Sep-2020]") | PDF press notes; on-site charts | No |
| CPI-IW | 2001=100 (Jan 2006 – Aug 2020) | **4.63** to 1982=100, general index (4.58 food) (RBI HBS note: "linking the 2001 series with the 1982 series by using the linking factor 4.63") | 2005-06 to 2020 | Labour Bureau; RBI Handbook Table 34 | PDF / XLSX (RBI) | Fragments only (TN DES) |
| CPI-IW | 1982=100 (Oct 1988 – Dec 2005) | **4.93** to 1960=100, general index (4.98 food) (Economic Survey 2002-03, https://www.indiabudget.gov.in/budget_archive/es2002-03/chapt2003/tab53.pdf: "conversion factor from the new to the old series is 4.93 in regard to the General index"; quoted from a search snippet, PDF not opened; also shown as "Linking Factor 4.93" in RBI Bulletin table No. 36) | 1988 to 2005 | Labour Bureau; RBI Bulletin; Economic Survey statistical appendix (indiabudget.gov.in archive) | PDF | No |
| CPI-IW | 1960=100 (and earlier 1949, 1944 bases) | Chain: index on 1960 base = (2016-base value) × 2.88 × 4.63 × 4.93 (inferred from the three published factors; not an official combined factor) | Compiled "since 1944"; annual 1960=100 values appear in old RBI Handbook editions (Table 40, rows seen from 1970-71) | RBI Handbook (older editions), Economic Survey archives | PDF | No |
| **Long annual table** (best single source found) | mixed bases, with notes | 2.88, 4.63 in the notes | CPI-IW **1993-94 to 2025-26** | RBI *Handbook of Statistics on Indian Economy*, Table 34 "Consumer Price Index – Annual Average", https://rbi.org.in/scripts/PublicationsView.aspx?id=23859 (dated 31 Jul 2026) | XLSX + PDF | No (RBI terms check pending, see `decisions.md` 2026-12-15) |
| **CPI-AL / CPI-RL** (current) | 2019=100, effective Jun 2025 (replaced 1986-87=100) | **9.69** (AL), **9.78** (RL), listed in RBI Bulletin Table 20 (Jul 2026) without stating direction. Inferred: 1986-87-base value = new × factor | Monthly from Jun 2025; "released on a monthly basis, with a lag of 20 days" | labourbureau.gov.in (press notes) | PDF | No current series |
| CPI-AL / CPI-RL (old) | 1986-87=100 (Nov 1995 – May 2025) | **5.89** to 1960-61=100 (CPI-AL; RBI HBS note) | 1995-96 to 2025 | Labour Bureau; RBI HBS | PDF / XLSX | CPI-AL 1995-96 to 2014-15 only |
| CPI-AL/RL via **MoSPI eSankhyiki API** (`CPIALRL`) | 2019, 1986-87 | n/a | **1999–2026**, monthly, 35 geographies | api.mospi.gov.in (see `docs/data-inventory.md`) | JSON API | covered by the MoSPI licence decision (2026-10-07) |

Bases and dates for 1982 (Oct 1988) and 2001 (Jan 2006) come from the Economic Survey and RBI notes. Check them against the Labour Bureau's own base-revision notes before publishing.

## CPI base-year check (MoSPI)

**The claim is true.** MoSPI/NSO moved CPI (Rural, Urban, Combined) from **2012=100 to 2024=100**.

- **First release:** "FIRST PRESS RELEASE OF CONSUMER PRICE INDEX ON BASE 2024=100", dated **12 February 2026** (embargoed to 4:00 PM), covering January 2026. Y-o-y inflation for Jan 2026 was 2.75% (provisional; rural 2.73%, urban 2.77%). Basket and weights come from HCES 2023-24 and COICOP-2018.
  - PDF: https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026212787501.pdf (saved as evidence)
  - PIB page: https://pib.gov.in/PressReleasePage.aspx?PRID=2243779 (returned 403 to automated fetch; not verified)
- **Official linking factors (general index only), new = old (2012=100) × LF:**

  | Sector | Linking factor |
  |---|---|
  | Rural | 0.5222 |
  | Urban | 0.5320 |
  | **Combined** | **0.5267** |

  Method (quoted): "The overlapping period here is 2025, during which both CPI 2012 and CPI 2024 indices are available. … LF = Avg I(y,new) / Avg I(y,old)" (geometric mean of the annual indices). "I(t,linked) = I(t,old) × LF".
- **Limits:** "Due to these differences, the two series can be directly linked only for general index level." No group-level linking.
- **Official back series:** All-India Rural/Urban/Combined general indices on base 2024=100 for **January 2013 to December 2024**, published 12 Feb 2026. New-series indices exist from January 2025. The eSankhyiki API offers CPI bases 2024, 2012 and 2010 (`docs/data-inventory.md`).
- **Release timing:** MoSPI CPI comes out on the 12th of each month at 4 PM (inferred from the press-release embargo and past practice).
- `docs/licences/mospi.md` needs no change. Charts and pages must name **base 2024=100** as current and show the Jan 2025 join with the back series.

## WPI (Office of the Economic Adviser)

- **Terms:** none could be read. The site's only policy link, "Disclaimer" (https://eaindustry.nic.in/disclaimer.asp), returns **HTTP 404**, and the Wayback captures (2025–Jul 2026) show only "ERROR !! PLEASE TRY AFTER SOME TIME". The footer says "Website Content Managed by Office of the Economic Adviser, DPIIT, MoCI, GoI" and has no copyright statement. eaindustry.nic.in has no licence. ⚠
- **Licensed routes (✅):**
  - **data.gov.in (GODL-India)**, published by the Office of the Economic Adviser: `239ac3d0-f08d-40d0-b03c-9b7a426a62d5` "Wholesale Price Index (Base Year 2011-12) till last month" (updated 2026-12-15), `07b59cc2-3489-4146-9700-c3acc817cf54` (2011-12, till last FY), the 2004-05 series, and historical series `87756c3d-…` 1953-54 to 1961-62 (1952-53=100), `52614cf2-…` 1962-63 to 1970-71 (1961-62=100), `5c58cba0-…` 1971-72 to 1981-82 (1970-71=100).
  - The **MoSPI eSankhyiki API** offers WPI on bases 2022-23, 2011-12, 2004-05 and 1993-94 (MoSPI licence decision).
- **Base change:** the new series on **base 2022-23** was released 15 Jun 2026. The official linking factor, 2011-12 → 2022-23, is **All Commodities 1.53** (Primary 1.71, Fuel & Power 1.65, Manufactured 1.44), computed as the "ratio of geometric means of the twelve-month indices of old and new series of WPI for the financial year 2024-25". Inferred direction: new = old ÷ 1.53. OEA "does not prescribe any specific methodology for linking". Source: https://eaindustry.nic.in/linking_factor2223.asp (saved as evidence). The 2022-23 series is not yet on data.gov.in.

## What this means for us

- ⚠ **CPI-IW from labourbureau.gov.in is not cleared.** The live terms require "due permission" for any reproduction. Credit and accuracy are additional conditions; they don't replace the permission. No commercial-use wording either way.
- **Action:** the owner sends a permission request to the Labour Bureau (draft below). Until it is granted, the calculator's default series should not use CPI-IW values taken from the Labour Bureau site.
- ✅ **Routes that avoid the Labour Bureau terms, available now:**
  1. **CPI Combined 2013 → today** from MoSPI: 2024=100 plus the official back series from Jan 2013, linking factor 0.5267. MoSPI licence decision applies.
  2. **CPI-AL/RL 1999 → today** via the MoSPI API (`CPIALRL`). This is Labour Bureau data redistributed by MoSPI. Credit both (inferred courtesy, not a stated requirement).
  3. **WPI 1953-54 → today** via data.gov.in (GODL) and the MoSPI API. This gives the longest licensed history, but it is a *wholesale* index and must be labelled as such, never as "inflation" without qualification.
  4. **CPI-IW 1993-94 → 2025-26** from the RBI Handbook, Table 34, depends on the pending RBI terms check. Pre-1993 annual values (RBI Handbook old editions, Economic Survey appendices) are PDF-only and also need that check.
- **On every chart:** draw a visible **join marker** at each series change (CPI-IW 1982→2001 at Jan 2006, 2001→2016 at Sep 2020; CPI 2012→2024 at Jan 2025; CPI-IW→CPI Combined wherever we splice; WPI 2011-12→2022-23). Never draw one unbroken line without the marker.
- **On every page:** name each series, its **base year**, the **linking factor** used and its source document, and say that linked values are derived by us ("linked by IndiaInCharts using the official linking factor"). Splicing CPI-IW onto CPI Combined is **our** methodology, not an official series. Say so plainly and store it as a methodology note.
- Store linking factors as data, with their source URL, not as constants in code. CPI-AL/RL factor direction (9.69 / 9.78) must be confirmed from the Labour Bureau base-revision note before use.
- No Labour Bureau, Ministry or State Emblem logos. Add "Not endorsed by the Labour Bureau".
- The hyperlinking clause ("prior permission … before hyperlinks are directed") is NIC boilerplate and is commonly ignored (inferred). Cover it in the same permission request.

### Permission-request email (draft, for the owner)

**To:** Labour Bureau, via the contact details on https://labourbureau.gov.in (Connect → Contact Us; webmaster `webmaster.lb@gov.in` is listed in the site footer)
**Subject:** Request for permission to reproduce CPI-IW and CPI-AL/RL index numbers (attributed, free public website)

> Dear Sir/Madam,
>
> I run IndiaInCharts (indiaincharts.com), a free public website that presents published Indian government statistics as charts, tables and short factual summaries. We plan an inflation calculator ("value of ₹100 in a given year today") that uses the all-India Consumer Price Index for Industrial Workers (general index, annual and monthly averages, all base years) and CPI for Agricultural and Rural Labourers.
>
> We request permission to reproduce these published index numbers and the official linking factors, and to link to your website. Each page will credit "Labour Bureau, Ministry of Labour & Employment" with the series name, base year and a link to the source, will state that values on older bases are linked using the official linking factors, and will state that the site is not endorsed by the Labour Bureau. We will not use the Bureau's or Ministry's name, logo or emblem in our branding, and will reproduce figures accurately and in a neutral context. The site is free to use and supported by display advertising.
>
> Kindly confirm whether this use is permitted, and any conditions you would like us to follow.
>
> Regards,
> {Owner name}, IndiaInCharts

## Credit line

> Source: Labour Bureau, Ministry of Labour & Employment — Consumer Price Index for Industrial Workers (base 2016=100), accessed {dd Mon yyyy}. {URL}. Visualised by IndiaInCharts. Not endorsed by the Labour Bureau.

Linked series (add to the credit line):

> Earlier years converted to base 2016=100 using the Labour Bureau's linking factors (2.88 for 2001=100; 4.63 for 1982=100; 4.93 for 1960=100). Linking by IndiaInCharts.

Use only after permission is granted. Until then, credit whichever route supplies the data (MoSPI, data.gov.in/GODL, or RBI), naming the Labour Bureau as the original compiler.
