"""Snapshot the data.gov.in catalogue (resource list), newest updates first.

Discovery only: lists datasets (title, ministry, sector, dates, field names), not their data.
Uses the official API with our key, one request at a time with a pause between pages.

Usage: python pipeline/discovery/datagovin_catalogue.py [cutoff YYYY-MM-DD] [--all]   (default 2025-06-01)
By default, Rajya Sabha answer tables are excluded: they are ~90% of recent uploads and are one-off
snapshots (Parliament replies), not recurring series. Pass --all to include them.
Needs DATA_GOV_IN_API_KEY in the environment (.env).
Writes data/raw/data-gov-in/catalogue/<today>/catalogue.jsonl  (one slim record per resource)
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
CUTOFF = ARGS[0] if ARGS else "2025-06-01"
EXCLUDE_PARLIAMENT = "--all" not in sys.argv
KEY = os.environ["DATA_GOV_IN_API_KEY"]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data", "raw", "data-gov-in", "catalogue", date.today().isoformat())
UA = "IndiaInCharts-data-pipeline/0.1 (catalogue discovery)"
LIMIT, PAUSE = 1000, 2.0


def page(offset):
    q = urllib.parse.urlencode({
        "format": "json", "notfilters[source]": "visualize.data.gov.in", "filters[active]": "1",
        "sort[updated]": "desc", "offset": offset, "limit": LIMIT, "api-key": KEY}
        | ({"notfilters[org]": "Rajya Sabha"} if EXCLUDE_PARLIAMENT else {}))
    req = urllib.request.Request(f"https://api.data.gov.in/lists?{q}", headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # transient network errors: back off and retry
            if attempt == 3:
                raise
            print(f"  retry {attempt + 1} at offset {offset}: {e}", flush=True)
            time.sleep(10 * (attempt + 1))


def slim(r):
    return {k: r.get(k) for k in ("index_name", "title", "desc", "org_type", "org", "sector", "source",
                                  "catalog_uuid", "created_date", "updated_date")} | {
        "fields": [f.get("name") for f in r.get("field") or []]}


os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, "catalogue.jsonl")
n, offset, total = 0, 0, None
with open(path, "w") as fh:
    while True:
        d = page(offset)
        total = total or d.get("total")
        recs = d.get("records") or []
        if not recs:
            break
        for r in recs:
            fh.write(json.dumps(slim(r), ensure_ascii=False) + "\n")
        n += len(recs)
        last = recs[-1]["updated_date"][:10]
        print(f"offset {offset}: +{len(recs)} (total {n}/{total}), oldest update on page {last}", flush=True)
        if last < CUTOFF:
            break
        offset += LIMIT
        time.sleep(PAUSE)
print(f"saved {n} records to {path} at {datetime.now(timezone.utc).isoformat()}")
