# Phase 1, part 3: Site (templates, share images, SEO, page checks)

Date: 2026-12-22 · Status: for owner review · Third of four Phase 1 parts (`docs/superpowers/specs/2026-12-19-phase1-foundation-design.md`)

## Purpose

Part 3 turns the approved prototypes and the `/data` tables into the first-release site on staging:
- 32 "GDP of {state}" pages, "Richest state in India", "Poorest state in India" and the inflation calculator (35 content pages);
- the home page (an interim short index) and six site pages: About, Contact, Methodology, Corrections, Privacy, Terms;
- one build-time share card per page, CSV downloads, and one shared embed page;
- the search and AI-assistant set-up: titles, canonical addresses, breadcrumbs, structured data, sitemaps, robots.txt, llms.txt;
- the page checks still missing from CI.

Part 3 ends with every page on staging, reviewed by the owner, and merged into `main` by the owner. Production stays locked with Access. AdSense, Search Console, Bing and the unlock are part 4 (Launch).

## Owner decisions this spec rests on (2026-12-22)

- **Approach:** Python works out the facts, Astro draws the pages (approach A). Python remains the only place numbers are computed.
- **Map outlines:** the simplified state outlines file (`data/geo/india-states.json`, 32 KB of projected SVG paths, the same outlines every page shows) is **committed**. The SoI shapefile and any full-detail file stay out of git. The reason is recorded in `docs/licences/india-boundaries.md`.
- **Ad slots:** staging shows dashed "Advertisement" boxes in the reserved slots; production leaves the slots out until Launch turns AdSense on.
- **Status labels:** a value is labelled provisional, advance, revised or similar only where the source marks it. Neither the MoSPI API nor RBI Handbook tables T19–T22 mark any year, so the first release shows no such labels (`tasks/lessons.md`, 2026-12-22).
- **Dates:** a source line gives the publication date only where the source states one (RBI Handbook: 30 Nov 2026; NITI MPI: 17 Jul 2023). MoSPI lines carry no date. Each page shows one "Last updated {date}".
- **Contact:** a forwarding address, contact@indicharts.com (Cloudflare Email Routing, set up by the owner in Launch), plus a "Report a data error" link to a GitHub issue form.
- **Home page:** a full designed hub is wanted but **deferred**. This release ships an interim short index built from approved parts.
- **About:** "IndiCharts is an independent project by Byangomaaa." Nothing else personal.
- **Earlier decisions that still bind:** the four approved designs and `docs/design-system.md` (Atlas, Ink and one red, poster share card); addresses from the wave 1 spec (2026-12-17); share images hybrid and link previews option C (2026-12-17); captions short, brand inside every picture (2026-12-18); ads per AdSense documentation, count follows content (2026-12-18); Assam and Haryana ranked (2026-12-21); budget card left out (2026-12-21).

## Facts found while designing (2026-12-22)

- `/data/observations/mospi-nas-state.csv` holds 435 rows per measure (`gsdp_current`, `gsdp_constant`, `pcnsdp_current`, `pcnsdp_constant`). Maharashtra GSDP: 46,22,138 crore in 2024-25 and 51,00,597 crore in 2025-26.
- `releases.csv` has a `published` column, which today holds the fetch date. The RBI and NITI publication dates are in their `.meta.yml` files (`published_or_updated`).
- RBI tables T19–T22 carry one note, under every table: "Jammu & Kashmir: Figures for 2011–12 to 2018–19 relate to the erstwhile State of Jammu & Kashmir (including present-day Ladakh)…" and the source line "National Statistics Office, Ministry of Statistics and Programme Implementation, Government of India."
- The RBI Handbook shows "-" for Assam and Haryana in 2025-26.
- The prototype rank rule is "the latest year in which every reporting state/UT has a value". With Assam and Haryana included, that is 2024-25 for 32 units today.
- The prototype HTML uses inline `style` attributes on map shapes (fills by quintile) and one inline script. Both break the Foundation security policy (`style-src 'self'; script-src 'self'`).
- The design system names the map's share target `/economy/gsdp/ranking/`, which is not in this release.
- `deploy-production` already deploys `indicharts-media` before `indicharts`.

## 1. How the pieces fit

```
/data tables ─┐
data/geo/india-states.json ─┼─► indicharts-pipeline facts ─► build/facts/*.json ─► astro build ─► finalize + checks ─► deploy
pipeline/manual/*/.meta.yml ┘      (Python: numbers, text)      (not committed)     (layout only)
```

**Step 1, facts (Python).** A new command, `indicharts-pipeline facts --out <dir>`, reads:
- the current values (`Store.live`, so withdrawn values never appear);
- `geography.csv`, `sources.csv`, `datasets.csv` and `indicators.csv`;
- `releases.csv` and the manual `.meta.yml` files;
- `data/corrections.csv`;
- the map outlines.

It writes one JSON file per page plus `site.json` (page list, sitemap dates, link graph). Each page file carries a `schema` version and everything the page states:
- the answer and the key figures;
- the trend, ranking and table rows, with ranks and growth;
- summary sentences;
- map shading class and label position per unit and measure;
- source lines, notes, the method block, the citation and the "Last updated" date;
- share card text, CSV rows, title, meta description and breadcrumbs.

Numbers are formatted in Python (Indian grouping, lakh crore, one decimal), so the page and the number-match test see the same strings.

**Step 2, pages (Astro).** Astro reads the facts files through one loader that checks each file against its schema. A missing field stops the build. Components place and style the text; they compute no figures.

**Step 3, finish.** These run on the built site:
- `finalize`;
- the existing `env-guard` and `budget`;
- the new `pages` checks (§6).

Then the existing deploy steps run.

**Code layout**

| Path | Contents |
|---|---|
| `pipeline/src/indicharts_pipeline/pages/` | `load.py` (reads /data into page inputs), `fmt.py` (number formats), `gsdp.py`, `ranking.py`, `calc.py`, `maplabels.py`, `summary.py`, `text.py` (source lines, notes, citation), `build.py` (writes the JSON) |
| `site/src/layouts/`, `site/src/components/` | Base layout, Masthead, Footer, Answer, Stand, IndiaMap, TrendChart, RankBars, DataTable, ShareStrip, CalcCard, MethodBlock, Citation, Related, AdSlot, ShareCard |
| `site/src/pages/` | `economy/gsdp/[state].astro`, `economy/richest-state.astro`, `economy/poorest-state.astro`, `tools/inflation-calculator.astro`, `index.astro`, the six site pages, `embed/index.astro`, sitemap, robots and llms endpoints |
| `site/src/strings/en.ts` | Interface text (labels, buttons, headings that are not data) |
| `site/src/styles/` | Tokens from `palettes.py` (INK), Atlas layout, components; light and dark |
| `site/public/js/` | `share.js` (ported from the prototype `iic.js`), `calc.js`, `sort.js`, `embed.js` |
| `data/geo/india-states.json` | Committed (un-ignored as a single file) |
| `data/corrections.csv` | `date, page, what_changed, reason`; written by hand through a pull request |

The prototypes stay as the visual reference, and their tests keep running in CI.

**When data changes.** A robot data update triggers the normal staging deploy, which re-runs the facts step. A new CPI month updates the calculator with no code change. A robot pull request runs the same build checks; if its data breaks a page, the pull request fails and nothing merges.

**Failure.** Any of the following stops the build, and the last good deploy stays live:
- a facts check fails (§6);
- an unknown name or a missing field;
- a schema mismatch.

## 2. Pages

**Shared layout.**
- Masthead.
- Footer, with:
  - "Charts and text: IndiCharts, CC BY 4.0";
  - "Data from official sources, as published. Not endorsed by any government body.";
  - links to About, Contact, Methodology, Corrections, Privacy, Terms.
- Light and dark themes follow `prefers-color-scheme`.
- Anek Latin, self-hosted, one preload.
- All styles are in CSS files. Map and chart fills use classes (`.g0`–`.g4`, `.gnd`, `.mine`), never `style` attributes.

| Page | Address | Built from | Ad slots |
|---|---|---|---|
| GDP of {State} × 32 | `/economy/gsdp/{state-slug}/` | `a_atlas.py` layout, `docs/design-system.md` "State page" order | 3 |
| Richest state in India | `/economy/richest-state/` | `r_rank.py`; switch: total GDP, income per person | 2 |
| Poorest state in India | `/economy/poorest-state/` | `r_rank.py`; switch: income per person (lowest first), NITI poverty share | 2 |
| Inflation calculator | `/tools/inflation-calculator/` | `t_calc.py`; two-way; result present in HTML; address keeps `amount`, `from`, `to` | 1 |
| Home (interim) | `/` | heading; three headline answers with figure and year; India map linking each state to its page; all 32 state pages as text links; calculator link | 1 |
| About, Contact, Methodology, Corrections, Privacy, Terms | `/about/`, `/contact/`, `/methodology/`, `/corrections/`, `/privacy/`, `/terms/` | text pages, text standard applies | 0 |

State slugs are the lowercase hyphenated state names (`maharashtra`, `jammu-and-kashmir`, `dadra-and-nagar-haveli-and-daman-and-diu`), generated once from `geography.csv` and kept in a committed slug list, so a later rename (e.g. Keralam) never changes a live address.

**Rules on every content page**
- **Ranks** use the latest year in which every state and UT in the ranking has a figure (2024-25 today, 32 units). A state without a figure in a year shows "—" and has no rank.
- **Assam and Haryana:**
  - Source line: "Source: RBI, Handbook of Statistics on Indian States 2025-26 (table 21), published 30 Nov 2026; compiled from National Statistics Office, MoSPI." The table number follows the measure.
  - Note: "Note: The source has no 2025-26 figure for {State}."
  - The RBI address is printed as text, never linked.
- **Jammu and Kashmir:** "Note: Figures for 2011-12 to 2018-19 relate to the former State of Jammu and Kashmir, including present-day Ladakh (RBI, Handbook of Statistics on Indian States 2025-26)."
- **No status labels** (provisional, advance, revised) in this release, since no source marks them.
- **"Last updated"** is the date of the newest release that changed any figure on the page. It appears in Source and method and as `dateModified`.
- **The map's share link** points to `/economy/richest-state/` until `/economy/gsdp/ranking/` exists. One setting in `text.py` holds the target.
- **Captions** are short ("Data: 2024-25. Source: MoSPI."). The brand sits inside every chart and map. Tables never scroll sideways.
- **Related questions** link only to pages in this release.

**Ad slots.** `AdSlot` renders a fixed-height box of 280 px with the "Advertisement" label and a dashed outline, on **staging only**. In a production build it renders nothing. There are at least 48 px between a share strip and the next ad label. Nothing above the answer.

**Scripts** are three deferred files loaded only where needed:
- `share.js`, about 29 KB, on every content page;
- `calc.js`, about 10 KB, on the calculator;
- `sort.js`, under 2 KB, on pages with a table.

The most a page loads is about 41 KB, under the 50 KB budget. The measure switch is CSS only (`:has()`).

**Site pages.** Claude drafts them in the text standard, and the owner reviews. Privacy and Terms are a plain-language starting point, not legal advice. Privacy covers:
- Cloudflare Web Analytics (cookieless);
- no personal data collected;
- the contact address;
- a placeholder section for Google's ad cookies, completed in Launch.

Methodology holds the full method text that the pages link to. Corrections lists `data/corrections.csv`, or "No corrections so far.", with both contact routes.

**Not in this release:** site search, Hindi, the full home hub, topic hubs, the budget projection card, and the per capita income and state-wise ranking pages (wave 1 remainder).

## 3. Share images, CSVs and embeds

**Build-time card.** One 1200×675 PNG per content page (35), plus one brand card shared by the home page and site pages. Each is the page's `og:image`, with `twitter:card` set to `summary_large_image`.
- `ShareCard` draws SVG from the facts file. `@resvg/resvg-js` (version pinned, font file passed in) converts it to PNG at build time.
- The **state card** follows the approved design.
- The **ranking card** and **calculator card** are new, in the same poster style; the owner reviews them on staging:
  - Ranking: "Richest state in India, 2024-25" (or "Poorest…"). The leader's figure, the top-5 bars with the leader red, the address and the credit.
  - Calculator: "₹100 in 2013 is worth ₹{X} in 2025 prices". The figure, a small value line by year, the address and the credit.

**Browser-drawn images** work as in the design system, through `share.js`. Nothing else is stored.

**CSVs.** One per table: 32 state tables, 2 ranking tables, 1 calculator table.
- Columns follow the design system (each value and each rank in its own column), plus `source` and `page` on every row.
- UTF-8, `\n` line ends, `.` decimal point, no thousands separators.
- "Copy CSV" builds the same text in the browser from the table.

**File names and hosting**
- Names carry the first 8 hex characters of the file's SHA-256: `cards/{page-id}.{hash}.png`, `csv/{page-id}.{hash}.csv`, `embed/{chart-id}.{hash}.svg`. All are built from `MEDIA_BASE` and cached as immutable.
- **Staging:** files go under `staging.indicharts.com/media/` (inside the staging Worker, behind Access).
- **Production:** files go to `media.indicharts.com`, deployed before the pages (already the order in `deploy-production`).
- **Keeping old files:** each production media build writes `manifest.json`, listing every file with its first-served and last-served dates. The next media deploy downloads the live manifest and the files it lists, and re-serves every file last served within the last 90 days. If the live manifest can't be fetched, the deploy fails rather than dropping old files. The first deploy has no manifest and starts fresh, only when the owner sets the repository variable `MEDIA_FIRST_DEPLOY=1`; with the variable still set and a live manifest present, the deploy fails.

**Embed.** One page, `/embed/?chart={chart-id}`.
- `embed.js` (about 2 KB) checks the id against `embed/index.json`, fetches that chart's SVG from `MEDIA_BASE` and inserts it, with the credit line and a link to the source page.
- The trend chart on each state page offers Embed (32 SVGs), as in the approved design.
- The embed code shown to readers is an `<iframe>` with fixed width and height, and the credit and link inside it.
- `/embed/` carries `noindex` and is left out of the sitemaps, so it never competes with the state pages in search.
- **Security headers:** `/embed/*` gets `frame-ancestors *` and `connect-src 'self' https://media.indicharts.com`. Every other path keeps `frame-ancestors 'none'`. Staging keeps its own `/media/` path and its Access lock.

## 4. Search engines and AI assistants

**Per page**
- **Title** with the data year:
  - `GDP of {State} {year}: ₹{x} lakh crore | IndiCharts`;
  - `Richest state in India by GDP and income per person, {year} | IndiCharts`;
  - `Poorest state in India by income per person and poverty, {year} | IndiCharts`;
  - `Inflation calculator India: value of the rupee, 2013 to {latest month} | IndiCharts`.
- **Meta description** taken from the answer sentence (at most 155 characters, cut at a word).
- **Canonical:** `https://indicharts.com{path}`, on staging and production alike. Staging stays locked and marked noindex.
- **Open Graph and X tags** point to the page's card.
- **Breadcrumbs**, visible and as `BreadcrumbList`: two levels (Home › page) until hub pages exist.
- **"Last updated"**, visible in Source and method, and as `dateModified`.

**Structured data**
- **Content pages** get `Dataset`:
  - `name`, `description`;
  - `creator`: the source organisation;
  - `temporalCoverage`, `spatialCoverage`;
  - `distribution`: our CSV, `encodingFormat` text/csv;
  - `isAccessibleForFree`, `creditText`, `dateModified`, `url`.

  - `license` (added 2026-12-27, see `docs/decisions.md`): a custom licence pointing to our Terms page, because
    MoSPI states no licence of its own.
- **All pages** get `BreadcrumbList`.
- **The home page** gets `Organization` (name, url, logo) and `WebSite`.
- **No FAQ markup.**

**Site files** (production values; staging keeps its Foundation values)
- **`robots.txt`:** `User-agent: *`, `Allow: /`, and the sitemap address. No AI crawler is blocked.
- **`sitemap-index.xml`** points to `sitemap-content.xml` (34 pages), `sitemap-tools.xml` (1) and `sitemap-site.xml` (7), each with `lastmod` from "Last updated".
- **`llms.txt`:** one paragraph on what IndiCharts is and where the data comes from, then sections "Economy" and "Tools", each listing its pages with a one-line answer.

**Internal links.**
- State pages link to the states ranked directly above and below, to both ranking pages and to the calculator.
- Ranking pages link to the leaders' state pages.
- The home page links to all 35 pages.
- The footer links to the site pages.
- No page is left without links to it (§6).

**Language.** Interface text is in `site/src/strings/en.ts`, and summary templates are in `summary.py`. `lang="en"` is set and there is no hreflang. `/hi/` stays reserved.

**Left for Launch:** Search Console, Bing Webmaster Tools, IndexNow, and the AdSense and consent domains in the security policy.

## 5. Text

Everything follows the text standard in `docs/design-system.md` and `tasks/lessons.md`:
- source and note forms, short captions, citations;
- no "we", no adjectives about ourselves, no prototype notes.

The design system's example note "2025-26 figures are advance estimates for 15 states" is replaced with a sourced example. Wording is fixed in the facts code, not in components, so one test sees all page text.

## 6. Checks

**Facts tests** (pytest, in the existing `tests` job)
- The prototype model tests, moved alongside the code they test.
- **Golden test:** with the prototype's input data, the new facts for Maharashtra, Assam, both ranking pages and the calculator equal the prototype figures, string for string.
- **Number match:** every number in the answer, summary, notes, card text and meta description of every page appears in that page's facts values, in the same format.
- **Quality gate**, per page, which stops the build if it fails:
  - a trend has at least 3 years;
  - a ranking has at least 5 units;
  - a summary has at least 3 page-specific facts;
  - no summary sentence appears word for word on another page;
  - every mandatory field is present.
- **Unit tests:**
  - formats (Indian grouping, lakh crore, the en dash in ranges);
  - rank year selection;
  - "Last updated";
  - the Assam, Haryana and J&K notes;
  - map label fit;
  - slug stability;
  - CSV columns.

**Page checks** (`pages`, a new required check; Node, on the built `site/dist` for staging and production)
- **Sections:** every content page has the answer, picture, chart, table, summary and Source and method, and exactly one H1.
- **Text standard:** the banned-phrase list (ported from `textstd.py`) over visible text.
- **Security policy:**
  - no `style` attribute;
  - no inline `<script>` except `application/ld+json`;
  - no `on*` handler attributes.
- **Links:** every internal `href` and `#fragment` resolves within `dist`; every media address resolves within the media build; no page except `/embed/` lacks inbound links. External links are not fetched.
- **Structured data:** every JSON-LD block parses and has the required fields listed in §4 for its type.
- **Browser:** Playwright with headless Chromium, on one page of each type (Maharashtra, Assam, richest, poorest, calculator, home):
  - no table is wider than its container at 360 px;
  - no page scrolls sideways at 360, 390 and 1280 px;
  - the red state is fully visible above an 84 px bottom band at 390 × 844 and 360 × 740;
  - full-page height is recorded.
- **Lighthouse,** mobile preset, best of 3 runs, on the same pages: LCP under 1.8 s and CLS under 0.05.
- **Screenshots** at 390 and 1280 px, with page heights, are saved as a CI artifact.

**Existing checks extended**
- `budget` covers every built page.
- `env-guard` fails a production build that contains an ad placeholder box, a `staging.indicharts.com` address, or a `/media/` path on the page host.

**Every new check is made to fail once on purpose** before part 3 is done, as in Foundation.

Adding `pages` to the required checks of `staging` and `main` is a branch-protection change. Claude shows the owner the exact change before making it.

## 7. Risks

| Risk | Handling |
|---|---|
| Porting the fact code changes a number | Golden test against the prototype; number-match test on every page |
| resvg renders text differently from the browser | Card uses the same font file; cards reviewed on staging; the PNG test checks size and that the file is not blank |
| Lighthouse is noisy in CI | Best of 3, simulated throttling, thresholds from CLAUDE.md; a failure is investigated, never retried until green |
| A 90-day media rule drops a file a social site still shows | A file stays 90 days after it was last served, which exceeds known preview caches (LinkedIn about 7 days); the deploy fails rather than drops files if the manifest is missing |
| The CSS `:has()` switch is unsupported in an old browser | The default measure shows correctly without `:has()`; only switching is lost |
| Privacy and Terms are not legal advice | Plain-language drafts; the owner reviews; marked for review again before AdSense |

## 8. Owner steps

1. Review the spec, then the plan.
2. Approve the branch-protection change that adds `pages` (Claude shows it).
3. Review all pages, the two new card designs, the interim home page and the site page texts on staging, using `docs/review/<date>.md`.
4. Merge the release pull request into `main`.

Email Routing for contact@ is set up in Launch.

## 9. Done when

- All 35 content pages, the home page, the six site pages and the embed page build from `/data` on staging and match the approved designs.
- Share cards, CSVs and embed SVGs are served from staging `/media/`, and from `media.indicharts.com` after the owner's merge.
- Every check in §6 is green, and each new check was shown to fail once.
- The Lighthouse figures and page heights are recorded in `tasks/todo.md`.
- The owner has reviewed the pages and merged into `main`. Production is still locked.
- `docs/design-system.md`, `docs/decisions.md`, `docs/licences/india-boundaries.md`, `docs/runbook.md` and CLAUDE.md "Current status" are updated.

## Out of scope

- AdSense code, ads.txt, the consent message, Search Console, Bing, IndexNow and unlocking production (part 4).
- The full home hub, topic hubs, site search, Hindi, the budget projection card.
- Wave 1 remainder pages and wave 2.
- Any change to the data pipeline except the new `facts` command and `data/corrections.csv`.
