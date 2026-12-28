# Decisions log

Newest first. Each entry: date, decision, reason, status. Owner approval required for anything marked **pending**.

---

## 2026-10-10 — Data storage: start without R2? (decided 2026-12-17: yes, see below)

**Proposal:** Phase 1 runs without R2. Processed data (small, e.g. state GDP = 1,740 rows ≈ 100 KB) lives in the repo as compressed CSV/Parquet; raw snapshots are attached to dated GitHub Releases (free, public like the data itself); infographics and CSV downloads ship inside the Pages build. Move images/CSVs to R2 behind Cloudflare cache when the deploy approaches the file limit (see hosting decision, 2026-10-07).

**Reason:** zero cost, no payment card, no usage limits to watch at our current size. R2 free tier estimates (if used): pipeline writes ≈ 1–10k/month of 1M; storage ≈ 3 GB in year one of 10 GB; visitor reads are the only real risk and are avoided by serving R2 through Cloudflare's cache on our own domain.

**Alternative:** set up R2 from the start, as CLAUDE.md §4 currently assumes.

**Immediate need either way:** raw snapshots exist only on the owner's Mac (`data/raw/`, git-ignored). Give them a backed-up home.

**Status:** pending owner. If accepted, update CLAUDE.md §4 (Storage, Infographics) to match.

## 2026-10-10 — Visuals: interactive charts and videos (proposed)

**Proposal:**
- Single-metric pages: static SVG charts built at build time (fast, crawlable), plus at most one small interactive chart.
- Ranking/topic pages (e.g. "State-wise GDP of India"): showcase interactive charts ported from the owner's Claude dashboard "India state GDP" (bar race, heatmap, income-vs-growth scatter, indexed trend). d3 modules only (~25 KB), lazy-loaded on scroll, with a static fallback in the HTML.
- Phase 2: Remotion videos (bar race first) for YouTube Shorts / Reels / LinkedIn / X, rendered on GitHub Actions (not Remotion Lambda), posted natively; only thumbnails on the site.

**Cost:** ₹0. Remotion is free for individuals and companies up to 3 people (paid from 4+; licence changes expected in Remotion 5.0 — re-check then). Real costs are build time (~2–3 days per chart set or video style) and owner review per video.

**Status:** proposed — owner to confirm.

## 2026-10-10 — Prototype page template "GDP of {state}" (under review)

**What:** `site/prototype/build_gsdp_page.py` generates the single-metric page for any state from MoSPI NAS state data, following §6.2 (direct answer, metric cards, infographic, SVG trend + ranking charts, sortable table, computed summary with number-match check, source & method, related questions, JSON-LD, reserved ad slots, light/dark + toggle). Published for review as a private artifact: https://claude.ai/artifact/UVyyL1s643NpJhCAsF9rQF

**Open question:** desktop side space — option 1 (right sidebar: "On this page" menu, sticky 300×600 ad, related links) recommended; alternatives: wider charts, both, or leave narrow.

**Status:** pending owner feedback.

## 2026-10-09 — First cluster: state economy (superseded 2026-12-17: wave 1 approved, see below)

**Proposal:** ~80 pages — 36 × "GDP of {state}", 36 × "per capita income of {state}", ~5 rankings (richest state, state-wise GDP, highest/lowest per-capita income, state-wise per-capita income), ~4 comparisons with demand — plus the inflation calculator tool.

**Reason:** strongest demand that is both data-ready and licensed (5K–50K searches/month per big state; rankings up to 50K); page one is mostly news, PDFs, paywalled and thin sites (winnable); StatisticsTimes is the main direct competitor. Population/literacy have more demand but need current figures (MoSPI projections / NSS) — candidate second cluster.

**Status:** pending owner.

## 2026-10-09 — Data findings to design around

- **State GSDP is only on the 2011-12 base.** National GDP moved to 2022-23; state series on the new base are not yet published. Pages must say so and never mix the two.
- **Haryana is missing** from MoSPI's state series (30 states/UTs report). A Haryana page needs another source; "combined" totals and shares must say they cover reporting states only.
- **Latest year is partial:** 2025-26 has 15 of 30 states. Ranks use the latest complete year (2024-25).
- **MoSPI API paging:** `limit` above ~100 returns HTTP 400; page through results.
- **data.gov.in API down** (connection refused from local and GitHub Actions, 2026-10-08/09); website blocks bots. Manual downloads until it returns; the `datagovindia` wrapper uses the same API.
- **TradeStat source error** (India→USA exports 2023-24); trade series need jump and reconciliation checks.

**Status:** recorded.

## 2026-10-07 — MoSPI and DGCI&S data: usable with credit (owner decision)

**Decision:** The owner has assessed that MoSPI (eSankhyiki API) data and DGCI&S foreign-trade data may be used on the site, including in production, **provided every use is credited** (page, chart, infographic, embed, CSV). No launch gate on written permission. The earlier DGCI&S restriction (no full tables / CSV downloads) is lifted.

**Reason:** Owner's judgement. Research on 2026-10-07 found no explicit API licence for MoSPI (attribution-only guidance; older publications reserve reproduction "for sale") and a copyright reservation on DGCI&S sites; the owner accepts this residual risk.

**Mitigations kept:** full attribution on every surface; non-endorsement statement; no government names/logos/emblems in branding; aggregate data only; accuracy checks. The permission emails in `docs/licences/` remain available if the owner ever wants written confirmation. If a provider objects, we comply promptly and log it in the corrections log.

**Status:** accepted (owner, 2026-10-07).

## 2026-10-07 — First cluster is state-level; district pages need other sources

**Decision:** The first cluster targets state- and national-level pages. District pages are deferred until district sources (NFHS-5 district factsheets, UDISE+ district, Census 2011, NDAP) are licence-checked and inventoried.

**Reason:** The MoSPI API has almost no district data. Only the Economic Census has it (latest 2013-14), and only as top/bottom-N rankings per state. See `docs/data-inventory.md`.

**Status:** accepted (owner, 2026-10-07).

## 2026-10-07 — Hosting: HTML on Cloudflare Pages, images/CSVs on R2 (option B)

**Decision:** Page HTML is deployed to Cloudflare Pages. Infographic PNGs, CSV downloads and chart-data JSON are served from R2 under **versioned, immutable keys** (e.g. `/img/{page-id}/{data-hash}-1200x675.png`). Use a single shared embed page that loads chart data, not one embed HTML per chart.

**Reason:** Free plan caps a deployment at 20,000 files (paid: 100,000). Bundling everything (~5 files/page) caps us near 4,000 pages; moving assets to R2 raises that to roughly 8–10k pages. The quality gate should keep year-one indexable pages well under that.

**Escape hatch:** When the deploy approaches ~15,000 files, either (C) serve pages from R2 via a Worker (unlimited pages, more code, 100k requests/day free) or (D) Workers Paid at $5/month (100k files). URLs do not change either way.

**Status:** accepted.

## 2026-10-07 — Preview and `pages.dev` URLs locked down

**Decision:** All four:
1. Canonical tag on every page → `https://indiaincharts.com/...`
2. Bulk Redirect `indiaincharts.pages.dev/*` → `indiaincharts.com/*` (301)
3. Cloudflare Access (email one-time PIN) on all preview deployments
4. `X-Robots-Tag: noindex` on every host except `indiaincharts.com`

Plus a CI test that requests the `pages.dev` host and fails unless it redirects.

**Reason:** Preview and production `pages.dev` URLs are public by default. Risks: duplicate content splitting ranking signals, and unreviewed numbers being screenshotted and shared.

**Status:** accepted.

## 2026-10-07 — No LLM API calls in the pipeline

**Decision:** Summaries are generated deterministically from computed facts. Any wording polish happens in Claude Code sessions (owner's subscription) and is committed as a reviewed template change, never as a per-page API call at build time. The number-match test still applies.

**Reason:** Per-page API calls are a recurring cost that breaks the "domain only" target, and add non-determinism to builds.

**Status:** accepted.

## 2026-10-07 — Keyword priority favours queries Google can't answer in a box

**Decision:** In `priority = demand × winnability × data quality`, winnability gets a boost for: district-level queries, rankings, comparisons, multi-year time series, and tools. Headline single national numbers (already answered by Google or owned by news on release day) get a penalty.

**Reason:** New domain with no authority; zero-click answer boxes and news Top Stories capture headline queries. Tables, rankings and district data are where existing answers are weak.

**Status:** accepted.

## 2026-10-07 — Free-tier watch and first paid trigger

**Decision:** Track usage in `docs/costs.md`. The first paid item, if ever needed, is Workers Paid ($5/month), considered only when deploy file count > ~15,000 or Worker traffic > ~100k requests/day. Any spend still needs owner approval.

**Status:** accepted.

## 2026-10-07 — Repo visibility: public vs private

**Decision:** **public** code repository, hosted under the owner's separate project GitHub account (not the personal account).

**Reason:** Public repos get unlimited GitHub Actions minutes (private: 2,000/month). Code isn't secret; data licences permit redistribution with credit. Secrets stay in CI secrets either way. Caveats: DGCI&S trade data (no redistribution until permission) must never be committed to the repo; preview URLs in PR comments become visible (mitigated by Cloudflare Access).

**Status:** accepted (owner, 2026-10-07).

## 2026-12-15 — State budget projections shown as a labelled, unranked card

**Decision:** State GDP / per capita pages may show the state's own latest budget projection (e.g. 2026-27 budget estimate), taken from the state's budget or economic survey documents, as a separate card clearly labelled "budget estimate, not a statistical estimate". It never enters rankings, trend tables or the CSV series; the headline figure stays the latest MoSPI estimate. **Before use:** a licence check of state budget documents per state (`docs/licences/`). PRS is not used as the source.

**Reason:** Competition teardown (`docs/competition-teardown.md`): Google's AI Overview and Wikipedia lead with 2026-27 budget projections, so MoSPI-only pages look 1–2 years older. Budget projections are made by each state on different dates and methods, so they are not comparable across states.

**Status:** accepted (owner, 2026-12-15). **Licence check done 2026-12-16** (`docs/licences/state-budgets.md`):
- Free reuse with credit: Rajasthan, Bihar, West Bengal and Uttar Pradesh (WB and UP via their state portal's policy).
- Permission by email first: Maharashtra, Madhya Pradesh, Assam, Karnataka. Gujarat needs Finance Department approval. Tamil Nadu has no terms (treat as permission needed).
- So the card can ship only for the four free-reuse states until permissions arrive. Before use, each figure is read from the state's own document (5 of 10 are confirmed so far; the rest rely on PRS figures). MP's 2026-27 figure is a fiscal-rule number (16th Finance Commission formula), not a forecast; the card must say so.

## 2026-12-15 — RBI Handbook of Statistics on Indian States as the second source for state accounts

**Decision:** Use the RBI Handbook of Statistics on Indian States for states missing from MoSPI's state series (Assam, Haryana) and, where needed, for gaps in other states, labelled with its own source and vintage. **Before use:** RBI licence check (extends the pending RBI state finances check).

**Reason:** Assam and Haryana are absent from MoSPI's NAS state series; "gdp of assam" has a weak page one (winnability 4) but was blocked on data. The Handbook covers all states in one consistent table.

**Status:** accepted (owner, 2026-12-15). **Licence check done 2026-12-16** (`docs/licences/rbi.md`): reuse allowed "accurately and without modification" with acknowledgement of the RBI; no endorsement implied. Linking to any rbi.org.in page other than the home page needs RBI permission (the home page needs written notice), so source URLs are printed as plain text. Assam/Haryana coverage in the 2025-26 Handbook on Indian States is **not yet confirmed**: the PDF sits behind a CAPTCHA, so the owner downloads it by hand into `pipeline/manual/rbi/`.

## 2026-12-15 — CPI-IW licence check for the inflation calculator

**Decision:** Check the Labour Bureau's terms for CPI-IW, to give the inflation calculator long history (CPI-IW for early years, CPI Combined from 2013). Also verify whether CPI moved to a 2024=100 base in 2026 and use the official linking factor if so.

**Reason:** No calculator on page one names an Indian price index or links a government source; a named, linked series is our main differentiator.

**Status:** accepted (owner, 2026-12-15). **Licence check done 2026-12-16** (`docs/licences/labour-bureau.md`): ⚠ **not cleared.** The relaunched Labour Bureau site says its contents "may not be reproduced partially or fully, without due permission" (the earlier "free of charge" clause is gone). No CPI-IW on data.gov.in. A permission email is drafted for the owner. Until then the calculator uses licensed routes: MoSPI CPI Combined from Jan 2013 (base 2024=100 confirmed, linking factor 0.5267), CPI-AL/RL from 1999 via the MoSPI API, and WPI from 1953-54 via data.gov.in (GODL). The 2024=100 base change is confirmed from MoSPI's press release of 12 Feb 2026.

## 2026-12-15 — Do not start saving the daily mandi feed yet

**Decision:** No scheduled snapshot of the Agmarknet daily feed for now. The one-off full fetch of 15 Dec 2026 (`data/raw/data-gov-in/mandi/2026-12-15/`) was a coverage check only. The mandi page family remains undecided.

**Reason:** Owner decision. Note for later: the data.gov.in feed holds only the current day, so history starts on the day saving begins (unless a licensed backfill source is found).

**Status:** accepted (owner, 2026-12-15).

## 2026-12-16 — State budget figures and CPI-IW: usable with credit, no permission emails (owner decision)

**Decision:** The 2026-10-07 rule (government data usable with credit, no launch gate on written permission) also covers the **state budget documents of all ten states** (including Maharashtra, MP, Assam, Karnataka, Gujarat and Tamil Nadu) and **CPI-IW from the Labour Bureau**. No permission emails will be sent. CPI-IW is unblocked for the inflation calculator.

**Reason:** Owner's judgement: the site gives the data away free and earns from advertising on the site, not from selling the data. The owner accepts the residual risk. (Note for the record: the permission wording in these terms applies to any reproduction, not only commercial use.)

**Mitigations kept (same as 2026-10-07):** prominent credit on every surface; reproduce accurately; no derogatory or misleading context; non-endorsement statement; no government names, logos or emblems in our branding; no third-party material from budget books; each budget figure read from the state's own document, not PRS. If a provider objects, we comply promptly and log it in the corrections log. Permission-email drafts stay in the licence records in case they are ever wanted.

**Status:** accepted (owner, 2026-12-16).

## 2026-12-16 — Page design: Atlas as house style, Poster card as the share image (owner decision)

**Decision:** Option A (Atlas, `site/prototype/options/a-atlas.html`) is the house style for pages: Anek Latin type, cool grey page, sea blue + ochre series, a state map in the hero, desktop right rail. The share image (1200×675 and 1080×1350) uses Option C's poster card: deep teal field, marigold highlight, big number, a one-line claim with its year, top-5 bars, source and URL. The owner asked for a real India map in place of the tile map; that needs an officially sourced boundary file (CLAUDE.md §7), now being checked in `docs/licences/india-boundaries.md`. The tile map stays as the fallback until then.

**Reason:** Owner's choice after comparing four options (`site/prototype/options/index.html`). A map gives every state page its own picture, which no competitor has; the poster card is the strongest image for LinkedIn and X.

**Status:** accepted (owner, 2026-12-16). Next: map source and licence, then `docs/design-system.md`.

---

## 2026-12-16 — India map: use the mirror of the Survey of India state file for the live site (owner decision)

**Decision:** The state map uses `SOI_States` from the ramSeraph/indian_admin_boundaries mirror (a copy of the Survey of India state boundaries, Dec 2023) for production, not only the prototype.
**Reason:** The SoI portal would not give the owner a ZIP (the Download button returned the product page; OVSF/1M/7 not offered), and NIC Bharat Maps did not respond. The mirror has all 36 states and UTs with LGD codes, shows J&K, Ladakh and Arunachal Pradesh in full, and its areas match official figures (Maharashtra within 0.3%).
**Conditions:** SoI's terms still apply: credit "Survey of India" on every map; publish rendered, simplified maps only; never commit or offer the boundary file (raw or full-detail) for download. Inter-state disputed areas are drawn in neutral grey. If the official ZIP becomes downloadable, swap it in and compare (same 40 units and LGD codes). Details and checksums: `docs/licences/india-boundaries.md`.

## 2026-12-17 — Atlas colours: "Ink and one red"; share card in the same palette (owner decision)

**Decision:** Pages use the "Ink and one red" palette: ink on a cool newsprint-grey page (`#f1f1ef`; dark `#121212`), black masthead, neutral grey map, and red used for one thing only, the page's own state (map, ranking bar, share card). Links and buttons are ink. The share card keeps the Poster layout, recoloured ink and red.
**Reason:** The owner found the first palette generic ("AI slop"). Five options were compared (`site/prototype/options/colours.html`); a design critique (26/40) showed the generic look came from stock components and a red used everywhere, so those were fixed with the palette. Tokens in `site/prototype/options/palettes.py`; `docs/design-system.md` to follow once the owner approves the look.

## 2026-12-17 — Data table stays HTML; every picture gets one "Share or download" control (owner request, with one change)

**Decision:** Each picture (map, share card, trend chart, ranking, table) has one control offering images sized per platform (portrait 1080×1350, landscape 1200×675, story 1080×1920), the phone's share sheet and a link to the page opened at that picture. The page address sits inside every exported image, next to the key number, so cropping it off also crops the figure. The owner suggested the table could be an image; it stays an HTML table (it costs nothing to serve, is smaller than an image, and is what search engines and AI assistants read), and an image of the table is one of its download options.
**Open:** how the images are made and stored (proposal below in "Open items").

## 2026-12-17 — Ad plan for the page template (trial; owner to review on the prototype)

**Decision (trial):** Three in-content slots on phones (after the trend chart, after the table, after "Figures you may see"), each with a fixed reserved height and an "Advertisement" label. On desktop the same three plus a 300×600 sidebar ad that stays on screen while scrolling. No ad directly under share or download buttons (AdSense bans placements that invite accidental clicks). No pop-ups, interstitials or Auto ads at launch (layout-shift budget).
**Reason:** Ads are the only revenue. The brief's two slots underused a ~10-screen page; three slots are about 10% of page height on a phone, well under the 30% ad-density limit of the Better Ads Standard.

## 2026-12-17 — Share images: hybrid; platform logos on every picture (owner decision)

**Decision:** One image per page is made at build time and stored on R2: the 1200×675 share card (link previews, Google Images; ~0.5 GB for 5,000 pages, inside the free tier). Every other image (map, trend, ranking, table, and the card in portrait and story sizes) is drawn in the visitor's browser when they tap, from the page's own SVG and table; nothing else is stored. The single "Share or download" button is replaced by platform logos at the top-right corner of each picture: WhatsApp, Instagram, LinkedIn, X, Facebook and a download icon (sizes, copy link, embed/CSV where they apply), with the platform name as hover text. Logos: Simple Icons (CC0), drawn in ink.
**How each one works:** LinkedIn, X and Facebook are plain share links that preview the page's card and bring the reader back to the page. WhatsApp: on phones the picture itself goes through the share sheet (with the link in the text); on computers it opens WhatsApp with the link. Instagram has no way for a website to post: on phones the icon opens the share sheet with the 1080×1350 picture ready, so Instagram is one tap away; on computers it saves the picture and says so. Every drawn image carries the page address under its title and again inside the picture, plus the source credit and CC BY 4.0.
**Reason:** Owner choice of the zero-cost option; icons are lighter on the page than a button and say where the picture goes.

## 2026-12-17 — Ads at first sight (owner concern: no ad visible on opening the page)

**Decision (trial):** Phones get an anchor ad (AdSense's overlay format at the bottom of the screen, which the reader can close; the page leaves room for it). On desktop the sidebar starts at the top of the page, so the 300×600 ad is in view on opening (about 70% visible at 1366×768) and then stays on screen. The first in-content slot moves up from after the trend chart to after "Where the state stands". The answer and the map stay free of ads above them.
**Reason:** Ads lower on the page are only requested when the reader scrolls near them, so a visitor who reads the answer and leaves earns nothing; advertisers pay mainly for ads that are actually seen (at least half the ad on screen for a second). Putting an ad above the answer would push the answer down, which Google's page-layout guidance penalises in ranking, and search traffic is the source of all ad revenue.

## 2026-12-17 — Share strip, one figure per image, link previews, findings in headlines (owner decisions after the second critique)

**Decisions:**
- **Every picture keeps sharing** (owner: "share on all charts will be better"). The logos move off the picture into a strip along its bottom edge, inside its frame. Left: the address as a copy-link button (the address shows in full on wider screens), plus Embed or Download CSV where they apply. Right: WhatsApp, Instagram, LinkedIn, X and a download button whose menu holds the three image sizes, Facebook and Copy CSV. Icons are 44 px, ink-grey at rest, with the platform name as hover text. The strip doubles as a visible caption saying where the picture lives.
- **One ₹ figure for the state per shared picture.** Comparisons use rank or a ratio with the year written next to them ("1.48 times the size of Tamil Nadu in 2024-25"). The card's bar for the page's own state shows "1st", not a second ₹ value. Pair comparisons use the latest year only when both states report it. The trend's two line-end values are labelled by price basis (current prices or 2011-12 prices); the table is a series by nature.
- **Link previews: option C.** The map and the ranking link to the ranking page (`/economy/gsdp/ranking/`); the card, trend and table link to the state page with a `#fragment`. One built card per page serves as `og:image` (with `twitter:card` set to `summary_large_image`), which keeps us well under the 20,000-file limit at any page count.
- **Findings in headlines, to beat and feed the AI answer.** Section titles and share-image titles state a finding ("Maharashtra's economy is 4.0 times its 2011-12 size", "Maharashtra is 1.48 times the size of Tamil Nadu"). The trend marks its values at the line ends and its one contraction year. A "Cite this page" box gives a quotable citation with a copy button.
- **Ad order (trial, updates the entry above):** phone anchor ad and desktop sidebar from the top (unchanged), then in-content ads after the trend, after the table and after "Figures you may see". The red state on the map is fully visible above the anchor ad at 390×844 and 360×740.
- **Self-hosted font:** Anek Latin (SIL OFL) subset to Latin + ₹, weights 400–700, widths 75–100 (`fonts/anek-latin.woff2`, 64 KB, was 139 KB from Google Fonts); no Google Fonts request. The browser-drawn images embed it.
- **The review artifact holds only this design** (Atlas page, its script and font); the other options and colour pages stay in the repo.

**Reason:** Owner decisions of 2026-12-17 after the second design critique (score 24/40): keep sharing everywhere but make it friendlier and distinctive; say something the AI Overview and Wikipedia table don't; never let a shared picture show two different GDP figures for one state.

## 2026-12-17 — Cluster 1, wave 1 approved; NITI Aayog figures usable with citation (owner decision)

**Decision:** Build wave 1 of Cluster 1 (state economy) first, about 69 pages:
- 4 ranking pages: richest state, poorest state, state-wise GDP, and state-wise per capita income (which also answers "highest/lowest per capita income state");
- 32 "per capita income of {state}" pages;
- 32 "GDP of {state}" pages (30 states/UTs from MoSPI plus Assam and Haryana from the RBI Handbook);
- the inflation calculator, aimed at "inflation calculator rupee".

Wave 2 (unemployment rate by state from PLFS, about 36 pages, and 32 "{state} economy" hubs) is to be decided and planned after wave 1. Dropped from the October proposal: state-vs-state comparisons and year or unit variant pages (no demand). Nagaland, Ladakh, Lakshadweep, and Dadra & Nagar Haveli and Daman & Diu have no figure, so they get no page and show as "no data" on maps.

**NITI Aayog:** aggregate numbers (e.g. the Multidimensional Poverty Index) may be used, citing the official report (owner, 2026-12-17; `docs/licences/niti-aayog.md`). The "poorest state" page ranks by per capita income (MoSPI) and shows MPI beside it as a separately labelled measure.

**Reason:** wave 1 matches the 50–100-page first launch; rankings and per capita pages have the weakest page-one competition (teardown 2026-12-15).

## 2026-12-17 — Storage: start without R2; media on its own hostname from day one (owner decision)

**Decision:**
- Start without R2. Processed data lives in the repo; raw snapshots go to dated GitHub Releases.
- Images, CSV downloads and chart-data JSON live at `media.indiaincharts.com` from day one, served by a second free Cloudflare Pages project. File names include the data release, so a file never changes once published.
- Every media address in the code comes from one setting (`MEDIA_BASE`).
- When the media project nears ~15,000 files, point `media.indiaincharts.com` at an R2 bucket instead. The move is about a day of work and changes no address.
- Cloudflare, the registrar, Search Console and Bing use the project's own account (the same identity as its GitHub account), with two-factor login. AdSense follows the payee's own Google account.

**Reason:** Wave 1 needs only a few MB of media. Pages cannot send a bill, while R2 bills automatically past its free tier (and may ask for a payment card). Changing media addresses later would break previews in posts already shared and disturb Google Images; a separate hostname makes the later move invisible. One account holds up to 100 Pages projects; we need two.

## Open items to decide later (not yet decisions)

- Data model additions: breakdown dimensions, series/base year, unit scale, Census-2011↔LGD crosswalk, sample size / SE fields.
- Number and date formatting conventions (lakh/crore, Indian digit grouping, FY `2024-25`, rounding).
- Tooling: uv + ruff + pytest (pipeline); pnpm + vitest + prettier (site); satori + resvg for infographics.
- Quality-gate thresholds per page type.
- Slim CLAUDE.md into rules + pointers to `docs/`.

## 2026-12-18 — AdSense check: ad sizes, anchor ads, sticky sidebar, spacing (finding; owner decisions open)

**What:** Read the current AdSense help pages on 2026-12-18 to check the trial ad plan (2026-12-17) against Google's own rules.

**Pages read:** Guide to ad sizes (support.google.com/adsense/answer/6002621); How to modify your responsive ad code (/9183363); Guidelines for fixed-sized display ad units (/9185043); About Auto ads (/7478040); About anchor ads (/15484692); Auto ads settings (/9305577); Ad placement policies (/1346295). No AdSense page on custom sticky ads was found.

**Findings:**
- **Sizes are standard.** "Top performing ad sizes" lists 300×250 (medium rectangle), 336×280 (large rectangle), 728×90, 300×600 ("half page") and 320×100. Our slots fit: desktop sidebar 300×600; in-content 280 px high fits 336×280 and 300×250.
- **In-content height can be fixed.** Fixed-sized units "don't dynamically change their size". A responsive unit may also be given a fixed height with inline CSS (Google's example: `width:100%;height:90px`, with `data-ad-format="auto"` and `data-full-width-responsive` removed). Sizing through an external stylesheet "is not officially supported". Size limits: only one side over 450 px, minimum 120 × 50, nothing over 1200 px.
- **Anchor ads are an Auto ads overlay format.** Overlay ads are "placed over a page's content without affecting its layout". Overlay formats (anchor, vignette, side rail) have their own toggles, separate from in-page formats. Google sets the anchor's size ("dynamic anchors automatically adapt their size"); there is no height setting. Position can be top, bottom or both, and desktop anchors (over 1000 px) are an opt-in checkbox. The pages do not state whether overlay formats run with in-page Auto ads switched off; the separate toggles suggest they do.
- **Sticky sidebar: not covered.** No help page addresses a publisher's own fixed-position sidebar ad. Google's equivalent is the Auto ads "side rail" overlay ("ads that stick to the sides of your pages ... on widescreen devices").
- **Spacing near buttons:** no minimum distance is stated. The policy bans encouraging clicks and asks for care with "download buttons, navigation buttons ... near ads". Our 48 px rule (R25, `docs/design-system.md`) is our own standard and stays.
- **Ads per page:** no numeric limit in the policy. Auto ads has its own "maximum number of ads" and "minimum distance" sliders.

**Consequences for Phase 1 (proposed, owner to confirm):**
1. In-content: fixed-size units, 336×280 from 760 px and 300×250 on phones, inside the 280 px reserved slot. This avoids any height change.
2. Phones: turn on Auto ads overlay formats only (anchor at the bottom; vignette off; side rail off), in-page Auto ads off. Keep the 84 px bottom padding so the anchor never covers the last line of the page.
3. Desktop sidebar: either (a) a non-sticky 300×600 at the top of the rail, which is clearly within policy, or (b) Google's side-rail overlay instead of our own sticky ad. Our own sticky 300×600 is not documented by Google, so it should not ship until it is confirmed.
4. This replaces the earlier wording "No Auto ads at launch": in-page Auto ads off; overlay anchor on.

## 2026-12-18 — Ad set-up follows Google's documentation; ad count follows content (owner decisions)

**Decision:**
1. **Ad count varies with content.** There is no fixed number of in-content ads per page. A slot may follow a section or a chart where the page carries enough content; the rules that stay fixed are spacing (at least 48 px below any share strip), reserved heights and nothing above the answer.
2. **Only AdSense-documented set-ups.** Every ad unit and setting must match AdSense help documentation, so implementation and approval raise no problems:
   - in-content: fixed-size display units, 336×280 from 760 px and 300×250 on phones, inside the 280 px slot;
   - phones: Auto ads with only the anchor overlay on (bottom); in-page formats, vignette and side rail off;
   - desktop sidebar: a 300×600 fixed-size unit that scrolls with the page. The prototype's sticky sidebar is removed, because a publisher's own sticky ad is not documented by AdSense. Google's side rail can be trialled later as a documented alternative.

**Reason:** owner, 2026-12-18: "It should be as per google standard documentation otherwise we may face problem during implementation." Supersedes the sticky-sidebar and "no Auto ads at launch" parts of the 2026-12-17 ad entries.

## 2026-12-19 — Domain: indicharts.com only (owner decision)

**Decision:** The site's domain is **indicharts.com**, registered by the owner on Cloudflare Registrar on 19 Dec 2026 (project account; expires 19 Dec 2027; auto-renew on; transfer lock on; Cloudflare nameservers). One domain only: no .in for now. Buy indicharts.in later (about ₹599 first year, ₹899 after, GoDaddy) if the brand starts to draw traffic and the name is still free.

**Reason:** indiaincharts.com is held by someone else (Namecheap, registered 2025-01-08). indiaincharts.in cannot be registered: the .in registry answers "Restricted by Registry Policy", as it did for other names containing "india" that were tested. indicharts was the only close name free in both .com and .in. One domain keeps registrar, DNS, hosting and renewals in one Cloudflare account at cost price. A domain name gives little or no ranking benefit, so the .in would only have protected the name.

**Brand:** renamed to **IndiCharts** to match the domain (owner, 2026-12-19). Living files (CLAUDE.md, design system, costs, licence notes, pipeline user agents, prototype code and pages) now say IndiCharts and indicharts.com. Dated records (earlier entries in this file, competition notes, keyword files, past plans and specs, lessons) keep the old name as written. The GitHub repository keeps its name.

## 2026-12-19 — First release: the 35 pages with approved designs (owner decision)

**Decision:** The first public release has the 35 content pages built from the four approved designs: 32 "GDP of {state}" pages (30 states/UTs from MoSPI, Assam and Haryana from the RBI Handbook), "Richest state in India", "Poorest state in India", and the inflation calculator. The required site pages go with it (home, About, Contact, Privacy, Terms, Methodology, Corrections), plus AdSense set-up (ads.txt, a privacy policy that covers Google's ad cookies, and Google's consent message for EEA/UK/Swiss visitors). The remaining wave 1 pages (32 per capita income pages, two state-wise ranking tables) come after, before wave 2.

**Reason:** owner, 2026-12-19: "release 35 pages first". Only designs the owner has reviewed go live; ads earn from day one of approval.

## 2026-12-19 — Phase 1 foundation: Workers static assets, Access, production locked until launch (owner decisions)

**Decision:**
- **Phase 1 is split into four parts**, each with its own spec and plan: Foundation, Data pipeline, Site, Launch.
- **Hosting:** Cloudflare **Workers with static assets**, in three projects:
  - `indicharts` for production;
  - `indicharts-staging` for staging;
  - `indicharts-media` for media.

  This replaces Cloudflare Pages. `workers.dev` and preview addresses are off. Deploys run only from GitHub Actions after the checks pass.
- **Staging** is locked with **Cloudflare Access** (email code). If the free Zero Trust sign-up asks for a card, the owner decides then; the fallback is a password check in our own Worker.
- **Production** stays locked with Access until Launch (part 4), and the lock is removed as a reviewed step.
- **Data updates:** new figures for existing pages go live automatically once every check passes. New pages wait for the owner's weekly review. The data robot may merge only pull requests that change `/data` alone.
- **Storage:** old values are kept as new rows, never overwritten. A snapshot is stored only when the source changed.

Spec: `docs/superpowers/specs/2026-12-19-phase1-foundation-design.md`.

**Reason:**
- Cloudflare now steers new projects to Workers, and its unused addresses can be switched off.
- Access needs no shared password and no code of ours.
- A locked production proves the deploy route without exposing a half-built site.
- Automatic updates keep release-day speed. The checks and one-click rollback are the safety net.
- History costs well under 1 MB a year in data, and a few dozen MB a year in snapshots on GitHub Releases, so everything stays free.

## 2026-12-21 — Zero Trust Free with a card on file (owner decision)

**Decision:** The owner activated Cloudflare Zero Trust on the Free plan (team name `indicharts`) and accepted the card already on the account. Only one user (the owner) signs in. The deploy token has two permissions: Workers Scripts: Edit on the account, and Workers Routes: Edit on indicharts.com only. It doesn't expire and is stored only in the GitHub `staging` and `production` environments.

**Reason:**
- The Free plan costs $0 for up to 50 users; a charge would only come with more users or a paid plan, which needs the owner's approval.
- A card on file was the only way to activate it, and Access needs no code of ours.
- A narrow token limits what a leaked token could do.

## 2026-12-21 — Claude merges into staging; main stays the owner's (owner decision)

**Decision:** Claude merges pull requests into `staging` once every required check passes. Merges into `main`, which publish the live site, are always done by the owner.

**Reason:** Staging is locked behind the owner's email code, so a mistake there reaches no one else, and it saves a click per change. The owner's click on `main` stays the review gate before anything goes public.

## 2026-12-21 — Phase 1 data pipeline: CSV tables, Assam and Haryana ranked, release calendar, data robot (owner decisions)

**Decision:**
- **Budget card:** the state budget projection card is left out of the first release.
- **Rankings:** Assam and Haryana are ranked in the richest and poorest rankings (2024-25), using RBI Handbook figures labelled with their source.
- **Storage:** processed data is stored as CSV tables in `/data`, not a database file.
- **Reminders:** a release calendar drives an admin page on staging (behind Access) and GitHub issues that email the owner. No phone calendar file.
- **Robot:** a GitHub App runs a daily data check. It merges its own data-only pull requests into `staging` and then `main` when every check passes; it holds for review on big revisions, unusual jumps, missing values or a new state.
- **PDFs:** source PDFs (RBI, NITI) are never published; only their fingerprints and details are committed.

Spec: `docs/superpowers/specs/2026-12-21-phase1-data-pipeline-design.md`.

**Reason:**
- 4 of 32 pages with a budget card would look uneven, and it adds a fourth hand-loaded source.
- RBI's state figures are MoSPI's own (435 of 435 shared values match), and leaving Haryana out of "richest state" is a visible gap.
- CSV diffs let anyone read exactly which numbers changed.
- Only `/data` can be changed by the robot (`data-only` check); code still needs the owner's merge into `main`.

**Trigger for Polars/DuckDB:** the pipeline uses Python's standard library for tables. Adopt Polars or DuckDB when a dataset passes about 100,000 rows (e.g. a saved mandi feed or district pages) or pages need joins across large datasets. The CSV format in `/data` does not change; only `store.py`, `normalise.py` and parts of `checks.py` are rewritten, proven by the same tests.

**Finding:** CPI 2024=100 is served by the public API at `getCPIData` (not `getCPIIndex`), so no MCP endpoint is needed in production. Nov 2026 = 110.43. The linking factor 0.5267 matches the 2025 overlap within 0.26%.

## 2026-12-23 — Internal links between pages (owner decision)

**Decision:** the owner asked that all pages link to each other ("build all four linking parts"), with a visible cue that a link is clickable, including "a subtle change in colour" on hover:
1. **All-states block** on every content page (32 state pages, both rankings, the calculator): "GDP of 32 states and union territories", the 32 state pages alphabetically in columns, the page's own state as plain text.
2. **State names are links** in the bar lists (state and ranking pages) and the ranking tables. The page's own state is not a link.
3. **Clickable maps** on the state and ranking pages, as on the home page: each state with a page opens it; the own state and the 4 units without a page are not links. Caption: "Select a state to open its page." On phones the first tap shows the figure, a second tap opens the page.
4. **No dead ends:** the calculator and the six site pages end with "Explore:" and links to "GDP by state", "Richest state" and "Poorest state" (a wrapping row, as the sibling links).
5. **Link styling:** at rest, the text colour over a thin muted underline (phones have no hover); on hover and focus the text and underline turn `--link`, a new muted ink-blue (`#1d4f91` light, `#8cb4e8` dark; 7.2:1 and 8.8:1 on the page, at least 6.4:1 on every panel), used for nothing else. Map states get a `--link` outline; the fill never changes. Never red: the palette is now "Ink and one red, plus a muted link blue on hover only".

**Reason:**
- Every page links to every state page, so readers and crawlers reach the whole cluster from any page, and no page ends without a way on.
- A colour change only on hover would leave phones without a cue, so the underline stays at rest; the blue is reserved for hover and focus so that red keeps one meaning.
- The state pages were 3.7 KB under the 100 KB budget. The links cost about 4.6 KB with absolute addresses, so addresses are written relative to the page where that is shorter (`../goa/`; the Worker always adds the trailing slash) and the block's links sit without list items. `page_checks` now resolves relative addresses, so a typo still fails the build. The largest page (Maharashtra) was then 99,786 bytes on staging, about 200 bytes of headroom. Fix round 1 rounds the map vertices to whole units of the 600-wide display grid at build time (absolute coordinates, so shared borders stay identical; at most 0.38 px on screen; `data/geo/india-states.json` unchanged; `docs/licences/india-boundaries.md`). That saves 11,298 bytes on every state and ranking page: the largest is now 88,488 bytes (11.5 KB of headroom), and a test keeps at least 10,000 bytes on every page.
- The local test server (`static_server.mjs`) now compresses html, css, js, svg and json (br, then gzip) as Cloudflare does, so the Lighthouse LCP in the browser checks reflects transferred bytes (about 1,050 ms on content pages); the limits are unchanged.
- "GDP by state" is the link text, not "GDP of every state": 4 of the 36 units have no GDP page.

## 2026-12-23 — Site owner review: 16 changes (owner decision)

**Decision:** the owner approved every recommendation on the review list (`docs/review/2026-12-23.md`):
1. **Home map:** shaded like the state maps (GSDP, rank year), with legend, brand and data and boundary credit; no red.
2. **States outside the top bars:** a dotted break before the state's own bar, on the page and on the card.
3. **Contraction years:** two or more real contraction years in the growth span get "{State} had {n} years of real contraction, the deepest in {year} ({−x.x}%)."; one keeps the single-year wording.
4. **Ranking bars on a phone:** the unit once in the bar heading, bare numbers on the bars.
5. **Ranking hero gap:** closed; the answer row is no longer stretched by the map.
6. **Poverty ranking note:** "These are survey estimates (NFHS-5). Small differences between states may not be meaningful."
7. **Ranking cards:** one claim line, a ratio (richest) or a percentage below the second-lowest (poorest); never a second ₹ figure.
8. **Leader's bar label:** "1st" on the richest card, "Lowest" on the poorest card.
9. **Calculator card:** a claim line with the page's average rate and its period.
10. **Poorest card heading:** "per person" once.
11. **Calculator note:** "The result above uses the latest month, {month}. The table uses yearly averages."
12. **Next update:** a row in Source and method from `release_calendar.csv`, "(expected)" when estimated, "No fixed date." without a date.
13. **Sitemap dates:** no change.
14. **Phone share strip:** no change (two rows accepted).
15. **Pages without a rail:** one column from 1000 px.
16. **Favicon:** "IC" on an ink tile with a red dot (SVG, 32 × 32 ICO, 180 × 180 touch icon).

**Reason:**
- Each change answers a question found in the design check; the owner chose the recommended option for each.
- A shared card covers one period: the calculator card's figure ("in 2025 prices"), its chart and its claim all run from the first year to the last full year ("Prices rose 4.9% a year on average, 2013–2025", the annual-average rate over that span). The page's answer keeps its own rate to the latest month.
- The facts gate reads a named survey round ("NFHS-5", `text.NAMED`) as one name, not as the number 5, so no value exists only to let a survey name pass.
- MoSPI's state accounts and NITI's MPI have no expected date in the release calendar, so their pages say "No fixed date" instead of a guessed date.

## 2026-12-22 — Phase 1 site: Python facts and Astro pages, map outlines committed, dates, contact, interim home (owner decisions)

**Decision:**
- **Approach:** Python works out every number and sentence (a new `facts` step in the pipeline package); Astro only lays the pages out.
- **Map outlines:** the simplified outlines file `data/geo/india-states.json` (the paths every page already shows) is committed. The SoI shapefile and any full-detail file stay out of git.
- **Ad slots:** dashed "Advertisement" boxes on staging only; production leaves the slots out until Launch.
- **Status labels:** provisional, advance or revised appear only where the source marks the value. No source does today, so none are shown.
- **Dates:** a source line gives the publication date only where the source states it (RBI 30 Nov 2026, NITI 17 Jul 2023); each page has one "Last updated" date.
- **Contact:** contact@indicharts.com (Cloudflare Email Routing, set up in Launch) plus a "Report a data error" GitHub issue link.
- **Home page:** a full designed hub is wanted and deferred; the first release has an interim short index.
- **About:** "IndiCharts is an independent project by Byangomaaa."

Spec: `docs/superpowers/specs/2026-12-22-phase1-site-design.md`.

**Reason:**
- The tested Python fact code keeps producing the numbers, which is where a mistake would cost most.
- The outlines are public on every page; committing them lets CI build the map.
- Empty ad holes on pages Google reviews for approval look unfinished.
- A label or date we infer is a claim the source did not make.
- A hub with one topic would be mostly empty sections.

## 2026-12-24 — Design polish (owner approved four changes)

**Decision:** after an honest design self-assessment the owner approved four small changes, the third on phones and desktop:
1. **The red state reads without colour.** State maps: the own state's ink ring is 2.5 map units (was 1.5) on a 6.5 unit surface halo (was 5); its small-unit marker gets a 1.5 unit ink ring. Ranking maps: the checked measure's leader gets the same halo and ring, drawn above its neighbours (a ring layer per measure that reuses the leader's path, shown for the checked measure only). Browser-drawn share pictures of the maps show the ring too, and only the checked measure's layers.
2. **Compact year table on desktop.** From 640 px the growth figure sits beside its value in a fixed right-aligned slot; phones keep it under the value. Rows at 1280 go from 66 to 46 px (the table from 1,082 to 802 px).
3. **Ranking table: first 10 rows and "Show all {n} states and UTs"**, on phones and desktop. All 36 rows stay in the HTML for search engines, AI crawlers and readers without JavaScript. The clipped state is in the HTML and CSS from the first paint, shown only where scripts run (`@media (scripting:enabled)`); the script only toggles it (fix round 1, after review: no rows collapsing after load).
4. **Tighter summary paragraphs:** 10 px apart (was 30 px: the 16 px margin added to the section's 14 px grid gap).

**Reason:**
- Under protan/deutan simulation the red `--hl` is only ΔE 9–13 (OKLab × 100) from the middle greys where large states' neighbours fall, and at 1.5 units the ring was about 0.75 px on a phone: identity rested on colour alone.
- Stacked growth figures doubled every row on desktop, where there is room beside the value.
- A 36-row table is about 10 screens on a phone and 1,750 px on desktop; the first 10 rows answer the page's question, and the rest is one tap away.
- Paragraphs 30 px apart read as separate blocks; at 10 px the summary reads as one short piece.
- None of the four changes a figure, the palette or the share cards. One facts sentence changed with them: the year-table caption now says "Small figure with the 2011-12 prices value" (it sat "under" the value only on phones).
- Fix round 1 also lays out the text column of the browser-drawn share pictures from measured heights: on the state pages' landscape map pictures the page address ran into the rule above the long MoSPI and RBI credit. The credit, then the title, shrink when they would meet; a browser check draws every picture and fails on any overlap.


## 2026-12-26 — House promo for Pulse in the ad spaces (owner approved)

**Decision:** until AdSense, the site's reserved ad spaces carry a house promo for Pulse, the owner's business and visiting card scanner app (Android and iOS, live), on staging and production.
- **What:** five variants, A Conferences, B State business ("Meeting businesses / in {State}."), C Follow-up, D Expo stall, E Before a meeting, in the owner's approved wording, word for word, each line on its own line so it reads as an advertisement (`site/src/strings/promo.ts`). The wording comes from Pulse's own feature claims. Every promo says "From the makers of IndiCharts".
- **Where:** the first in-content space of the 32 state GDP pages (B, naming the page's state or UT), richest (A), poorest (E), home (A) and the inflation calculator (C); one promo after the first section of About (C) and Methodology (E); the desktop sidebar (300 × 600) of every page with a rail, rotating D, E, C, A by the page's place in the sorted list and skipping the page's in-content variant, so no page shows a variant twice, neighbouring state pages differ and D (sidebar only) shows on 9 pages. **No promo** on Privacy, Terms, Contact, Corrections, the embed page, 404 or admin. The other in-content spaces stay labelled ad boxes on staging and empty in production.
- **Look:** Pulse's colours (brand `#3B2FC9`, lift `#CBC7FF`; dark `#A9A3FF`, the button text in the page background) only inside the box; IndiCharts' red and link blue never in it. Fixed heights (300 px on phones, 280 px from 640 px, sidebar 300 × 600), so nothing shifts.
- **Call to action by device:** a computer with a mouse gets "Visit pulsecardscanner.com" (the sidebar adds a QR code of that address, drawn at build time); phones and tablets get the official App Store and Google Play badges, in the sidebar too (an iPad in landscape shows the rail; fix round 2), and a tiny script in the head keeps only the reader's own store (both without the script). Links carry `utm_source=indicharts&utm_medium=promo&utm_campaign={a–e}` (Google Play through its `referrer`; the App Store link is plain) and open in the same tab: a store link hands over to the store app and the page stays behind it.
- **Android is on sale in India only** (Google Play); the App Store listing is worldwide. The site does not detect the reader's country, so an Android reader outside India sees a Play badge for an app not sold there; acceptable while nearly all traffic is from India.
- **Budget:** the promo first added about 5,800 bytes of HTML and CSS to the largest state page (94,845 bytes on staging). Fix round 1 trimmed 1,507 bytes (short class and file names, one dark-mode rule set, no `rel` on same-tab links, decorative images with empty alt, no sidebar badges): the largest page was then 93,338 bytes on staging. Fix round 2 put the badges back in the sidebar and added the screenshot's alt text, the region name and `data-nosnippet`, paid in part by the asset folder `/p/` (was `/promo/`): the largest page is now 93,881 bytes on staging and 93,947 in production, 53 bytes under the guard. The headroom test is lowered from 10,000 to 6,000 bytes. A data year adds about 830 bytes per state page: the hard 100,000 limit has room for about seven more years, but the 6,000 guard has only 53 bytes left and will fail on the next yearly GDP release (expected mid-2027). **Approved by the owner 2026-12-26:** keep the 6,000 guard; slim the state pages by 2–3 KB before the next yearly GDP release (tracked in `tasks/todo.md`).
- A staging-only page `/admin/promo/` shows every variant in the content column and the sidebar for review.
- **Fix round 2 (review):** the reserved heights are minimums (no clipping): larger text or a 320 px screen grows the box instead of cutting the call to action; at the default text size every box is its reserved size and CLS stays 0. The in-content promo is a `<section>` region named "Pulse, from the makers of IndiCharts", the sidebar promo a plain `<div>` inside the rail's `<aside>`; both carry `data-nosnippet`. The screenshot has alt "Pulse app home screen"; the icon stays `alt=""` beside the name. Privacy's Advertising section now describes the promotions (plain links and pictures from this site, no advertising cookies, no tracking, no third-party advertising code), and Terms carries the App Store and Google Play trademark lines (wording from the controller's fix round 2; owner to confirm with the merge to main).

**Reason:** the spaces are empty until AdSense is approved; the site's readers (people who meet businesses, go to conferences and exchange cards) match Pulse's users; a house promo needs no third-party script, no tracking on IndiCharts' side and no consent change. The store badges are used unmodified, at the stores' minimum sizes and clear space (Apple App Store Marketing Guidelines; Google Play badge guidelines).

## 2026-12-26 — Pulse promo redesign: Ink, short copy (owner approved)

**Decision:** the Pulse promo takes direction 1, "Ink", of three compared on `site/prototype/promo-options/` (Ink, Indigo, Paper), with new short advertisement copy. This replaces the wording and the look in the entry above; placement, variants by page, links, device rules and the legal lines stay.
- **Look:** the share cards' near-black field (`#141414`; `#000` with a 1 px `#292929` ring on a dark page), light text, Pulse's light indigo `#A9A3FF` on the headline's second part, an indigo `#3B2FC9` button with white text. The same in both page themes. The pale indigo tint (`#f5f4ff`) is gone: a cool tint on the warm grey page read washed out.
- **Copy (owner approved word for word):** A "A stack of cards. / One photo.", B "Doing business in / {State}.", C "Follow up on / the right day.", D "Your stall. / Every visitor.", E "Know them / before you call.", each with one short line and three tags (`site/src/strings/promo.ts`). All claims come from Pulse's own feature list.
- **Layout:** the screenshot of the app runs to the foot of every box. Wide in-content promo (box 700 px or wider, by container query): copy and tags, the screenshot, then the QR code and "Get the app" (computer) or the store badge (touch). Narrower boxes and phones: the headline across, then the short line and the call to action beside the screenshot, without tags. Sidebar: copy and tags above the screenshot, with "Visit pulsecardscanner.com" (or the badge) over its foot. The QR code moved from the sidebar to the wide in-content promo.
- **Sizes and bytes:** the reserved sizes are unchanged (300 / 280 px high, sidebar 300 × 600) and the browser checks pass at each. The largest page is 93,956 bytes in production, under the 94,000 guard.

**Reason:** the owner found the first design too empty, especially in the wide banner, with sentence-like copy; the three directions were compared at real sizes on IndiCharts' page colours.

## 2026-12-26 — indicharts.com opened to the public; AI crawlers allowed (owner decision)

**Decision:** the owner removed the Access lock on production (deleted the "Production site" Access application; "Staging site" stays) and the site is public. AI crawlers are allowed: Cloudflare's AI Crawler and Agent access policies are Allow for search, training and agents; Bot Preference Sync is off, so robots.txt is served exactly as the build writes it (`User-agent: *`, `Allow: /`, the sitemap). The repository variable `PRODUCTION_LOCKED` is `false`, so live-check now expects production open and staging locked.

**Reason:** launch plan steps 3 and 4 (`tasks/todo.md`); GEO is a top priority (CLAUDE.md §8), so AI assistants must be able to read and cite the pages. Training is allowed too: the charts and text are CC BY 4.0, and being known to AI models helps citations.

## 2026-12-27 — IndexNow after each production deploy (owner approved)

**Decision:** deploy-production announces changed pages through IndexNow (free, no account). "Changed" is the sitemap's `lastmod`, so only new figures or new pages are announced, never a design change. The two steps may fail without stopping a release; every other deploy step still stops it.

**Reason:** Bing's index feeds several AI search products (CLAUDE.md section 8), and release-day figures should be found within hours.

## 2026-12-27 — Income pages: "Per capita income of {state}" (owner approved)

**Decision:** 32 pages at `/economy/per-capita-income/{state}/`, in two batches of 16, the most searched first.
- **Words:** titles say "Per capita income", the words people search; the text explains once that it is the same as "income per person".
- **Comparison:** the state's neighbours and the highest state, not a national figure. The first version used the median of the 32; the owner found it hard to understand on 2026-12-27, so no page mentions a median. India is added later only if MoSPI's national series has the same base year and measure.
- **Ranks** are given only for years in which all 32 have a figure, so none yet for 2025-26.
- **Neighbours** are states sharing a land border (`pages/neighbours.py`).
- **Release switch:** `income.RELEASED` lists the states whose page is built; tests build and check all 32 whatever it says.

**Reason:** about 54,000 searches a month across the family, no new data or licence needed; two batches show how Google receives the first before the rest follow.
- **Links (owner review 2026-12-27):** on an income page the map and the bars lead to income pages only, never to GDP pages; a state whose income page is not built yet has no link. The GDP and income pages of a state link to each other from the "Where {State} stands" figures near the top.
- **All 32 at once on staging (owner, 2026-12-27):** replaces the two batches, so every state on the income map is a link. To release only the 16 most searched first, set `income.RELEASED = BATCH_1` before the release.

## 2026-12-27 — State-wise tables: "State-wise GDP of India", "State-wise per capita income of India" (owner approved)

**Decision:** two pages at `/economy/gsdp/ranking/` and `/economy/per-capita-income/ranking/` (permanent once live), a table of 32 states and UTs by year from 2011-12, latest year first, all rows open.
- **Not a repeat of the richest and poorest pages:** those say who is first; these give every year, growth after inflation, the share of the five largest, and rises and falls in rank.
- **Jammu and Kashmir** is listed and ranked but left out of growth and rank changes: figures before 2019-20 include Ladakh.
- **The combined GSDP** of the 32 is not called India's GDP.
- **Share cards:** the GDP card shows the fastest growth, because the richest-state card already shows the largest GDP; the income card shows the highest income.
- **Links:** "All 32 ranked" and the shared map on state pages now lead to the table of the same measure instead of the richest-state page.

**Reason:** about 5,000 searches a month each, no new data or licence needed.

## 2026-12-27 — `license` in the Dataset markup points to our Terms page (owner approved)

**Decision:** every content page's `Dataset` has a `license`: a `CreativeWork` named "IndiCharts terms: charts and text CC BY 4.0; data under the terms of its source", with the address `https://indicharts.com/terms/`. `page_checks` fails the build if the field is missing.

**Reason:** Search Console reported 'Missing field "license"' on 2026-12-27 (non-critical). The site design had left the field out because MoSPI states no licence. Google also accepts a custom licence with a name and an address. A plain CC BY 4.0 address would be wrong: it covers our charts and text, not the MoSPI, RBI and NITI figures.

## 2026-12-27 — First-half 2027 plan; no weekly page target (owner approved)

**Decision:** short data videos and LinkedIn are the first channels, under the IndiCharts brand; six pilot videos, judged around 20 February 2027. The target of 20–50 new pages a week is dropped: new pages come in small groups chosen by demand. The plan and its research are kept outside this public repository.

**Reason:** a new site gets little from Google in its first months. Google's spam policies target pages mass-produced to rank.

## 2026-12-27 — State GDP and the 2022-23 base year (owner approved)

**Decision:**
- State pages, rankings and charts stay on the 2011-12 base until MoSPI publishes state figures on the new base; then every state moves together, at the same addresses. The two bases never share a ranking, a growth rate or a chart line.
- No separate pages per base year. One new page covers the change: "GDP base year of India: which states have moved to 2022-23" (design to be approved).
- A state's own new-base figure may appear on its page as a separate, labelled card, once read in the state's own document.
- The data robot asks MoSPI daily for the new series and opens a reminder issue when it appears.

**Reason:** the live state GDP pages said state series on the new base "are not yet published". Maharashtra (2 December 2026) and Andhra Pradesh (10 December) have announced theirs, according to news reports; MoSPI's data service had none on 27 December. The sentence is corrected. Year and unit variants of "gdp of {state}" get almost no searches (`keywords/2026-12/volumes.csv`).

## 2026-12-28 — New-base section on the Maharashtra and Tripura GDP pages (owner approved the step)

- A section after the year table shows the state's own GSDP and income per person on the 2022-23 base, with the 2011-12 figure of the same year beside it, the status the document gives each year, and the publisher and date.
- The figures live in their own datasets (`state-accounts-<state>`) and indicators (`*_2022_23`). They never enter a rank, chart, growth rate, summary or the answer; tests hold this.
- Andhra Pradesh waits for its document. The state-by-state list is in `docs/state-base-year.md`.

**Reason:** both states have published official documents. Readers searching for 2025-26 see two different figures in the news and on the page, and the page now explains why.

## 2026-12-28 — "GDP base year of India" (owner approved the draft)

- Address: `/economy/gdp-base-year/`. It answers which base year India's GDP uses, what the change did to each state's figures, and which states have moved.
- Each state's status is a row in `data/state_base_year.csv` (status, note, date checked, address opened). The page's date, counts, map and table come from it. The build stops if a state is marked published without its document loaded, or the other way round.
- The page compares the same year on the two bases and calls the difference "change". It gives no rank and no growth rate across bases.
- "No new-base figure found" is not "not published": a note on the page says so.
- Linked from the home page, the methodology page, the state-wise GDP table and the last related question of every state GDP page.

**Reason:** state GDP pages stay on 2011-12 until MoSPI moves, so one page has to explain the change to readers who meet new-base figures in the news.
