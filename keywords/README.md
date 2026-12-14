# Keywords

Quarterly loop (CLAUDE.md §8): generate candidates → owner gets search volumes from Google Keyword Planner → we score and pick the first cluster.

## This round: `2026-10/`

- `candidates-all.csv`: every candidate with its topic, page type, indicator, place, data source and `data_status` (`ready` = we have the data and the licence; `licence_check` = data exists but the source still needs a licence record).
- `planner-upload.csv`: a `Keyword` header row, then the same 1,300 keywords, one per line. **This is the file to upload.**

Regenerate with `python keywords/generate_candidates.py 2026-10`.

## Owner steps (about 15 minutes)

1. Go to **ads.google.com** → Tools → Planning → **Keyword Planner**. (A free Google Ads account is enough; you can skip creating a campaign. Without ad spend, volumes show as ranges like "1K–10K". That's fine.)
2. Choose **"Get search volume and forecasts"**.
3. Click **"Upload a file"** and choose `planner-upload.csv`.
4. Before submitting, set:
   - **Location:** India
   - **Language:** English
   - **Search network:** Google
   - **Date range:** last 12 months
5. Open the **"Historical metrics"** tab (not Forecasts) → **Download keyword ideas** → **CSV**.
6. Save the download in `keywords/2026-10/planner-export/` (any file names). If you're unsure where, just tell me where you saved them.

If Planner rejects the file or shows fewer keywords than uploaded, tell me the number it accepted and I'll split it into smaller files.

## Round 2: `2026-12/` (fresh patterns + worldwide)

`planner-upload.csv` has 1,429 keywords: 686 new ones and the 743 from 2026-10 that showed demand.
- **New patterns:** years and units ("gdp of bihar 2025", "in dollars"), superlatives ("poorest state"), "how many" questions, "what is" explainers, money then vs now ("value of 100 rupees in 1990", "dollar to inr in 2000"), India vs world, trade hot topics, release months, new topics, and district probes.
- **Not repeated:** the 2026-10 keywords that had no demand.
- `candidates-all.csv` tags every keyword with its pattern, source and `data_status`. `weak_data` means we could only answer with old (2011) data.

Regenerate with `python keywords/generate_expansion.py 2026-12`.

**Owner steps.** Same as round 1, but upload the file **twice**, changing only the location:
1. **Location: India.** Download **Historical metrics** as CSV and save it as `2026-12/planner-export/india.csv`.
2. **Location: remove India, so it reads "All locations".** Download and save as `2026-12/planner-export/worldwide.csv`.

Keep Language = English, Network = Google, Date range = last 12 months.

**Done 2026-12-14:** one run came back (`planner-export/keyword-stats-2026-12-14.csv`, probably All locations). Its ranges match round 1 (India) for 712 of 743 repeat keywords, so a second run isn't needed. Volumes merged into `volumes.csv`; findings in `docs/seo-opportunity.md`.

## What happens next

We import the exports, score `priority = demand × winnability × data quality` (winnability from checking who ranks on page one, plus the boosts and penalties in CLAUDE.md §8), group by topic, and propose the first cluster of 50–100 pages for approval.

## Round 3: `2026-12-dgi/` (data.gov.in data mine)

500 new keywords for the query families the data.gov.in catalogue unlocks (`docs/data-inventory.md` B7):
- mandi prices (229, including Hinglish "mandi bhav" phrasings)
- LGD district, tehsil and block lists (95)
- MGNREGA and its replacement VB-G RAM G (60)
- crime (25)
- air quality history (24)
- MSME (22)
- road accidents (19)
- tourism (11)
- smaller live series (11)
- reservoirs (4)

Dropped after the competition check (`serp-check.csv`): "{dam} water level" and live "{city} aqi".

Nothing already tested in rounds 1–2 is repeated. Regenerate with `python keywords/generate_datagovin.py`.

**Owner steps:** same as before, **one run with Location = India** (Language English, last 12 months). Save the Historical metrics CSV in `2026-12-dgi/planner-export/`.
