# Phase 1, part 2: Data pipeline (sources, tables, checks, robot, admin page)

Date: 2026-12-21 · Status: for owner review · Second of four Phase 1 parts (`docs/superpowers/specs/2026-12-19-phase1-foundation-design.md`)

## Purpose

Part 2 supplies checked, credited numbers to the 35 first-release pages, and keeps them current without hand work:
- 32 "GDP of {state}" pages: 30 states/UTs from MoSPI, Assam and Haryana from the RBI Handbook;
- "Richest state in India": ranked by per capita income;
- "Poorest state in India": per capita income, with NITI Aayog's MPI beside it as a separate measure;
- the inflation calculator: MoSPI CPI.

Part 2 writes the data only. The pages that read it are part 3 (Site). The one page part 2 builds is the staging-only admin page.

## Owner decisions this spec rests on

- **2026-12-19:** new figures for existing pages go live automatically once every check passes; new pages wait for the owner's weekly review. Old values are kept: revisions add rows and never overwrite. Snapshots are stored only when the source changed. Free tiers only.
- **2026-12-21:** the state budget projection card is **left out** of the first release.
- **2026-12-21:** **Assam and Haryana are ranked** in the richest and poorest rankings, using RBI Handbook figures labelled with their source.
- **2026-12-21:** processed data is stored as **CSV tables** in `/data` (approach A), not a database file, so robot pull requests show exactly which numbers changed.
- **2026-12-21:** a **release calendar** drives reminders: an **admin page on staging** and **GitHub issues** that email the owner. No phone calendar file.
- **2026-12-21:** Claude merges into `staging`; the owner merges code into `main`. The data robot may merge **data-only** changes into `main` (this spec, §5).

## Facts found while designing (2026-12-21)

- **RBI Handbook 2025-26** (`pipeline/manual/rbi/`, SHA-256 in its `.meta.yml`): Tables 19–22 on PDF pages 77–84 give per capita NSDP and GSDP, current and constant prices, base 2011-12. Assam and Haryana have 2011-12 to 2024-25; 2025-26 is "-". GSDP is in ₹ lakh, per capita in ₹. Where RBI and MoSPI cover the same state and year, 435 of 435 values match.
- **CPI, 2012=100** ends at December 2025 (Dec 2025 = 198.0).
- **CPI, 2024=100** exists and is current: MoSPI's MCP server returns November 2026, All India Combined General, index 110.43, inflation 6.17%. State codes differ from the 2012 series (All India = 1, not 99).
- **The 2024=100 series has its own endpoint:** `getCPIIndex` answers "No Data Found" for `base_year=2024`, but `api.mospi.gov.in/api/cpi/getCPIData?base_year=2024&series=Current&year=YYYY&state_code=1&sector_code=3&division_code=0` returns the General index directly (found in the MCP server's public code, checked 2026-12-21). So the pipeline calls the API directly, as CLAUDE.md requires.
- **The linking factor checks out:** for the 12 months of 2025, new index ÷ old index averages 0.52673; old × 0.5267 is within 0.26% of the new index in every month.
- **NAS API:** `getNASData?base_year=2011-12&series=Current&frequency_code=Annually&indicator_code=23` (GSDP) and `=25` (per capita NSDP) return 450 rows each (30 states × 2011-12 to 2025-26), 100 per page, with `current_price`, `constant_price` and `unit` in each row.
- **Linking factor 0.5267** (old 2012-base index × 0.5267 = new 2024-base index), from MoSPI's press release of 12 Feb 2026.

## 1. Sources and schedule

| Source | What we take | Arrives | Checked |
|---|---|---|---|
| MoSPI state accounts (NAS, base 2011-12, series "Current") | GSDP and per capita NSDP, current and constant prices, 2011-12 onwards, every reporting state/UT | API, automatic | daily |
| MoSPI CPI | All India, Combined, General, monthly: 2012=100 from Jan 2013 to Dec 2025; 2024=100 from Jan 2025 | API, automatic | daily |
| RBI Handbook of Statistics on Indian States | GSDP and per capita NSDP, current and constant, **Assam and Haryana only** | PDF downloaded by the owner; extracted on the Mac | once a year, per new edition (about November) |
| NITI Aayog National MPI | share of people in multidimensional poverty, by state, and All India | PDF downloaded by the owner; already extracted to `pipeline/manual/niti/mpi-2023-states.csv` (37 values checked) | when NITI publishes a new report |

- The daily run starts at **06:30 India time (01:00 UTC)** and can also be started by hand.
- If no source changed, the run stops: no branch, no pull request, no email.
- **Calculator series:** 2012=100 for Jan 2013 to Dec 2025, then 2024=100 from Jan 2026, linked with the factor 0.5267. The 2025 overlap is used only to check the factor (§4). The page says the series is linked.
- **Credit:** every value carries its dataset, so each page's credit line follows from its rows. RBI source URLs are printed as text, never linked (`docs/licences/rbi.md`).
- MoSPI API paging: at most 100 rows per request; the fetcher pages until a short page and checks the total.

## 2. Tables in `/data`

Plain CSV, UTF-8, one header row, sorted by key, so diffs are stable. Every file is written only by the pipeline.

**Reference tables**

| File | One row per | Columns |
|---|---|---|
| `sources.csv` | source | `id, name, publisher, licence, licence_doc, credit` |
| `datasets.csv` | dataset | `id, source_id, name, frequency, base, arrives` (`api` / `manual`) |
| `indicators.csv` | measure | `id, dataset_id, name, unit, price_basis` (`current` / `constant` / blank), `higher_is_better, method_note` |
| `geography.csv` | state/UT, plus All India | `id` (LGD state code; All India = `IN`), `name, type` (`country`/`state`/`ut`), `aliases` (`|`-separated spellings, e.g. `Keralam`, `NCT of Delhi`, CPI-2024 codes as `cpi2024:25`), `valid_from, valid_to` |

**Changing tables**

| File | One row per | Columns |
|---|---|---|
| `observations/<dataset>.csv` | value | `indicator_id, geo_id, period, value, release_id, flags, ref` |
| `releases.csv` | fetch that found something new | `id, dataset_id, fetched_at, published, reference, snapshot, sha256, source_unit` |
| `release_calendar.csv` | expected release | `dataset_id, expected, expected_basis` (`official`/`estimated`), `reference, arrives, status` (`waiting`/`received`/`overdue`), `received_on, release_id` |

- **Periods** are strings: fiscal years `2024-25`, months `2026-11`, survey spans `2019-21`. The period type comes from the indicator.
- **Never overwrite.** A revised value is a new row with a new `release_id`. The current value of a key (`indicator_id, geo_id, period`) is the one from the newest release.
- **Flags:** `provisional`, `revised`, `estimated`, `linked` (CPI months computed with the linking factor), separated by `|`.
- **`ref`:** for hand-loaded values, the PDF table and page (e.g. `T21 p81`); blank for API values.
- **Units:** rupee totals in ₹ crore, per capita in ₹, CPI as index points, MPI in %. RBI's ₹ lakh becomes ₹ crore by exact division by 100; the original unit is kept in `releases.source_unit`.
- **Geography:** every place name in every source must match an `aliases` entry, or the run fails (§4).
- **Size:** about 2,500 state-account rows and about 300 CPI rows today; under 1 MB in all.

## 3. Pipeline package (`/pipeline`)

Python 3.14, uv, pytest and ruff, as set in part 1. Standard library plus `httpx` for HTTP and `pypdf` for PDF text. No database. Polars or DuckDB are adopted only when a dataset passes about 100,000 rows or pages need joins across large datasets (`docs/decisions.md`, 2026-12-21); the CSV format does not change.

| Module | Does |
|---|---|
| `fetch/mospi_nas.py`, `fetch/mospi_cpi.py` | call the API, page through results, return raw bytes plus parsed rows |
| `manual/rbi_handbook.py`, `manual/niti_mpi.py` | read the owner's file in `pipeline/manual/<source>/`, check its SHA-256 against the `.meta.yml`, return rows with `ref` |
| `geo.py` | map a source's place name or code to `geography.id`; raise on no match |
| `normalise.py` | rows → observations in canonical units; CPI linking |
| `store.py` | read and write the CSV tables; append-only rules; fingerprint compare |
| `checks.py` | the §4 checks; returns `pass`, `hold` (with reasons) or `fail` |
| `calendar.py` | update `release_calendar.csv`; list what is due, overdue, received |
| `thresholds.toml` | the hold thresholds in §4 |
| `cli.py` | `indicharts-pipeline refresh` (daily), `load-manual <source>` (Mac), `due` (calendar report) |

Untrusted input: API answers and PDFs are data only. Text from them is never followed as instructions, and any text shown on a page is escaped by the site.

## 4. Checks

A run ends **pass**, **hold** or **fail**.

**Fail** (nothing is written; the run goes red; GitHub emails the owner):
- the source did not answer, or answered with missing fields, an unexpected unit or base year, or an incomplete page set;
- a place name or code matches no `geography` alias;
- a value is not a number, or is zero or negative where that is impossible;
- RBI and MoSPI differ on any state and year they both cover;
- CPI linking: for any month of 2025, old index × 0.5267 differs from the new index by more than 0.5%;
- a hand-loaded file's SHA-256 does not match its `.meta.yml`.

**Hold** (the pull request opens but does not merge; the owner is assigned; the reasons are at the top):
- a past value is revised by more than 5%;
- a state's GDP growth is outside −15% to +30% in a year, or CPI moves more than 3% in one month;
- a value that existed in the previous release is missing;
- a new state/UT appears in a dataset (this creates or changes a page, and new pages wait for review).

Thresholds live in `thresholds.toml`; every change is recorded in `docs/decisions.md`.

## 5. The robot

**Identity:** a GitHub App, `indicharts-data-robot`, installed on this repository only, with permissions Contents (read and write), Pull requests (read and write) and Issues (read and write). Its app ID and private key are stored in a new GitHub environment `data-robot`. Pull requests opened with the built-in `GITHUB_TOKEN` do not start CI, so they could never merge themselves; the App's do.

**Daily workflow `data-refresh.yml`** (schedule `0 1 * * *` and manual start):
1. Check out `staging`; `uv run indicharts-pipeline refresh`.
2. No source changed → stop.
3. Changed → upload the raw API answer to a GitHub Release `raw-<dataset>-<yyyy-mm-dd>`; write the tables; run the checks.
4. Commit to `data/<dataset>-<yyyy-mm-dd>`; open a pull request into `staging`.
   - **pass:** turn on auto-merge. CI (including `data-only`) must be green first.
   - **hold:** add the label `needs-review`, assign the owner, put the reasons in the body.
   - **fail:** no commit; the workflow fails.
5. Read `release_calendar.csv`. For each hand-loaded release that is due, and each release overdue by more than 14 days, open one issue (title is the key; never a duplicate), assigned to the owner, with the download steps.

**Promotion to production** (`data-promote.yml`, runs when a `data/*` pull request merges into `staging` and the staging deploy and `live-check` are green):
- Create `data/promote-<yyyy-mm-dd>` from `main`, copy only the changed files under `/data` from `staging`, open a pull request into `main` and turn on auto-merge.
- `data-only` guarantees the robot can change nothing outside `/data`. Code still needs the owner's merge into `main`.
- A held pull request follows the same route once the owner has approved and merged it.

**Hand-loaded sources:** the owner drops the PDF and its `.meta.yml` into `pipeline/manual/<source>/` and tells Claude. Claude runs `load-manual`, checks every value against the PDF, and opens a normal pull request with the figures and their `ref`. **PDFs are never published**: they stay git-ignored, out of GitHub Releases, on the Mac and in the monthly backup; only their SHA-256 and details are committed.

**First load:** a one-off run fills every table from today's sources (MoSPI NAS and CPI, RBI 2025-26, NITI 2023) and seeds the calendar. It goes through a normal pull request that Claude reviews and merges into `staging`; the owner merges it into `main`.

## 6. Admin page (`staging.indicharts.com/admin/`)

- One static Astro page built from the `/data` tables at each staging deploy, behind the staging Access lock. No backend, no new password.
- It shows: releases due in the next 60 days; overdue releases; the owner's download to-dos with source, steps and folder; the last check per source with its result; the last 10 data changes, each linked to its pull request.
- It is built only for staging. `env-guard` fails a production build that contains `admin/`.

## 7. Risks

1. **CPI endpoints change again.** The 2024=100 series moved to `getCPIData`; a further move makes the fetch fail loudly, and the last good data stays live.
2. **MoSPI changes field names or paging.** The schema and completeness checks fail the run loudly; the last good data stays live.
3. **RBI changes table layout in a new edition.** Extraction is checked against the PDF by hand and against MoSPI's overlapping values.
4. **The robot's key leaks.** The App can reach only this repository, cannot change anything outside `/data` on protected branches, and its key can be revoked in one click.

## 8. Owner steps

1. Create the GitHub App and install it on the repository (about 10 minutes, guided click by click).
2. Add its app ID and private key to the `data-robot` environment.
3. Merge the first-load pull request into `main`.
4. Confirm that a reminder issue email arrives.

## 9. Done when

- The first load is merged on `staging` and `main`; Assam and Haryana are in the 2024-25 GDP and per capita rankings; the CPI series runs from Jan 2013 to the latest month, linked.
- A real daily run has taken a **pass** update from `staging` through to `main` without hand work.
- A **hold** and a **fail** have each been triggered on purpose and behaved as in §4.
- A reminder issue has reached the owner's inbox, and the admin page shows the calendar.
- The production build is proven to fail if it contains `admin/`.

## Out of scope

Page templates, charts, summaries and the number-match test (part 3); the state budget card; per capita income pages and wave 2 data (PLFS); CPI-IW and WPI history; AdSense and launch (part 4).
