# Survey of India boundary file (owner download)

Product **OVSF/1M/7**, "Administrative Boundary Database for entire country up to district level with HQ" (1:1M, shapefile, free).

1. Open https://onlinemaps.surveyofindia.gov.in → Quick Access → Administrative Boundary Database → OVSF/1M/7 → Download.
2. Tick the Privacy Policy box, type the CAPTCHA, download the ZIP.
3. Take two screenshots: the download page and the cart's "Terms and Conditions". Put them in `data/raw/licence-evidence/2026-12-16/survey-of-india/` (git-ignored).
4. Drop the ZIP here, unchanged, with a note `<zip name>.meta.yml` (see `../README.md`), licence `docs/licences/india-boundaries.md`.

The shapefile and anything derived at full detail stay out of git (`.gitignore`); the terms forbid sharing the data. Only the simplified map drawn on pages is published.

Processing: `python pipeline/geo/india_map.py <state .shp> <name field> data/geo/india-states.json`, then rebuild the prototypes.
