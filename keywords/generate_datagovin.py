"""Round 3 keyword candidates (2026-12-dgi): query families unlocked by data.gov.in series found in the
2026-12-14 catalogue snapshot (data/raw/data-gov-in/catalogue/2026-12-14/).

Each family maps to a data.gov.in resource (GODL licence: ready once credited). Keywords already tested in
rounds 2026-10 and 2026-12 are not repeated.

Usage: python keywords/generate_datagovin.py
Outputs in keywords/2026-12-dgi/: candidates-all.csv, planner-upload.csv
"""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "2026-12-dgi")

STATES = ["andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh", "goa", "gujarat", "haryana",
          "himachal pradesh", "jharkhand", "karnataka", "kerala", "madhya pradesh", "maharashtra", "manipur",
          "meghalaya", "mizoram", "nagaland", "odisha", "punjab", "rajasthan", "sikkim", "tamil nadu", "telangana",
          "tripura", "uttar pradesh", "uttarakhand", "west bengal", "delhi", "jammu and kashmir", "ladakh",
          "puducherry"]
BIG = ["andhra pradesh", "assam", "bihar", "chhattisgarh", "gujarat", "haryana", "jharkhand", "karnataka",
       "kerala", "madhya pradesh", "maharashtra", "odisha", "punjab", "rajasthan", "tamil nadu", "telangana",
       "uttar pradesh", "west bengal"]

MANDI = "data.gov.in: Agmarknet daily mandi prices (9ef84268)"
LGD = "data.gov.in: LGD districts/sub-districts/villages (37231365, f17a1608)"
CWC = "data.gov.in: CWC daily reservoir levels (1fc2148c) - lags ~8 months"
AQI = "data.gov.in: CPCB real-time AQI (3b01bcb8) - live, needs our own archive for history"
NCRB = "data.gov.in: NCRB Crime in India tables (MHA batch 2026)"
MORTH = "data.gov.in: MoRTH road accident tables (2026 batch)"
TOUR = "data.gov.in: India Tourism Statistics tables (2026 batch)"
NREGA = "data.gov.in: District-wise MGNREGA at a glance (ee03643a)"
MSME = "data.gov.in: Udyam district-wise MSME registrations (f8cd85a1)"
FDI = "data.gov.in: DPIIT FDI equity inflows (e1c37ff8)"
PPAC = "data.gov.in: PPAC monthly production/consumption"
FCI = "data.gov.in: FCI daily stock position (60eed46c)"

rows = []


def add(k, pattern, family, page_type, geo, source, note=""):
    rows.append(dict(keyword=re.sub(r"\s+", " ", k.lower()).strip(), pattern=pattern, family=family,
                     page_type=page_type, geo=geo, source=source, data_status="ready (GODL)", note=note,
                     round="2026-12-dgi"))


# ---- 1. Mandi prices (live daily) ----
# Commodities searched as "{x} price today / rate / mandi bhav"; Hinglish names where commonly typed.
CROPS = ["onion", "potato", "tomato", "wheat", "paddy", "dhan", "soybean", "cotton", "kapas", "mustard", "sarso",
         "chana", "gram", "tur", "arhar", "moong", "urad", "maize", "makka", "groundnut", "mungfali", "jeera",
         "garlic", "lahsun", "ginger", "turmeric", "haldi", "red chilli", "coriander", "dhaniya", "bajra", "jowar",
         "castor seed", "guar seed", "methi", "isabgol", "copra", "coconut", "apple", "banana", "pomegranate",
         "cauliflower", "green chilli", "brinjal", "cabbage", "lemon", "rice", "basmati rice", "sesame", "til"]
for c in CROPS:
    add(f"{c} price today", "{crop} price today", "mandi", "metric", "india", MANDI)
    add(f"{c} mandi bhav", "{crop} mandi bhav", "mandi", "metric", "india", MANDI)
    add(f"{c} rate today", "{crop} rate today", "mandi", "metric", "india", MANDI)
for c, sts in {"onion": ["maharashtra", "karnataka", "madhya pradesh", "gujarat"],
               "cotton": ["gujarat", "maharashtra", "telangana", "rajasthan"],
               "soybean": ["madhya pradesh", "maharashtra", "rajasthan"],
               "wheat": ["uttar pradesh", "madhya pradesh", "rajasthan", "punjab"],
               "mustard": ["rajasthan", "haryana", "madhya pradesh"],
               "chana": ["madhya pradesh", "rajasthan", "maharashtra"],
               "paddy": ["punjab", "haryana", "chhattisgarh", "telangana"],
               "groundnut": ["gujarat", "rajasthan", "andhra pradesh"],
               "tomato": ["karnataka", "andhra pradesh", "maharashtra"],
               "jeera": ["gujarat", "rajasthan"], "turmeric": ["telangana", "maharashtra", "tamil nadu"]}.items():
    for s in sts:
        add(f"{c} price in {s}", "{crop} price in {state}", "mandi", "metric", s, MANDI)
for m, c in [("lasalgaon", "onion"), ("pimpalgaon", "onion"), ("azadpur mandi", "tomato"), ("unjha", "jeera"),
             ("rajkot", "cotton"), ("indore", "soybean"), ("neemuch", "garlic"), ("kota", "soybean"),
             ("gondal", "groundnut"), ("nizamabad", "turmeric"), ("guntur", "red chilli"), ("bikaner", "guar seed"),
             ("kolar", "tomato"), ("vashi", "onion"), ("khanna", "paddy"), ("karnal", "paddy"),
             ("ujjain", "soybean"), ("akola", "cotton"), ("sangli", "turmeric"), ("mandsaur", "garlic")]:
    add(f"{m} mandi bhav today", "{market} mandi bhav today", "mandi", "metric", m, MANDI)
    add(f"{m} {c} price today", "{market} {crop} price today", "mandi", "metric", m, MANDI)
for k in ["mandi bhav today", "aaj ka mandi bhav", "mandi rate today", "agmarknet", "apmc market price today",
          "sabji mandi rate today", "vegetable price today", "today mandi rate list"]:
    add(k, "mandi headline", "mandi", "hub", "india", MANDI)

# ---- 2. LGD: districts, sub-districts, villages ----
for s in STATES:
    add(f"list of districts in {s}", "list of districts in {state}", "lgd", "ranking", s, LGD)
for s in BIG:
    add(f"how many tehsils in {s}", "how many tehsils in {state}", "lgd", "metric", s, LGD)
    add(f"how many blocks in {s}", "how many blocks in {state}", "lgd", "metric", s, LGD)
    add(f"new districts in {s}", "new districts in {state}", "lgd", "metric", s, LGD)
for k in ["list of districts in india", "total districts in india 2026", "new districts in india",
          "how many tehsils in india", "how many blocks in india", "how many gram panchayats in india",
          "largest district in india", "smallest district in india", "number of districts in each state"]:
    add(k, "lgd national", "lgd", "ranking", "india", LGD)

# ---- 3. Reservoirs (CWC; data lags ~8 months -> history, not 'today') ----
DAMS = ["sardar sarovar", "bhakra", "tehri", "hirakud", "nagarjuna sagar", "srisailam", "tungabhadra",
        "almatti", "ukai", "indira sagar", "idukki", "harangi", "hemavathi", "ujani", "pong", "gandhi sagar",
        "rihand", "bisalpur", "sriram sagar", "vaigai", "periyar", "koyna", "jayakwadi", "bhadra"]
# '{dam} dam water level' and 'dam water level today' dropped: today intent, feed lags ~8 months (score 1).
for k in ["reservoir levels in india", "water storage in dams in india",
          "cwc reservoir bulletin", "largest dams in india by capacity"]:
    add(k, "reservoir national", "reservoir", "hub", "india", CWC)

# ---- 4. Air quality (live; history needs our own archive) ----
CITIES = ["delhi", "mumbai", "kolkata", "chennai", "bangalore", "hyderabad", "pune", "ahmedabad", "lucknow",
          "patna", "jaipur", "kanpur", "gurgaon", "noida", "ghaziabad", "faridabad", "chandigarh", "varanasi"]
for c in CITIES:
    # '{city} aqi' dropped: live intent owned by AQI apps and Google's AQI card (score 1).
    add(f"{c} aqi history", "{city} aqi history", "aqi", "metric", c, AQI)
for k in ["most polluted city in india", "cleanest city in india aqi", "aqi india today",
          "delhi aqi last year", "delhi aqi november 2026", "air quality index of indian cities"]:
    add(k, "aqi national", "aqi", "ranking", "india", AQI)

# ---- 5. Crime (NCRB; sensitive topic, CLAUDE.md section 12) ----
METROS = ["delhi", "mumbai", "bangalore", "kolkata", "chennai", "hyderabad", "pune", "ahmedabad", "jaipur",
          "lucknow", "kanpur", "patna", "indore", "nagpur", "surat"]
for c in METROS:
    add(f"crime rate in {c}", "crime rate in {city}", "crime", "metric", c, NCRB, "sensitive")
for k in ["safest city in india", "safest state in india", "cyber crime cases in india", "crime against women in india",
          "ncrb report 2024", "ncrb data", "crime in india report", "murder rate in india",
          "crime rate by state in india", "cyber crime in india statistics", "crime against senior citizens in india"]:
    add(k, "crime national", "crime", "ranking", "india", NCRB, "sensitive")

# ---- 6. Road accidents (MoRTH) ----
for k in ["road accidents in india 2024", "road accident statistics india", "most accident prone state in india",
          "road accident deaths by state", "helmet related deaths in india", "deaths due to overspeeding in india",
          "national highway accidents in india", "road accidents by city in india", "two wheeler accident deaths india",
          "road accident report 2024 morth"]:
    add(k, "road accidents national", "road-safety", "ranking", "india", MORTH, "sensitive")
for c in METROS[:10]:
    add(f"road accidents in {c}", "road accidents in {city}", "road-safety", "metric", c, MORTH, "sensitive")

# ---- 7. Tourism statistics ----
for k in ["foreign tourist arrivals in india 2025", "india tourism statistics 2025", "most visited monument in india",
          "top source countries of tourists to india", "indians travelling abroad statistics",
          "foreign exchange earnings from tourism india", "domestic tourist visits by state",
          "most visited state by foreign tourists", "india rank in international tourist arrivals",
          "taj mahal visitors per year", "nri arrivals in india"]:
    add(k, "tourism national", "tourism", "ranking", "india", TOUR)

# ---- 8. MGNREGA (district-wise, monthly) ----
for s in STATES:
    add(f"mgnrega wage rate in {s}", "mgnrega wage rate in {state}", "mgnrega", "metric", s, NREGA)
for s in BIG:
    add(f"vb g ram g wage rate in {s}", "vb g ram g wage rate in {state}", "mgnrega", "metric", s, NREGA,
        "MGNREGA repealed 1 Jul 2026; check the feed continues under VB-G RAM G")
for k in ["vb g ram g", "vb g ram g wage rate", "vb g ram g wage rate 2026-27", "vb g ram g 125 days",
          "mgnrega wage rate 2026-27", "nrega wage rate", "mgnrega wage rate state wise",
          "mgnrega average days of employment", "mgnrega budget 2026-27", "mgnrega person days"]:
    add(k, "mgnrega national", "mgnrega", "ranking", "india", NREGA)

# ---- 9. MSME (Udyam, district-wise) ----
for s in BIG:
    add(f"number of msme in {s}", "number of msme in {state}", "msme", "metric", s, MSME)
for k in ["number of msme in india", "state wise msme registration", "udyam registration statistics",
          "district wise msme in india"]:
    add(k, "msme national", "msme", "ranking", "india", MSME)

# ---- 10. Smaller live series ----
for k, src in [("fdi in india 2025", FDI), ("fdi in india sector wise", FDI), ("fdi inflow in india by year", FDI),
               ("fdi equity inflows", FDI), ("petrol consumption in india 2026", PPAC),
               ("diesel consumption in india 2026", PPAC), ("india crude oil production 2026", PPAC),
               ("fci wheat stock", FCI), ("fci rice stock", FCI), ("fci stock position", FCI),
               ("wheat stock in india", FCI)]:
    add(k, "live series", "live-series", "metric", "india", src)

# ---- Clean and drop anything already tested ----
tested = set()
for p in ["2026-10/candidates-all.csv", "2026-12/candidates-all.csv"]:
    fp = os.path.join(HERE, p)
    if os.path.exists(fp):
        tested |= {r["keyword"] for r in csv.DictReader(open(fp))}
seen, final, dropped = set(), [], 0
for r in rows:
    k = r["keyword"]
    if len(k.split()) > 10 or len(k) > 80 or re.search(r"[^a-z0-9 \-]", k) or k in seen or k in tested:
        dropped += 1
        continue
    seen.add(k)
    final.append(r)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "candidates-all.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(final[0].keys()))
    w.writeheader()
    w.writerows(final)
with open(os.path.join(OUT, "planner-upload.csv"), "w", newline="") as fh:
    fh.write("Keyword\n" + "\n".join(r["keyword"] for r in final) + "\n")
print(f"{len(final)} keywords written; dropped {dropped} (duplicates or already tested)")
