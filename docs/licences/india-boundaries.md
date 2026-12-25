# Licence record — India state/UT boundaries (for the choropleth map)

| Field | Value |
|---|---|
| Source | **Survey of India (SoI), Online Maps Portal** — "Administrative Boundary Database For entire country Upto Distt. level with HQ", product code **OVSF/1M/7**, scale 1:1M, Shapefile, price ₹0. Product list: https://onlinemaps.surveyofindia.gov.in/Digital_Product_Show.aspx (Quick Access → Administrative Boundary Database). |
| Terms URL(s) | Portal terms (cart page): https://onlinemaps.surveyofindia.gov.in/addtocart.aspx · FAQs: https://onlinemaps.surveyofindia.gov.in/FAQs.aspx · Pricing: https://onlinemaps.surveyofindia.gov.in/PricingPolicy.aspx · DST Guidelines on Geospatial Data, 15 Feb 2021 (copy on the portal): https://onlinemaps.surveyofindia.gov.in/GeospatialGuidelines.aspx and https://dst.gov.in/sites/default/files/Final%20Approved%20Guidelines%20on%20Geospatial%20Data_0.pdf · SoI website copyright policy: https://surveyofindia.gov.in/pages/copyright-policy |
| Date checked | 2026-12-16 |
| Checked by | Claude Code (Phase 0). **Owner to confirm.** |
| Evidence | Page copies saved by `curl` on 2026-12-16, kept off the public repo (the terms carry conditions) in the git-ignored `data/raw/licence-evidence/2026-12-16/survey-of-india/` with a `SHA256SUMS` file. SHA-256: `addtocart.html` 55ab6afb3f6d624b35555d9d09da6a0b11d3bca6102ef2b0e1bd4381d2002bfa · `GeospatialGuidelines.html` ad048e55542a03005fe543857eff314cd908fb03372dfab6e21d070d3c8dc86e · `FAQs.html` 7754fd42d324381e7614a8951643e12ec68f54941e6101c560de2c37455539cd · `PricingPolicy.html` 366b52e3aba23ed1400d31656dd06b01f255da6873484da2f01467c47e6582ea · `AboutPortal.html` 5d0162a0231b400372427a2ae38366016059dc365dace97001e948dcd055cf0f · `Digital_Products` (Quick Access page) 09829edba636a23053df05c751a71fee33d795bd1fe71e8277f3c6f863e8fbe1 · SoI `copyright-policy` 5116499fb5054ae00ff910497e19b62b53b0a0d2ac1f1ee5b32689abe3137617. No screenshots yet. |
| Status | ⚠ **Usable with credit, with conditions.** Free. No login needed. **But the download step has a CAPTCHA** and a "Privacy Policy" tick box, so we did not download it. **The owner downloads it by hand.** Conditions: credit SoI; do not sell the data; do not share the downloaded data with foreign persons or entities; do not republish "the same charts" under another brand for commercial use. |
| Credit line | Map: `Boundaries: Survey of India (Administrative Boundary Database, 1:1M), simplified by IndiCharts.` Where space allows, add `Source: Survey of India, Government of India.` (the wording SoI's website copyright policy asks for). |

## What SoI offers (read 2026-12-16)

- The Pricing page lists four Administrative Boundary Database products, all Shapefile, all ₹0:
  OVSF/1M/6 (entire country up to taluk, with HQ), **OVSF/1M/7 (entire country up to district, with HQ)**, OVSF/1M/8 (one state up to taluk), OVSF/1M/9 (one state up to district).
- The About page says OVSF/1M/7 "includes administrative boundaries up to the district level (state boundary and district boundary) of the entire country."
- The product page says: "Administrative Boundary Database for entire country up to District level with HQ- Scale 1:1M –This dataset is a database of Administrative boundaries up to District level (having State Boundary and District Boundary) of entire country."
- The vector "Political Map of India" (OVSF/4M/13, 1:4M) costs ₹4,150. We do not need it.
- The vintage of the boundary database is not stated on the portal. We will know it after the download (see Open items).

**Access, as tested on 2026-12-16**

- FAQ 7, quoted: "Yes. A few datasets are available for direct download without registration or login for the convenience of users. These include: • Administrative Boundary Database • Political Maps of India (PDF) • State Maps (PDF) […] No registration or login is required for datasets available under Quick Access."
- FAQ 6, quoted: "Open Series Maps (PDF), Administrative Boundary, Village Boundary, and other free PDF maps are available free of cost to all users (Government as well as Private users)."
- Clicking Home → Quick Access → Administrative Boundary Database → Download opens `Product_NewSpecification.aspx`. That page shows a CAPTCHA image (`CaptchaImage.axd`) and the tick box "I have agree to the Privacy Policy of Survey of India." We stopped there. We do not solve or bypass CAPTCHAs.
- The portal's Privacy Policy link (`PrivacyPolicy.aspx`) redirects to an error page. We could not read the policy.
- Registered accounts need a mobile number, email, an ID card upload and SoI approval (StepsForRegistration.aspx). Not needed for Quick Access.

## Terms (quoted)

**1. Online Maps Portal, cart page "Terms and Conditions"** (https://onlinemaps.surveyofindia.gov.in/addtocart.aspx, read 2026-12-16). Two blocks appear.

Block A:
> "I agree to comply with the Geospatial Data Guidelines (15 Feb 2021) and the National Geospatial Policy (NGP) 2022. I agree not to share my Survey of India user ID or password and accept responsibility for any misuse. I agree not to share the downloaded data with any foreign individual or foreign entity, except as permitted under applicable laws. I understand that the data is provided on an "as-is" basis and only as listed on the portal. I agree to download the data within the validity period specified in the download link. I acknowledge that the Survey of India shall not be liable for any loss or damage arising from use of the data. I agree to provide due attribution to the Survey of India and understand that access may be suspended or terminated for policy violations."

Block B:
> "I will abide by the Geospatial Data Guidelines issued by the Government of India on 15 February 2021. Data will be provided as available in the product catalog. After making the payment, I will download the product within the time period specified in the link. I agree that no refund will be provided once the data is downloaded by me. I confirm that I will not sell the downloaded product to any individual or agency. I agree that I will not republish the same charts under any different brand name for commercial use."

Note: Block B is written for paid products ("After making the payment"). Whether the Quick Access download shows these blocks is unknown, because the CAPTCHA page only shows the Privacy Policy tick box. We treat both blocks as applying (inferred, cautious reading).

**2. DST "Guidelines for acquiring and producing Geospatial Data and Geospatial Data Services including Maps", 15 Feb 2021** (portal copy: https://onlinemaps.surveyofindia.gov.in/GeospatialGuidelines.aspx; read 2026-12-16)

Clause 4 (ii)(1):
> "Save as specifically provided for under these guidelines, there shall be no requirement for prior approval, security clearance, license or any other restrictions on the collection, generation, preparation, dissemination, storage, publication, updating and/or digitization of Geospatial Data and Maps within the territory of India. Individuals, companies, organizations, and Government agencies, shall be free to process the acquired Geospatial Data, build applications and develop solutions in relation to such data and use such data products, applications, solutions, etc by way of selling, distributing, sharing, swapping, disseminating, publishing, deprecating and destructing. Self-certification will be used to convey adherence to these guidelines."

Clause 4 (xi):
> "All Geospatial Data produced using public funds, except the classified geospatial data collected by security/law enforcement agencies, shall be made easily accessible for scientific, economic and developmental purposes to all Indian Entities and without any restrictions on their use. Such access shall be given free of any charges to Government agencies and at fair and transparent pricing to others."

Clause 4 (xiii) — the key clause for us:
> "For political Maps of India of any scale including national, state and other boundaries, SoI published maps or SoI digital boundary data are the standard to be used, which shall be made easily downloadable for free and their digital display and printing shall be permissible. Others may publish such maps that adhere to these standards."

**3. National Geospatial Policy 2022** (notified after Cabinet approval on 16 Dec 2022). We did not read the gazette text itself; the MEA copy returned 404. A reproduction (https://mycoordinates.org/national-geospatial-policy-2022/) says SoI topographic data and other publicly funded geospatial data "would be treated as common good", and that SoI maintains "Functional Areas (Administrative Boundaries) and Geographical Names (Toponymy)". It has no licence or attribution clause that we found.

**4. Survey of India website copyright policy** (https://surveyofindia.gov.in/pages/copyright-policy, read 2026-12-16):
> "Material featured on the Survey of India website is prohibited for reproduction in whole or part without written permission of Survey of India in any format or media. Further any reproduced material must not be used in a misleading or derogatory manner. Wherever the material is published or shared, the source must be clearly and prominently acknowledged as: "Source: Survey of India, Government of India." ; however it must be ensured that in these cases the material is reproduced accurately."

This policy covers material on surveyofindia.gov.in. The portal data has its own terms (item 1), and clause 4 (xiii) of the Guidelines says SoI boundary data may be displayed and printed. We read the website policy as not covering portal downloads (inferred). It does give the credit wording SoI prefers.

**What the terms do not say**

- Nothing forbids ad-supported publication. The only commercial clause is "not republish the same charts under any different brand name for commercial use." Our maps are new charts (our data shading on simplified boundaries), credited to SoI, so we read this as allowed (inferred).
- No licence name (no GODL, no CC). No fixed attribution wording beyond "due attribution to the Survey of India".
- "Not share the downloaded data with any foreign individual or foreign entity": an inline SVG on a public website is a map, which clause 4 (xiii) allows to be displayed. Publishing the downloaded shapefile itself, or a full-detail GeoJSON of it, in our **public** GitHub repo or as a public download is a different matter. We should not do that (inferred, cautious reading).

## Candidates compared

| # | Candidate | What is downloadable | Current units (J&K and Ladakh split 2019; DNH & DD merged 2020)? | Login / payment / CAPTCHA | Terms (short) | Officially sourced? | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **SoI Online Maps Portal, OVSF/1M/7** — https://onlinemaps.surveyofindia.gov.in/ (Quick Access) | Shapefile, state + district boundaries with HQs, whole country, 1:1M | Not stated on the portal. Expected yes (SoI published the new political map after the 2019 change) (inferred) | No login, free, **CAPTCHA + privacy tick box** | Credit SoI; no sale; no sharing with foreign entities; no rebranding "same charts" for commercial use; Guidelines 4 (xiii) allow display and printing | **Yes — the standard named by the Guidelines** | **Recommended. Owner downloads by hand.** |
| 2 | SoI OVSF/1M/9 (one state up to district) and OVSF/1M/6/8 (taluk level) | Shapefile per state, or taluk level | Same as 1 | Same as 1 | Same as 1 | Yes | Not needed: country file covers all states. Taluk level only if we do sub-district maps. |
| 3 | SoI vector Political Map of India, OVSF/4M/13 | Shapefile, 1:4M | Expected yes (inferred) | **Paid ₹4,150**, login | As 1 | Yes | Not needed. |
| 4 | Old SoI download app, https://indiamaps.gov.in/soiapp/ (2018) | Was: India boundary + state boundary shapefiles | — | Site did not respond on 2026-12-16 | 2018 wording, as quoted second-hand by DataMeet: "Free use of data for Consultative, Research and Education purposes" | Yes | Gone. See 5 for the copy. |
| 5 | DataMeet copy of the 2018 SoI files — https://github.com/datameet/maps/tree/master/Survey-of-India-Index-Maps (`StateBoundary/`, `IndiaBoundary/`), added 2018-10-25 | Shapefile, Web Mercator; `StateBoundary.dbf` has 37 rows, field `state` | **No.** One "JAMMU & KASHMIR"; "DADAR & NAGAR HAVELI" and "DAMAN & DIU" separate; "PUDUCHERRY" twice; no Ladakh | No | Repo README: "Unless explicitly stated, all datasets in this repository is shared under CC BY 4.0 license." The 2018 SoI wording above limited use to "Consultative, Research and Education purposes". | Yes (2018 SoI file, via DataMeet) | Out of date, and the 2018 SoI wording did not cover our use. Not usable. |
| 6 | DataMeet `States/Admin2.shp` — https://github.com/datameet/maps/tree/master/States | Shapefile, 36 features, field `ST_NM` | **Yes** (36 units incl. Ladakh and "Dadra and Nagar Haveli and Daman and Diu") | No | Project page (https://projects.datameet.org/maps/states/): "Creative Commons Attribution 2.5 India license"; repo README says CC BY 4.0 (conflict) | **No.** Project page: "Scraped from ECI's Poling Station Locations Website." Commit of 2021-08-24: "Updated Ladhak & J&K boundry as per latest SOI Map" — hand edits, not an SoI file | Fallback only for cross-checks. Not acceptable as the source. |
| 7 | DataMeet `Country/india-composite.geojson` | Single India outline | n/a | No | CC0 | **No.** Built from US State Dept LSIB, a Pakistan dataset (Alhasan) and Natural Earth | Not acceptable (generic world sources). |
| 8 | DataMeet `Country/india-soi.geojson` | Single India outline, dissolved | n/a | No | "CC-by-sa 2.5 / ODbL" | Partly: dissolved from Census 2011 districts / SoI files in DataMeet | Outline only; share-alike. Not needed. |
| 9 | ramSeraph `indian_admin_boundaries`, release `states` — https://github.com/ramSeraph/indian_admin_boundaries/releases/tag/states | `SOI_States.geojsonl.7z` (9.1 MB, 2023-12-11), `LGD_States` (from Bharat Maps), `bhuvan_states` (from Bhuvan Panchayat) | Not checked | No | Mirror says "CC0 1.0 but attribute datameet and the original government source where possible". A mirror cannot relicense SoI data (inferred) | SOI_States says its source is the SoI portal | Third-party copy of the CAPTCHA-gated file. Use only to cross-check our own download; not as our source. |
| 10 | AnujTiwari, "India-State-and-Country-Shapefile-Updated-Jan-2020" (GitHub) | Shapefiles, India + states | README says updated for 2019 and 2020 changes | No | **No licence.** "Please feel free to use it for your personal purposes." | Claims "as per survey of India records"; no proof | Not usable (no licence). |
| 11 | Bhuvan / NRSC — https://bhuvan.nrsc.gov.in/ | Map viewer and WMS layers; no state boundary file download found | Not checked | Downloads need a Bhuvan login (inferred) | Per OSM wiki summary: data and services "shall remain exclusive property of NRSC, ISRO"; EO data has a "single user license" | Boundaries in some Bhuvan apps come from other bodies (e.g. a Jadavpur University credit) | Not suitable. |
| 12 | Bharat Maps (NIC) / LGD geometry — https://bharatmaps.gov.in/ ; ArcGIS service `mapservice.gov.in/.../Admin_Boundary_GramPanchayat/MapServer` | Map viewer; REST service | Not checked | Service did not respond on 2026-12-16; viewer is a JavaScript app | No terms found | Base data said to come from SoI and others | Not suitable: no stated terms, no file download. LGD itself publishes codes, not geometry. |
| 13 | data.gov.in (GODL) | No state boundary file found | — | — | — | — | Our catalogue snapshot (3,000 API resources, 2026-12-14) has none; web search found only a "boundaries state capitals" page pointing to a viewer. |
| 14 | Census of India digital maps | 2011 boundaries | **No** (2011 boundaries predate 2019/2020 changes) | Census map products are sold (inferred, not checked) | Not checked | Yes | Out of date for 36 units. |
| 15 | NDAP (NITI Aayog) | Maps inside the app; no boundary download found | — | — | Not checked | — | Not checked in detail (inferred: not a boundary source). |

## Recommendation

**Use the Survey of India Administrative Boundary Database for the entire country up to district level (OVSF/1M/7).**

Why:
- It is the official source. Clause 4 (xiii) of the 2021 Guidelines names SoI digital boundary data as "the standard to be used" for political maps, and says their "digital display and printing shall be permissible. Others may publish such maps that adhere to these standards."
- It is free and needs no account (FAQ 7).
- One file gives both state and district boundaries, so the district maps later come from the same source.
- The terms ask only for credit, plus limits we can meet: we do not sell the data, we do not hand the data file to anyone, and our maps are our own charts with SoI credited.

How to get it:
- The download page has a CAPTCHA, so the **owner downloads it by hand**: onlinemaps.surveyofindia.gov.in → Quick Access → Administrative Boundary Database → OVSF/1M/7 → Download → tick the box, type the CAPTCHA.
- Save it as an owner upload: `/pipeline/manual/survey-of-india/` with a `.meta.yml` note (source URL, publisher, product code, download date, licence reference = this file). Keep the zip out of git (the manual-upload rule in `.gitignore` already does this for data files). Record its SHA-256.

Caveats:
- **Do not publish the raw data.** Do not commit the shapefile, or a full-detail GeoJSON made from it, to the public repo, and do not offer it as a download. Ship only the simplified SVG paths in our pages. This keeps us inside "not share the downloaded data with any foreign individual or foreign entity" and "not sell" (inferred, cautious reading).
- **Keep the whole territory.** Simplification must not change India's external boundary. Check after simplifying that the outline still includes all of Jammu & Kashmir and Ladakh (including the areas under Pakistan's and China's occupation) and all of Arunachal Pradesh. The planned rule "rings under 2 px² dropped" (`docs/design-system.md`) could delete Lakshadweep and some Andaman & Nicobar islands. Never drop a unit's last ring; keep island groups as small shapes or the planned dot markers.
- **Vintage is unknown** until the file is opened. It must have 36 units with Ladakh separate and Dadra and Nagar Haveli and Daman and Diu merged. If it does not, stop and tell the owner; do not edit the boundaries by hand.
- SoI's Privacy Policy page (the tick box) could not be read; it redirects to an error page.
- The terms name no licence. Our CC BY 4.0 label covers our presentation only; the boundary credit must stay with SoI on every map, share image and embed.

## Interim file used for the prototype map (2026-12-16)

The owner could not get the ZIP from the SoI portal on 16 Dec 2026: OVSF/1M/7 was not offered, and the Download button for OVSF/1M/6 returned the product page itself (saved as `Product_NewSpecification.aspx`, an HTML page with no data; checked: no ZIP inside). NIC Bharat Maps (`mapservice.gov.in`) did not respond.

The prototype therefore uses **a third-party mirror of the SoI state file**:

| Field | Value |
|---|---|
| File | `SOI_States.geojsonl.7z` from https://github.com/ramSeraph/indian_admin_boundaries/releases/tag/states (release asset dated 2023-12-11; release notes give the source as "Survey Of India - https://onlinemaps.surveyofindia.gov.in/Digital_Product_Show.aspx") |
| Kept at | `data/raw/boundaries/2026-12-16/ramseraph-soi/` (git-ignored), with the mirror's `DATA_LICENSE.md` |
| SHA-256 | archive `210bbb0d95d7e1b2a7ecd358d855c184521ef8f3cb2cdc566420b6384060f5ce`; extracted `SOI_States.geojsonl` `4de6e915a208e8dd04691737dc9095792298f18f37af9780d56adc67e9a0f93b` |
| What we checked | 40 features: the 36 states and UTs plus 4 small areas named "DISPUTED (…)" (inter-state boundary disputes). Ladakh separate (LGD 37); Dadra & Nagar Haveli and Daman & Diu merged (LGD 38). Every unit carries its LGD code. Names carry SoI's diacritics ("MAHĀRĀSHTRA"). Extent 68.18–97.41° E, 6.75–37.09° N, i.e. the whole of India as per the Government of India, including the northern limit beyond 37° N. Areas computed from the file: Ladakh about 1,70,000 km², J&K about 55,000 km², Maharashtra 3,08,700 km² (official 3,07,713), consistent with the official figure that includes Aksai Chin and Gilgit-Baltistan. |
| What we could not check | That the mirror is byte-for-byte what SoI served, and the SoI release date (the file is at least 3 years old; no state boundary has changed since the 2020 DNH&DD merger, inferred). |
| Licence | The mirror says "CC0 1.0 but attribute datameet and the original government source". A mirror cannot relicense SoI data, so **SoI's terms still apply**: credit SoI, do not sell or share the data file, publish maps only. We credit "Survey of India" on every map. |
| Status | ✅ **Approved for the live site by the owner on 2026-12-16** (`decisions.md`). If the official ZIP becomes downloadable, replace the mirror and compare the two (same 40 units and LGD codes, boundaries within simplification tolerance). |

## Open items

1. **Owner:** download OVSF/1M/7 by hand (CAPTCHA) and drop it in `/pipeline/manual/survey-of-india/`. Take a screenshot of the download page and of the cart "Terms and Conditions".
2. **After download:** record SHA-256, file list, projection, feature count and unit names; confirm 36 units and the current UTs; compare with ramSeraph's `SOI_States` copy as a cross-check only.
3. ~~Evidence~~ Done 2026-12-16: copies in `data/raw/licence-evidence/2026-12-16/survey-of-india/` (git-ignored) with `SHA256SUMS`.
4. **Owner to confirm** the cautious reading of "not share the downloaded data with any foreign individual or foreign entity": publish maps (SVG) only, never the data file.
5. Read the gazette text of the National Geospatial Policy 2022 (DST copy) for any boundary or attribution clause; the copy we tried (MEA) returned 404.
6. Optional: ask SoI (mtr[dot]soi[at]gov[dot]in) to confirm that a free, ad-supported website may show simplified state maps derived from OVSF/1M/7 with credit. The owner treats credit-only terms as enough, so this is not blocking.
7. Self-certification: clause 4 (ii)(1) says "Self-certification will be used to convey adherence to these guidelines." Check whether a publisher of maps (not a data producer) needs to file one on geospatial.dst.gov.in (inferred: not needed for display of SoI boundaries).

## Committed outlines (owner decision 2026-12-22)

`data/geo/india-states.json` is committed: 32,536 bytes of projected, simplified SVG paths (600 × 689 units), made by `pipeline/geo/india_map.py` from the Survey of India state boundaries. It holds the same outlines that every page shows as an inline map, at screen detail. The Guidelines (15 Feb 2021, clause 4 (xiii)) allow SoI boundaries to be displayed digitally. The downloaded shapefile, the ramSeraph mirror copy and any full-detail GeoJSON stay out of git and are never offered for download.

Processing at build time (2026-12-23): vertices rounded to whole units of the 600-wide display grid at build time; on-screen movement ≤0.38 px; source file unchanged. (Half a unit per axis at the largest map width, 460 px. `round_path` in `pipeline/src/indicharts_pipeline/pages/geo_map.py` rounds absolute coordinates, so shared borders stay identical, and keeps any ring that would collapse at whole units at its 0.1 precision.)
