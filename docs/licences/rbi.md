# Licence record — Reserve Bank of India (Handbook of Statistics on Indian States; State Finances)

| Field | Value |
|---|---|
| Terms URL(s) | https://rbi.org.in/Scripts/Disclaimer.aspx ("Disclaimer and Website Policies": Copyright Policy and Hyper Linking Policy) · DBIE disclaimer at https://data.rbi.org.in/DBIE/#/dbie/disclaimer (**could not be read**, see below) |
| Date checked | 2026-12-15 |
| Checked by | Claude Code (Phase 0). **Owner to confirm.** |
| Evidence | `evidence/2026-12-15/rbi-disclaimer.html` (checksum in `SHA256SUMS`; the footer "Website last updated date: Dec 15, 2026" is a site-wide date, not the date of the terms). Reproduction and linking wording checked against it word for word on 2026-12-16. **Still needed:** a browser screenshot of the DBIE disclaimer (https://data.rbi.org.in/DBIE/#/dbie/disclaimer), which could not be fetched as text. |
| Status | ⚠ **Reuse allowed "accurately and without modification" with acknowledgement of the RBI.** The terms say nothing about commercial use. Deep links to rbi.org.in need RBI's permission. The state-accounts figures are NSO/MoSPI data that the RBI republishes. |

## Terms (quoted)

From https://rbi.org.in/Scripts/Disclaimer.aspx, checked 2026-12-15:

**Copyright Policy**
> "The Reserve Bank of India (RBI) website (https://www.rbi.org.in) contains information, data, reports, and other content (collectively referred to as "material") protected by copyright, trademark, and other intellectual property laws. The material featured on this website may be reproduced accurately and without modification, subject to appropriate acknowledgement of the RBI as the source. However, the permission to reproduce this material does not extend to any material which is identified as being copyright of a third party. Authorisation to reproduce such material must be obtained from the respective copyright holder. Reproduction of material from this website shall not be construed as endorsement, sponsorship, affiliation or approval by RBI. The RBI reserves the right to disable unauthorized links or frames, modify or restrict access to the website at any time and pursue appropriate legal action for copyright violations under applicable Indian laws."

**Hyper Linking Policy: links to this Web Site from other web sites**
> "Except as set forth below, caching and links to, and the framing of this Web Site or any of the contents are prohibited."
>
> "Linking to the Home Page - You may link to the Home Page of this Web Site, https://www.rbi.org.in upon notifying RBI in writing."
>
> "For hyper-Linking to an internal page of this Web Site (not being the Home Page) the user must make a specific request for, and secure permission from RBI prior to hyper-linking to, or framing, this Web Site or any of the contents, or engaging in similar activities. RBI reserves the right to impose conditions when permitting any hyper-linking to, or framing of this Web Site or any of the contents."
>
> "Linking to, or framing of this Web Site or any of the contents constitute acceptance of these Terms & Conditions of Use. […]"

**Accuracy and liability**
> "Every effort has been made to ensure the figures are correct. In case of doubt, however please check the print versions."
>
> "[…] the RBI accepts no responsibility for the accuracy or completeness of any material contained on this site and recommends that visitors exercise their own care and judgment with respect to its use."
>
> "The contents of this Web Site are provided on an "as is" basis without warranties of any kind."

**Points the terms do not cover**
- **Commercial use:** the page neither permits nor forbids it.
- **Logos:** there is no specific clause on the RBI logo or emblem. The material is said to be protected by "trademark" law, and the hyperlinking policy disclaims association with others' "trade or service marks, logos, insignia". We treat the logo as not covered by the reproduction permission (inferred).

**DBIE (data.rbi.org.in)**
- The portal is a JavaScript app. Its disclaimer text comes from a session-authenticated API (`dbie_getDisclaimer`), so neither a plain fetch nor WebFetch could read it. The old portal's disclaimer (`dbieold.rbi.org.in/DBIE/doc/disclaimer.html`) did not respond (connection failed).
- A search-engine summary of that old page says reproduction was "permitted provided the source is acknowledged". This is unverified and was not quoted from the page.
- **Owner action:** open https://data.rbi.org.in/DBIE/#/dbie/disclaimer in a normal browser and save a screenshot to `evidence/2026-12-15/`.

**Access blocks met (not bypassed)**
- `rbidocs.rbi.org.in` (the Handbook and State Finances PDFs and XLSX files) returned a bot-protection challenge to curl and a CAPTCHA ("What code is in the image?") to WebFetch.
- `website.rbi.org.in` document links redirect to the home page.
- The HTML table pages on `rbi.org.in/Scripts/PublicationsView.aspx?id=…` were readable.

## Datasets covered

| Publication | Edition / release date | URL | Tables we'd use | Years | Format | Assam / Haryana coverage | Underlying source and base year |
|---|---|---|---|---|---|---|---|
| **Handbook of Statistics on Indian States** (HSIS), RBI DEPR | **2025-26, 11th edition, released 30 Nov 2026** (press release 2026-2027/1593). The previous edition, 2024-25 (10th), came out on 11 Dec 2025. | Listing: https://www.rbi.org.in/Scripts/AnnualPublications.aspx?head=Handbook%20of%20Statistics%20on%20Indian%20States · Press release: https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=64075 | **T19** Per capita NSDP (current) · **T20** Per capita NSDP (constant) · **T21** GSDP (current) · **T22** GSDP (constant). Also T23–T24 NSDP and T25–T26 GSVA. | **Not verified:** the table PDFs are behind a CAPTCHA. The 10th-edition foreword says the 2004-05-base SDP tables "have also been discontinued", so the tables carry the **2011-12 series only** (inferred for the 11th edition as well). | **PDF only** on the publication page, one per table plus the full volume (~2.7 MB). The listing says: "To obtain the tables in time series, please access the Database on Indian Economy" (DBIE gives XLSX/CSV downloads, inferred). | **Not verified for HSIS.** It probably matches the HBSIE row below (inferred): Assam and Haryana run to **2024-25**, using MoSPI's 1 Aug 2025 vintage, and 2025-26 is blank. | NSO/MoSPI. A search snippet for the 2024-25 edition's Table 22 reads "Source: National Statistical Office, Ministry of Statistics and Programme Implementation, Government of India" (not seen on the page itself). Base 2011-12. |
| **Handbook of Statistics on the Indian Economy** (HBSIE), RBI. This is the fallback: it has the same state series, in HTML/XLSX that we can read. | 2025-26 edition; state tables dated **31 Jul 2026** | T5: https://rbi.org.in/scripts/PublicationsView.aspx?id=23830 · T6: …?id=23831 · T9: …?id=23834 · T10: …?id=23835 | **T5** NSDP (current) · **T6** NSDP (constant) · **T9** Per capita NSDP (current) · **T10** Per capita NSDP (constant). **No GSDP table.** | NSDP: separate blocks for bases 1993-94, 1999-2000, 2004-05 and **2011-12 (2011-12 to 2025-26)**. Per capita NSDP: bases 1999-2000, 2004-05 and 2011-12. | HTML page + XLSX + PDF. The XLSX/PDF files sit on rbidocs, which is CAPTCHA-blocked for automated fetches. | **Verified: Assam and Haryana run to 2024-25; 2025-26 is "-"/".".** For 2024-25: NSDP current is Assam ₹5,76,920 cr and Haryana ₹10,87,269 cr. Per capita NSDP current is Assam ₹1,59,185 and Haryana ₹3,53,182. Note 4 on T6/T9/T10 (quoted in the next row) explains the vintage. | "Source : National Statistics Office (NSO)." "Data prior to base year: 2011-12 relate to NSDP at factor cost." |
| HBSIE note 4, quoted for reuse | — | as above | — | — | — | > "As the data for Assam, Haryana and Nagaland is not available in the data released as on April 15, 2026 by MoSPI, these data has been taken as on August 01, 2025." | **So Assam and Haryana are an older MoSPI vintage than the other states.** |
| **State Finances: A Study of Budgets** | **"State Finances: A Study of Budgets of 2025-26", released 23 Jan 2026.** The 2026-27 edition was not yet out on 15 Dec 2026. | Listing: https://www.rbi.org.in/Scripts/AnnualPublications.aspx?head=State%20Finances%20:%20A%20Study%20of%20Budgets · Data note: https://rbi.org.in/scripts/PublicationsView.aspx?id=23696 · Statement 20: https://rbi.org.in/scripts/PublicationsView.aspx?id=23729 | Debt pages: **Statement 19** (Total outstanding liabilities), **Statement 20** (Liabilities as % of GSDP), **Statement 1** (Major fiscal indicators). Appendix Tables 11–12 (composition of liabilities). | Statement 20 runs end-March 2008 to 2026 (2025 RE, 2026 BE). | HTML + XLSX + PDF per statement | Every state/UT with a legislature, Assam (row 3) and Haryana (row 8) included. | Budget documents of 31 states/UTs, CAG, CGA and RBI records. **It has no GSDP level table.** GSDP is used only as a denominator. The data note says GSDP is "sourced from the National Statistics Office (NSO)", "supplemented by information received from the respective State governments and GSDP estimates used in the budget documents", and that "Wherever GSDP data are not available or not consistent with NSO's data, the data are estimated based on the previous three years' annual average growth rate or the growth rate projected by States." It also says "GSDP data for current publication is sourced from the data released by NSO in March 2025." **The budget-year GSDP is therefore partly the RBI's own or the states' projection.** Base 2011-12; data before 2011-12 is on the 2004-05 base. |

**Mirrors on data.gov.in (GODL-India):**
- I found no RBI-published HSIS, HBSIE or State Finances dataset on data.gov.in.
- Our 3,000-record catalogue sample (`data/raw/data-gov-in/catalogue/2026-12-14/`) has no "Reserve Bank of India" publisher. A web search found none either.
- RBI figures do appear there, but only inside **Rajya Sabha / Lok Sabha Q&A tables** (e.g. "RBI Foreign Exchange Market Interventions"). These are GODL, but they are one-off extracts, not the state series.
- The same state accounts exist on data.gov.in as **MoSPI** and **state DES** datasets (e.g. "GSDP at Constant Prices for States and UTs from 2011-12 to 2021-22", MoSPI; Gujarat DES series). **For Assam and Haryana, check the catalogue for DES Assam or DES Haryana series under GODL before relying on the RBI** (not yet done).

## What this means for us

- ✅ **Allowed:** reproducing the RBI table values in our tables, charts and CSVs, with the RBI acknowledged as the source. The terms neither permit nor forbid commercial use. As with PPAC, we read "no restriction" as permitted (inferred). **The owner should confirm this reading.**
- ⚠ **"Accurately and without modification"** is a condition of the licence. Values must match the RBI table exactly, with the same units, years and base, and no rounding that changes them.
  - Ranks, growth rates, "% of national average" and similar figures are **our own derived analysis**. Label them as computed by IndiaInCharts, never as RBI figures.
  - The number-match test covers this.
- ⚠ **Mostly third-party data:** the state-accounts series are NSO/MoSPI figures ("Source : National Statistics Office (NSO)"). Credit NSO/MoSPI as the original producer and the RBI as the publication we took them from.
  - MoSPI reuse is already covered by the owner decision of 2026-10-07 (`mospi.md`).
  - Where an RBI table credits another body (e.g. state DES, CAG, CGA), treat that body as the third-party rights holder.
- ⚠ **Linking:** the RBI's terms forbid deep links to rbi.org.in without its permission, and a home-page link needs written notice.
  - **Until the owner decides:** print the source URL as plain text in credits and CSV metadata. Hyperlink only https://www.rbi.org.in, and only after notifying the RBI in writing.
  - The other option is to email the RBI asking permission to deep-link to the publication pages (DEPR: deprremd@rbi.org.in; DBIE: dbie@rbi.org.in). The owner sends it.
- ⚠ **"Caching … prohibited"** refers to links and framing of the RBI site. Our raw snapshots stay private in `data/raw/` and are never served (inferred to be fine).
  - Never re-host RBI PDF/XLSX files or iframe RBI pages.
- **Keep RBI-sourced values apart from MoSPI ones.**
  - Store them as their own `release` with `source = RBI` and the vintage noted ("MoSPI data as on 01 Aug 2025, via RBI HBSIE 31 Jul 2026").
  - Show a visible label on any page or row that uses them, e.g. "Assam, Haryana: older MoSPI release (Aug 2025), via RBI".
- **Never splice series of different base years or vintages without a label.**
  - Do not join the 2004-05 and 2011-12 bases into one trend line.
  - Do not rank Assam/Haryana (Aug 2025 vintage) against states on the Apr 2026 vintage without a note.
  - Rank on one common year (2024-25 at present) and mark the mixed vintages.
- **State Finances GSDP** is a denominator that blends NSO data with state and RBI estimates. Never present it as a GSDP level or growth figure. Use only the ratios the RBI publishes (e.g. liabilities as % of GSDP), labelled RE/BE where they apply.
- **No RBI logo, emblem or name in our branding.** Add "Not endorsed by the RBI" to every credit, as the terms require ("shall not be construed as endorsement, sponsorship, affiliation or approval by RBI").
- **Accuracy:** the RBI disclaims accuracy and points to the print versions. Validation must reconcile RBI values against MoSPI for the overlapping states and years, and flag differences.
- **Open items before ingesting:**
  1. Screenshot the DBIE disclaimer.
  2. ~~The owner downloads HSIS 2025-26 Tables 19–22 by hand into `pipeline/manual/rbi/`~~ **Done 2026-12-16** (full 456-page volume; see `pipeline/manual/rbi/RBI Handbook 25-26.pdf.meta.yml`). Confirmed:
     - Tables 19–22 are base 2011-12 only and cite "National Statistics Office, MoSPI" as the source. GSDP is in ₹ lakh.
     - Assam and Haryana run from 2011-12 to 2024-25; 2025-26 is "-".
     - All 435 state-year GSDP values (current prices) shared with our MoSPI snapshot match exactly.
     - The HSIS does not state the vintage of the Assam/Haryana figures. HBSIE says "as on August 01, 2025", so treat them as an older MoSPI vintage and say so on the page.
  3. Decide on the deep-link request.
  4. Check data.gov.in for DES Assam/Haryana series under GODL.

## Credit line

Handbook of Statistics on Indian States (state accounts):
> Source: National Statistics Office (MoSPI), as published in Reserve Bank of India — Handbook of Statistics on Indian States {edition}, Table {n}, accessed {dd Mon yyyy}. {URL as plain text}. Visualised by IndiaInCharts. Not endorsed by the RBI.

Handbook of Statistics on the Indian Economy (fallback):
> Source: National Statistics Office (MoSPI), as published in Reserve Bank of India — Handbook of Statistics on the Indian Economy {edition}, Table {n} (dated {dd Mon yyyy}), accessed {dd Mon yyyy}. {URL as plain text}. Visualised by IndiaInCharts. Not endorsed by the RBI.

Add for Assam/Haryana rows:
> MoSPI data as on 01 Aug 2025 (not in MoSPI's 15 Apr 2026 release), per RBI note.

State Finances:
> Source: Reserve Bank of India — State Finances: A Study of Budgets of {year}, Statement {n}, accessed {dd Mon yyyy}. {URL as plain text}. RE = revised estimates, BE = budget estimates. Visualised by IndiaInCharts. Not endorsed by the RBI.
