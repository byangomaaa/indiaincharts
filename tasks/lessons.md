# Lessons

## 2026-12-14: Check competition at page level before proposing what to build

**What happened:** I proposed clusters and traffic estimates from search volume plus a quick look at who ranks. The owner asked whether we had really considered competition. We had not looked at the ranking pages themselves, real Google India results, or how strong the competing sites are.

**Rules:**
- Before recommending pages to build, tear down the top-ranking pages: what they show, data freshness, page speed, structured data, and site strength from a measured signal.
- Say up front that the search tool is US-based. Ask the owner for a Google India check on the queries that decide the plan.
- Present traffic figures as a ceiling built on stated assumptions, never as a forecast, and say what a new domain can realistically win in its first 6–12 months.

## 2026-12-15: The scratchpad is not durable

**What happened:** subagent teardown notes and the Tranco list were written to the session scratchpad. A restart wiped it before the results were merged, and one finished report had to be rewritten from the agent's memory.

**Rules:**
- Anything a later step depends on (subagent reports, downloaded reference lists) goes in the repo: notes under `docs/`, downloads under the git-ignored `data/raw/<source>/<date>/`.
- Use the scratchpad only for throwaway files that can be rebuilt in seconds.

## 2026-12-16: Apply standing owner decisions to new sources

**What happened:** the licence checks for state budgets and the Labour Bureau ended with "send permission emails" as a launch gate. The owner had already decided on 2026-10-07 that government data is usable with credit and that written permission does not gate launch. The owner sees the site as not commercial use of the data: it is free, and ads are on the site, not on sold data.

**Rules:**
- Before writing a licence-check conclusion, re-read the owner's licence decisions in `docs/decisions.md` and apply them to the new source.
- Record the terms' exact wording for the record, but treat "ask permission" clauses as covered by the credit-only rule. Don't propose permission emails as a blocker; mention one only if a source forbids reuse outright.
- Still flag hard limits that credit can't satisfy: logins, CAPTCHAs, microdata, or terms that ban reuse.

## 2026-12-17: Colour must be authored, not defaulted

- **What happened:** the owner called the Atlas colours "AI slop": cool grey page, medium blue, ochre accent. That is the statistical average of AI-made web pages.
- **Rule:** before showing a design, compare its palette against the default AI look (Tailwind blues/indigos, slate greys, white or cool-grey grounds). Take colours from a named real source (materials, pigments, print), use a tinted ground, and give the strongest colour a region (for example the masthead), not scattered accents.
- **Rule:** run the dataviz validator on chart series **and** map ramps (`--ordinal`) in both themes before presenting, and check the palette against nearby publishers' colours.

## 2026-12-17: Don't overstate what design does for SEO or AdSense

- **What happened:** I wrote that a different map per state "helps against thin template pages". The owner took it to mean pages must look different to be monetised. Thin-content and scaled-content judgments are about what each page says, not how it looks.
- **Rule:** when claiming a search or ad-policy effect, name the actual policy and what it judges. Vary pages by their data (page-specific facts, conditional charts), never by decoration.


## 2026-12-17: Check desktop height and white space, not just overflow

- **What happened:** the owner saw "a lot of white space". The sidebar spanned 30 grid rows with 44 px gaps, which added about 1,300 px of empty page on desktop. My checks tested overflow and errors, never the page height or the gaps.
- **Rule:** in every visual check, record the full page height at desktop and phone sizes and look at full-page screenshots for empty bands. A sidebar spans `grid-row: 1 / span 2`, never a long span.

## 2026-12-17: Improve a feature the owner wants instead of cutting it

- **What happened:** the critique suggested replacing four share bars with one on the card. The owner wants sharing on every picture and asked for something friendlier instead.
- **Rule:** when a review says a feature the owner asked for is too heavy, offer lighter and more distinctive versions of it first, and propose removing it only as one option among those.

## 2026-12-17: Captions, sources and method notes in the professional register

- **What happened:** the owner asked that captions, citations and method text read like the best data publishers (Our World in Data, ONS, FT, Reuters graphics), not like an AI explaining itself. The Atlas page had chatty helper text: "Figures you may see", conversational asides, long "why" paragraphs, prototype notes in the body.
- **Rules:**
  - A source line has a fixed form: "Source: {publisher}, {dataset} ({base/edition}), {release}." A note line: "Note: {fact}." No adjectives, no reassurance, no "we".
  - Captions name what is shown, the unit and the period, nothing else.
  - Method text is short labelled facts: Coverage, Base year, Prices, Revisions. The full methodology lives on one methodology page and is linked.
  - Citation uses a standard format (author, year, title, URL, accessed date), with no surrounding explanation.
  - Before showing a page, read every caption and note aloud; cut anything a statistics office would not print.

## 2026-12-18 — Captions under charts: short, not complete
- **Correction:** the owner found the chart captions too informative ("Updated …", "Next update …", the full dataset name, release, base year and licence under every chart).
- **Rule:** a caption under a chart carries only the data period ("Data: 2025-26") and the short source ("Source: MoSPI"; map: "Boundaries: Survey of India"). The full citation, the update date, the next update and the licence go once, in the page's source-and-method block, and in the share image's credit line.
- **Rule:** the brand sits inside every chart and map (in free space), not only in the share images, so a screenshot or a crop still carries it.
- **Rule:** no horizontal scrolling for tables of up to ~6 columns on phones; merge the rank into the value cell before allowing a scroller.

## 2026-12-19 — Check the domain before the brand goes on anything

The working name "IndiaInCharts" was on every prototype page and share image, but indiaincharts.com was already taken and indiaincharts.in is blocked by the .in registry. Rule: before a name appears in designs, check with an RDAP/WHOIS lookup that the .com (and any planned country domain) is free, and record the result in `docs/decisions.md`.

## 2026-12-20 — Owner set-up guides: one step at a time, click by click

The owner found the Cloudflare and GitHub set-up list too short to follow ("be more detailed in your guidelines"). Rule: when the owner does something in a dashboard, guide **one step at a time**. Say which button to click, what the next screen shows, what to type or choose, and how to tell the step is done. Then wait for the owner (or a screenshot) before the next step. Keep the short list only as a map, never as the instructions.

## 2026-12-22 — Data status labels come from the source, never from us

- **What happened:** I listed "provisional labels for the latest NAS years" as a site task. The owner: a year is provisional only if the source document marks it so. Neither the MoSPI API (no status field) nor the RBI Handbook tables T19–T22 mark any year as provisional, advance or revised.
- **Rule:** a status label (provisional, advance estimate, revised, quick estimate) appears only where the source marks that value, and the page cites where. Never infer a status from a year being the latest, or from general knowledge of how an agency revises.

## 2026-12-23 — Keeping the Mac awake: on while working, off when finished

- **What happened:** I stopped caffeinate when the work paused, then restarted it for new work without saying so. The owner asked whether it had been stopped, then made clear that was only a question: caffeinate may run while I work.
- **Rule:** run caffeinate while working and stop it by its process id when the work is finished, even when finished means waiting on the owner. Say when it is started and when it is stopped, so the owner never has to ask.

## 2026-12-27 — Charts must need no statistics words, and links must go where the page's topic says

- **What happened:** the first income page compared Bihar with "the median of 32". The owner: not understandable. Its map also led to GDP pages, and the only link between the two Bihar pages was at the very foot.
- **Rule:** compare with things a reader knows (neighbours, the highest, the lowest), and state the finding in everyday words. No "median" or similar in headings, charts or summaries. A map or chart about one measure links to pages about that measure or not at all. Pages about the same state link to each other near the top.

## 2026-12-27 — Show the search effect of a release before asking for the merge

- **What happened:** I asked the owner to merge a structured-data change without saying what it does to search. The owner: the site runs on SEO, so think whether a suggestion could harm it.
- **Rule:** before asking for a merge into `main`, build production from the exact release and compare every page, the sitemaps, `robots.txt` and `llms.txt` with the live site. Say what Google will see change, and what the change will and will not do for rankings. After the deploy, compare again; allow about a minute for Cloudflare to serve the new version everywhere.

## 2026-12-27 — This repository is public: check what a note reveals before committing it

- **What happened:** the marketing plan and research notes were about to be committed. They hold plans and owner preferences that readers of a public repository do not need.
- **Rule:** before adding a new kind of document, ask whether it may be public. Plans, owner preferences and personal details stay out of the repository.

## 2026-12-27 — A dated claim about a source needs a check date

- **What happened:** the state pages said the new-base state series "are not yet published". It became wrong when states began publishing, and nothing watched for it.
- **Rule:** when a page says something does not exist yet, name who has not published it, and make the data robot check for it.
