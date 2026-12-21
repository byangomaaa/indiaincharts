"""Summarise a data.gov.in catalogue snapshot into dataset families (discovery only).

Usage: python pipeline/discovery/datagovin_summarise.py data/raw/data-gov-in/catalogue/<date>/catalogue.jsonl
Writes next to the input:
  families.csv   one row per title family: resources, ministry, sectors, geo level, recurring vs one-off,
                 first created, last updated, example titles
"""
import collections
import csv
import json
import os
import re
import sys

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(SRC), "families.csv")

STATES = ("andhra pradesh|arunachal pradesh|assam|bihar|chhattisgarh|goa|gujarat|haryana|himachal pradesh|"
          "jharkhand|karnataka|kerala|madhya pradesh|maharashtra|manipur|meghalaya|mizoram|nagaland|odisha|orissa|"
          "punjab|rajasthan|sikkim|tamil nadu|telangana|tripura|uttar pradesh|uttarakhand|west bengal|delhi|"
          "jammu and kashmir|jammu & kashmir|ladakh|puducherry|pondicherry|chandigarh|andaman and nicobar islands|"
          "andaman & nicobar islands|lakshadweep|dadra and nagar haveli|daman and diu")
MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec"
PARL = re.compile(r"lok sabha|rajya sabha|unstarred|starred question|session|reply to", re.I)


def stem(title):
    t = title.lower()
    t = re.sub(r"\(.*?\)", " ", t)                      # bracketed qualifiers
    t = re.sub(rf"\b({STATES})\b", "{state}", t)
    t = re.sub(rf"\b({MONTHS})\b", "{month}", t)
    t = re.sub(r"\b(19|20)\d\d(-\d{2,4})?\b", "{year}", t)
    t = re.sub(r"\d+", "#", t)
    t = re.sub(r"[^a-z{}# ]+", " ", t)
    t = re.sub(r"\b(from|to|as on|upto|up to|till|during|for|the|of|in|and)\b", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(\{year\} ?)+", "{year} ", t).strip()
    return t[:120]


def geo(rec):
    text = (rec["title"] + " " + " ".join(rec.get("fields") or [])).lower()
    if re.search(r"district|tehsil|block|taluk|village", text):
        return "district+"
    if re.search(r"market|centre|center|city|station|mandi", text):
        return "city/market"
    if re.search(r"state|ut\b|union territor", text):
        return "state"
    return "national/other"


fam = collections.defaultdict(list)
for line in open(SRC):
    r = json.loads(line)
    fam[stem(r["title"])].append(r)

rows = []
for s, rs in fam.items():
    orgs = collections.Counter(((r.get("org") or [""])[0]).split("|")[0] for r in rs)
    secs = collections.Counter(x for r in rs for x in (r.get("sector") or []))
    created = min(r["created_date"] or "" for r in rs)[:10]
    updated = max(r["updated_date"] or "" for r in rs)[:10]
    parl = sum(1 for r in rs if any("Sabha" in o for o in (r.get("org") or []))
               or PARL.search((r.get("desc") or "") + " " + r["title"]))
    # recurring: an older resource still being updated, or many dated releases of the same table
    recurring = any((r["updated_date"] or "")[:7] > (r["created_date"] or "")[:7] for r in rs) or len(rs) >= 6
    rows.append(dict(
        family=s, resources=len(rs), ministry=orgs.most_common(1)[0][0] if orgs else "",
        sectors="; ".join(x for x, _ in secs.most_common(3)), geo=collections.Counter(geo(r) for r in rs).most_common(1)[0][0],
        parliament_share=round(parl / len(rs), 2), recurring=recurring, first_created=created, last_updated=updated,
        example_titles=" || ".join(sorted({r["title"] for r in rs})[:3])[:400],
        example_id=rs[0]["index_name"]))
rows.sort(key=lambda r: -r["resources"])
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"{sum(r['resources'] for r in rows)} resources -> {len(rows)} families; written {OUT}")
