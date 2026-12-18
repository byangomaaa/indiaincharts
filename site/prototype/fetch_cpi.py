"""Fetch all-India CPI (Combined, General, 2012=100) from the MoSPI API.

Writes data/raw/prototype/cpi-2012-combined-general.json (git-ignored).
Fails loudly on a missing month or a non-numeric value. A year with no rows
(the API says "No Data Found") is skipped, not treated as an error.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.request

API = ("https://api.mospi.gov.in/api/cpi/getCPIIndex?base_year=2012&series=Current"
       "&year={year}&state_code=99&sector_code=3&group_code=0&limit=50&Format=JSON")
UA = "IndiaInCharts-prototype"
YEARS = range(2013, 2027)
MONTHS = {m: i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"], start=1)}

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data/raw/prototype/cpi-2012-combined-general.json")


def fetch_year(year):
    req = urllib.request.Request(API.format(year=year), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status != 200:
            raise SystemExit(f"BLOCKED: HTTP {r.status} for {year}")
        body = json.loads(r.read().decode("utf-8"))
    rows = body.get("data")
    if not isinstance(rows, list):
        raise SystemExit(f"BLOCKED: unexpected response for {year}: {body!r}"[:500])
    return rows


def parse(year, rows, months):
    for row in rows:
        if row.get("sector") != "Combined" or row.get("group") != "General":
            continue
        if row.get("state") != "All India":
            continue
        month = MONTHS.get(str(row.get("month", "")).strip())
        if month is None:
            raise SystemExit(f"Unknown month name in {year}: {row.get('month')!r}")
        raw = str(row.get("index", "")).strip()
        if not re.fullmatch(r"\d+(\.\d+)?", raw):
            raise SystemExit(f"Non-numeric index for {year}-{month:02d}: {raw!r}")
        key = f"{year}-{month:02d}"
        value = float(raw)
        if key in months and months[key] != value:
            raise SystemExit(f"Conflicting values for {key}: {months[key]} vs {value}")
        months[key] = value


def main():
    months = {}
    for i, year in enumerate(YEARS):
        if i:
            time.sleep(1)
        rows = fetch_year(year)
        if not rows:
            print(f"{year}: no rows (skipped)")
            continue
        parse(year, rows, months)

    if not months:
        raise SystemExit("BLOCKED: no CPI rows returned for any year")

    keys = sorted(months)
    first, last = keys[0], keys[-1]
    expected = []
    y, m = int(first[:4]), int(first[5:])
    while f"{y}-{m:02d}" <= last:
        expected.append(f"{y}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    missing = [k for k in expected if k not in months]
    if missing:
        raise SystemExit(f"Missing months between {first} and {last}: {missing[:12]}")

    payload = {
        "fetched": datetime.date.today().isoformat(),
        "source": "MoSPI eSankhyiki CPI, Combined, General, All India (api.mospi.gov.in getCPIIndex)",
        "base": "2012=100",
        "series": [[k, months[k]] for k in keys],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(payload, fh, indent=1)
    print(f"{len(keys)} months, {first} to {last}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    sys.exit(main())
