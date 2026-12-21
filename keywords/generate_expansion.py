"""Round 2 keyword candidates (2026-12): fresh query patterns + the 2026-10 keywords that showed demand.

Why a second round: 2026-10 tested phrasings we generated from our own datasets. This round tests how
people actually phrase statistics searches (years, units, superlatives, "how many", "what is",
India-vs-world, then-vs-now money value), adds topics we have or can get data for, and probes
district-level and global demand. Keywords already tested in 2026-10 are not repeated, except the
ones with demand, which are kept so the worldwide run covers them too.

Usage: python keywords/generate_expansion.py 2026-12
Outputs in keywords/<run>/:
  candidates-all.csv   keyword, pattern, topic, page_type, geo, source, data_status, round
  planner-upload.csv   header "Keyword", then one keyword per line (upload to Keyword Planner)

data_status: ready (data inventoried + licence recorded) | licence_check (source known, licence
record needed) | new_source (not yet inventoried) | weak_data (we can only answer with old data).
"""
import csv
import os
import re
import sys

RUN = sys.argv[1] if len(sys.argv) > 1 else "2026-12"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, RUN)

STATES = [
    "andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh", "goa", "gujarat",
    "haryana", "himachal pradesh", "jharkhand", "karnataka", "kerala", "madhya pradesh",
    "maharashtra", "manipur", "meghalaya", "mizoram", "nagaland", "odisha", "punjab", "rajasthan",
    "sikkim", "tamil nadu", "telangana", "tripura", "uttar pradesh", "uttarakhand", "west bengal",
]
UTS = ["delhi", "jammu and kashmir", "ladakh", "puducherry", "chandigarh",
       "andaman and nicobar islands", "lakshadweep", "dadra and nagar haveli and daman and diu"]
GEOS = STATES + UTS
BIG = ["andhra pradesh", "assam", "bihar", "chhattisgarh", "gujarat", "haryana", "jharkhand",
       "karnataka", "kerala", "madhya pradesh", "maharashtra", "odisha", "punjab", "rajasthan",
       "tamil nadu", "telangana", "uttar pradesh", "west bengal", "delhi"]
TOP10 = ["maharashtra", "tamil nadu", "uttar pradesh", "karnataka", "gujarat", "west bengal",
         "rajasthan", "telangana", "andhra pradesh", "kerala"]
# District probe: big-city districts, mid-size and small/remote ones, to see whether district demand exists.
DISTRICTS = [
    "pune", "thane", "nashik", "nagpur", "lucknow", "kanpur", "agra", "varanasi", "prayagraj",
    "gorakhpur", "patna", "gaya", "muzaffarpur", "jaipur", "jodhpur", "udaipur", "indore", "bhopal",
    "gwalior", "ahmedabad", "surat", "vadodara", "rajkot", "howrah", "mysuru", "coimbatore",
    "madurai", "warangal", "visakhapatnam", "guntur", "ernakulam", "thiruvananthapuram", "kozhikode",
    "ludhiana", "amritsar", "dehradun", "ranchi", "raipur", "cuttack", "banaskantha", "barmer",
    "sitapur", "araria", "nuh", "kamrup",
]
CITIES = ["mumbai", "delhi", "bangalore", "hyderabad", "chennai", "kolkata", "pune", "ahmedabad"]
# Countries for India-vs-world comparisons (international data = new source: World Bank/IMF).
PEERS = ["china", "pakistan", "usa", "japan", "bangladesh", "uk", "germany", "indonesia"]
TRADE_PARTNERS = ["usa", "china", "russia", "uae", "saudi arabia", "uk", "germany", "japan",
                  "bangladesh", "singapore", "australia", "netherlands"]
# DGCI&S commodity probes (HS chapters/headings exist in TradeStat).
COMMODITIES = ["smartphone", "iphone", "rice", "basmati rice", "pharma", "gold", "crude oil",
               "electronics", "diamond", "steel", "coal", "edible oil", "defence", "tea", "coffee",
               "sugar", "wheat", "onion", "seafood", "textile"]
YEARS_PAST = [1950, 1960, 1970, 1980, 1990, 2000, 2005, 2010, 2014, 2015, 2020]
FY = ["2025-26", "2024-25"]
RECENT_MONTHS = ["october 2026", "november 2026", "september 2026"]

rows = []


def add(keyword, pattern, topic, page_type, geo, source, status):
    kw = re.sub(r"\s+", " ", keyword.lower()).strip()
    rows.append(dict(keyword=kw, pattern=pattern, topic=topic, page_type=page_type, geo=geo,
                     source=source, data_status=status, round="2026-12"))


NAS, PLFS, CPI = "MoSPI NAS", "MoSPI PLFS", "MoSPI CPI"

# ---------- 1. Year- and unit-qualified state economy (proven head pattern, new phrasings) ----------
for g in BIG:
    add(f"gdp of {g} 2025", "gdp of {state} {year}", "economy", "metric", g, NAS, "ready")
    add(f"{g} gdp 2025-26", "{state} gdp {fy}", "economy", "metric", g, NAS, "ready")
    add(f"per capita income of {g} 2025", "per capita income of {state} {year}", "economy", "metric", g, NAS, "ready")
    add(f"{g} economy", "{state} economy", "economy", "profile", g, NAS, "ready")
for g in TOP10:
    add(f"{g} gdp in dollars", "{state} gdp in dollars", "economy", "metric", g, NAS, "ready")
    add(f"{g} gdp in lakh crore", "{state} gdp in lakh crore", "economy", "metric", g, NAS, "ready")
    add(f"{g} gdp compared to countries", "{state} gdp vs countries", "economy", "comparison", g, NAS + " + World Bank", "new_source")
    add(f"{g} gdp growth rate 2025-26", "{state} gdp growth {fy}", "economy", "metric", g, NAS, "ready")

# ---------- 2. Superlatives and "state wise" lists (curation playbook) ----------
SUPER = [
    # (keyword, topic, source, status)
    ("poorest state in india", "economy", NAS, "ready"),
    ("top 10 richest states in india", "economy", NAS, "ready"),
    ("top 10 richest states in india by gdp", "economy", NAS, "ready"),
    ("largest economy state in india", "economy", NAS, "ready"),
    ("fastest growing state economy in india", "economy", NAS, "ready"),
    ("highest per capita income state in india", "economy", NAS, "ready"),
    ("lowest per capita income state in india", "economy", NAS, "ready"),
    ("state wise gdp of india 2025", "economy", NAS, "ready"),
    ("state wise gsdp 2024-25", "economy", NAS, "ready"),
    ("state wise per capita income 2024-25", "economy", NAS, "ready"),
    ("top 10 states by gdp", "economy", NAS, "ready"),
    ("state with lowest unemployment rate in india", "labour", PLFS, "ready"),
    ("state with highest unemployment rate in india", "labour", PLFS, "ready"),
    ("state wise unemployment rate 2025", "labour", PLFS, "ready"),
    ("state with highest inflation in india", "prices", CPI, "ready"),
    ("state wise inflation rate 2026", "prices", CPI, "ready"),
    ("most literate state in india", "population", "MoSPI NSS / Census 2011", "licence_check"),
    ("least literate state in india", "population", "MoSPI NSS / Census 2011", "licence_check"),
    ("lowest literacy rate state in india", "population", "MoSPI NSS / Census 2011", "licence_check"),
    ("state wise literacy rate in india", "population", "MoSPI NSS / Census 2011", "licence_check"),
    ("state with highest sex ratio in india", "population", "Census 2011 / NFHS", "licence_check"),
    ("lowest sex ratio state in india", "population", "Census 2011 / NFHS", "licence_check"),
    ("smallest state in india by population", "population", "Census 2011 / projections", "licence_check"),
    ("least populated state in india", "population", "Census 2011 / projections", "licence_check"),
    ("state wise population of india 2026", "population", "Census 2011 / projections", "licence_check"),
    ("most populated district in india", "population", "Census 2011", "licence_check"),
    ("least populated district in india", "population", "Census 2011", "licence_check"),
    ("highest literacy rate district in india", "population", "Census 2011", "licence_check"),
    ("largest district in india by area", "population", "Census 2011", "licence_check"),
    ("state with highest gst collection", "tax", "GSTN / data.gov.in", "licence_check"),
    ("state wise gst collection 2025-26", "tax", "GSTN / data.gov.in", "licence_check"),
    ("state with highest solar power capacity", "energy", "MoSPI MNRE", "ready"),
    ("state with highest renewable energy capacity", "energy", "MoSPI MNRE", "ready"),
    ("highest electricity consumption state in india", "energy", "CEA", "licence_check"),
    ("state wise per capita electricity consumption 2025", "energy", "CEA", "licence_check"),
    ("state with most electric vehicles in india", "vehicles", "Vahan", "licence_check"),
    ("state wise ev sales 2025", "vehicles", "Vahan", "licence_check"),
    ("state with most vehicles in india", "vehicles", "Vahan / MoRTH", "licence_check"),
    ("most indebted state in india", "state-finance", "RBI State Finances", "licence_check"),
    ("state wise debt to gsdp ratio", "state-finance", "RBI State Finances", "licence_check"),
    ("state wise debt of india", "state-finance", "RBI State Finances", "licence_check"),
    ("most visited state in india by tourists", "tourism", "Ministry of Tourism", "licence_check"),
    ("state wise foreign tourist arrivals", "tourism", "Ministry of Tourism", "licence_check"),
    ("largest milk producing state in india", "agriculture", "DAHD", "licence_check"),
    ("largest egg producing state in india", "agriculture", "DAHD", "licence_check"),
    ("largest fish producing state in india", "agriculture", "DAHD", "licence_check"),
    ("state with highest forest cover in india", "environment", "FSI ISFR / MoSPI ENVSTATS", "licence_check"),
    ("state with highest rainfall in india", "environment", "IMD", "licence_check"),
    ("state with highest fertility rate in india", "health", "MoSPI NFHS", "ready"),
    ("state with highest infant mortality rate", "health", "SRS / MoSPI NFHS", "licence_check"),
    ("state with highest life expectancy in india", "health", "SRS", "licence_check"),
    ("state wise internet users in india", "digital", "MoSPI NSS80 / TRAI", "ready"),
    ("state with highest internet penetration", "digital", "MoSPI NSS80 / TRAI", "ready"),
    ("state wise number of schools in india", "education", "MoSPI UDISE+", "ready"),
    ("state wise number of colleges in india", "education", "MoSPI AISHE", "ready"),
    ("state with most universities in india", "education", "MoSPI AISHE", "ready"),
    ("state wise number of districts in india", "geography", "LGD", "licence_check"),
    ("state with most districts in india", "geography", "LGD", "licence_check"),
    ("state wise road accident deaths 2023", "road-safety", "MoRTH", "licence_check"),
    ("state wise mpce 2023-24", "consumption", "MoSPI HCES", "ready"),
    ("state wise poverty rate in india", "poverty", "NITI Aayog MPI", "licence_check"),
    ("state wise crime rate in india", "crime", "NCRB", "licence_check"),
]
for k, t, s, st in SUPER:
    add(k, "superlative / state wise list", t, "ranking", "india", s, st)

# ---------- 3. "How many" counts (GK intent) ----------
for g in GEOS:
    add(f"how many districts in {g}", "how many districts in {state}", "geography", "metric", g, "LGD", "licence_check")
for g in BIG:
    add(f"how many villages in {g}", "how many villages in {state}", "geography", "metric", g, "LGD / Census 2011", "licence_check")
for k, t, s, st in [
    ("how many districts in india", "geography", "LGD", "licence_check"),
    ("how many villages in india", "geography", "LGD / Census 2011", "licence_check"),
    ("how many schools in india", "education", "MoSPI UDISE+", "ready"),
    ("how many government schools in india", "education", "MoSPI UDISE+", "ready"),
    ("how many colleges in india", "education", "MoSPI AISHE", "ready"),
    ("how many universities in india", "education", "MoSPI AISHE", "ready"),
    ("how many teachers in india", "education", "MoSPI UDISE+", "ready"),
    ("how many petrol pumps in india", "fuel", "PPAC", "ready"),
    ("how many lpg connections in india", "fuel", "PPAC", "ready"),
    ("how many vehicles in india", "vehicles", "Vahan / MoRTH", "licence_check"),
    ("how many electric vehicles in india", "vehicles", "Vahan", "licence_check"),
    ("how many internet users in india", "digital", "MoSPI NSS80 / TRAI", "ready"),
    ("how many smartphone users in india", "digital", "MoSPI NSS80 / TRAI", "ready"),
    ("how many people are unemployed in india", "labour", PLFS, "ready"),
    ("how many people work in agriculture in india", "labour", PLFS, "ready"),
    ("how many factories in india", "industry", "MoSPI ASI", "ready"),
    ("how many msme in india", "industry", "MoSPI ASUSE / Udyam", "ready"),
    ("how many tourists visit india every year", "tourism", "Ministry of Tourism", "licence_check"),
    ("how many road accidents in india per year", "road-safety", "MoRTH", "licence_check"),
]:
    add(k, "how many {thing} in india", t, "metric", "india", s, st)

# ---------- 4. Glossary / explainer (AI-citation friendly) ----------
for k, t in [
    ("what is gsdp", "economy"), ("gdp vs gsdp", "economy"), ("what is per capita income", "economy"),
    ("difference between gdp and gva", "economy"), ("how is gdp calculated in india", "economy"),
    ("what is nominal gdp and real gdp", "economy"), ("gdp base year india", "economy"),
    ("what is cpi inflation", "prices"), ("difference between cpi and wpi", "prices"),
    ("what is core inflation", "prices"), ("cpi base year 2024", "prices"),
    ("what is plfs", "labour"), ("how is unemployment rate calculated in india", "labour"),
    ("what is labour force participation rate", "labour"), ("what is iip", "industry"),
    ("what is mpce", "consumption"), ("what is sex ratio", "population"),
    ("what is total fertility rate", "health"), ("what is trade deficit", "trade"),
    ("what is current account deficit", "trade"),
]:
    add(k, "glossary: what is {term}", t, "glossary", "india", "MoSPI methodology notes", "ready")

# ---------- 5. Money then vs now / exchange-rate history (conversions playbook, link magnets) ----------
for y in YEARS_PAST:
    add(f"value of 100 rupees in {y}", "value of 100 rupees in {year}", "prices", "tool", "india", CPI + " (linked series)", "ready")
    add(f"dollar to inr in {y}", "dollar to inr in {year}", "trade", "tool", "india", "MoSPI RBI (exchange rates)", "ready")
    add(f"petrol price in {y}", "petrol price in {year}", "fuel", "metric", "india", "PPAC", "ready")
for k, t, s, st in [
    ("rupee value calculator", "prices", CPI, "ready"),
    ("money value calculator india", "prices", CPI, "ready"),
    ("value of rupee over time", "prices", CPI, "ready"),
    ("real salary calculator india", "prices", CPI, "ready"),
    ("salary hike vs inflation calculator", "prices", CPI, "ready"),
    ("purchasing power of rupee", "prices", CPI, "ready"),
    ("1 lakh in 2000 worth today", "prices", CPI, "ready"),
    ("rupee vs dollar history", "trade", "MoSPI RBI (exchange rates)", "ready"),
    ("rupee dollar exchange rate history", "trade", "MoSPI RBI (exchange rates)", "ready"),
    ("rupee all time low", "trade", "MoSPI RBI (exchange rates)", "ready"),
    ("petrol price history in india", "fuel", "PPAC", "ready"),
    ("petrol price last 10 years", "fuel", "PPAC", "ready"),
    ("cost inflation index", "tax", "CBDT notifications", "licence_check"),
    ("cost inflation index 2025-26", "tax", "CBDT notifications", "licence_check"),
    ("cost inflation index table", "tax", "CBDT notifications", "licence_check"),
    ("cpi index india", "prices", CPI, "ready"),
    ("cpi index numbers table", "prices", CPI, "ready"),
]:
    add(k, "then-vs-now / tool", t, "tool", "india", s, st)

# ---------- 6. India vs world (global angle; needs international source) ----------
for c in PEERS:
    add(f"india vs {c} gdp", "india vs {country} gdp", "economy", "comparison", "india", NAS + " + World Bank", "new_source")
for k in ["india gdp rank in world", "india gdp per capita", "india gdp per capita rank",
          "india gdp in trillion dollars", "india gdp in usd", "india economy size",
          "india economy ranking", "india 4th largest economy", "india gdp 2030",
          "indian states compared to countries", "if indian states were countries",
          "india vs china population", "india population rank in world",
          "india inflation vs other countries", "india unemployment rate vs world"]:
    add(k, "india vs world", "economy", "comparison", "india", NAS + " + World Bank", "new_source")

# ---------- 7. Trade: hot topics with global interest (DGCI&S country x commodity) ----------
for c in TRADE_PARTNERS:
    add(f"india {c} trade deficit", "india {country} trade deficit", "trade", "metric", c, "DGCI&S TradeStat", "ready")
for m in COMMODITIES:
    add(f"india {m} exports", "india {commodity} exports", "trade", "metric", "india", "DGCI&S TradeStat", "ready")
for k in ["india oil imports from russia", "india russian oil imports 2026", "india crude oil imports by country",
          "india gold imports 2026", "india largest trading partner", "india top trading partners",
          "india top 10 export products", "india top import products", "india trade deficit 2025-26",
          "india exports 2025-26", "india us trade 2026", "india exports to us after tariff",
          "india trade data", "india merchandise exports", "india services exports"]:
    add(k, "trade headline", "trade", "metric", "india", "DGCI&S TradeStat / MoSPI RBI", "ready")

# ---------- 8. Release-day queries (monthly/quarterly) ----------
for mth in RECENT_MONTHS:
    for k, s in [(f"cpi inflation {mth}", CPI), (f"wpi inflation {mth}", "MoSPI WPI"),
                 (f"iip {mth}", "MoSPI IIP"), (f"india trade deficit {mth}", "DGCI&S TradeStat"),
                 (f"gst collection {mth}", "GSTN"), (f"unemployment rate {mth} plfs", PLFS)]:
        add(k, "{release} {month year}", "release", "release", "india", s,
            "licence_check" if s == "GSTN" else "ready")
for k, s in [("india gdp q2 2026-27", NAS), ("gdp q2 fy27", NAS), ("india gdp q1 2026-27", NAS),
             ("latest inflation rate in india", CPI), ("latest gdp growth rate india", NAS),
             ("iip data latest", "MoSPI IIP"), ("wpi inflation latest", "MoSPI WPI"),
             ("food inflation india 2026", CPI), ("core sector growth", "Office of Economic Adviser"),
             ("eight core industries index", "Office of Economic Adviser"),
             ("gst collection 2025-26", "GSTN"), ("plfs monthly bulletin 2026", PLFS)]:
    add(k, "release headline", "release", "release", "india", s,
        "licence_check" if s in ("GSTN", "Office of Economic Adviser") else "ready")

# ---------- 9. New topics at state level (data inventoried; test demand) ----------
for g in BIG:
    add(f"{g} debt", "{state} debt", "state-finance", "metric", g, "RBI State Finances", "licence_check")
    add(f"population of {g} 2026", "population of {state} {year}", "population", "metric", g, "Census 2011 / projections", "licence_check")
    add(f"fertility rate in {g}", "fertility rate in {state}", "health", "metric", g, "MoSPI NFHS", "ready")
    add(f"internet users in {g}", "internet users in {state}", "digital", "metric", g, "MoSPI NSS80 / TRAI", "ready")
    add(f"{g} tourism statistics", "{state} tourism statistics", "tourism", "metric", g, "Ministry of Tourism", "licence_check")
    add(f"monthly per capita expenditure {g}", "mpce {state}", "consumption", "metric", g, "MoSPI HCES", "ready")
    add(f"crime rate in {g}", "crime rate in {state}", "crime", "metric", g, "NCRB", "licence_check")
for g in [s for s in GEOS if s not in BIG]:
    add(f"population of {g} 2026", "population of {state} {year}", "population", "metric", g, "Census 2011 / projections", "licence_check")

# ---------- 10. New national topics ----------
for k, t, s, st in [
    ("india population 2026", "population", "MoSPI / Technical Group projections", "licence_check"),
    ("current population of india", "population", "MoSPI / Technical Group projections", "licence_check"),
    ("census 2027", "population", "Census of India", "licence_check"),
    ("census 2027 data", "population", "Census of India", "licence_check"),
    ("india population growth rate", "population", "MoSPI / Technical Group projections", "licence_check"),
    ("infant mortality rate in india", "health", "SRS / MoSPI NFHS", "licence_check"),
    ("total fertility rate in india", "health", "MoSPI NFHS", "ready"),
    ("life expectancy in india", "health", "SRS", "licence_check"),
    ("maternal mortality rate in india", "health", "SRS", "licence_check"),
    ("sex ratio at birth india", "health", "SRS / MoSPI NFHS", "licence_check"),
    ("internet users in india", "digital", "MoSPI NSS80 / TRAI", "ready"),
    ("internet penetration in india", "digital", "MoSPI NSS80 / TRAI", "ready"),
    ("smartphone users in india", "digital", "MoSPI NSS80 / TRAI", "ready"),
    ("average household expenditure in india", "consumption", "MoSPI HCES", "ready"),
    ("average monthly expenditure of indian family", "consumption", "MoSPI HCES", "ready"),
    ("poverty rate in india", "poverty", "NITI Aayog MPI / World Bank", "licence_check"),
    ("multidimensional poverty index india", "poverty", "NITI Aayog MPI", "licence_check"),
    ("per capita electricity consumption in india", "energy", "CEA", "licence_check"),
    ("electricity generation in india", "energy", "CEA", "licence_check"),
    ("coal production in india", "energy", "Ministry of Coal", "licence_check"),
    ("milk production in india", "agriculture", "DAHD", "licence_check"),
    ("egg production in india", "agriculture", "DAHD", "licence_check"),
    ("fish production in india", "agriculture", "DAHD", "licence_check"),
    ("foodgrain production in india 2025-26", "agriculture", "UPAg / DES", "licence_check"),
    ("forest cover in india", "environment", "FSI ISFR / MoSPI ENVSTATS", "licence_check"),
    ("monsoon rainfall 2026", "environment", "IMD", "licence_check"),
    ("average rainfall in india", "environment", "IMD", "licence_check"),
    ("foreign tourist arrivals in india", "tourism", "Ministry of Tourism", "licence_check"),
    ("ev sales in india", "vehicles", "Vahan", "licence_check"),
    ("ev sales in india 2026", "vehicles", "Vahan", "licence_check"),
    ("number of cars in india", "vehicles", "Vahan / MoRTH", "licence_check"),
    ("remittances to india", "trade", "MoSPI RBI", "ready"),
    ("india external debt", "trade", "MoSPI RBI", "ready"),
    ("india current account deficit", "trade", "MoSPI RBI", "ready"),
    ("fdi in india", "trade", "DPIIT", "licence_check"),
    ("fdi in india by country", "trade", "DPIIT", "licence_check"),
    ("india industrial production", "industry", "MoSPI IIP", "ready"),
    ("manufacturing share of gdp india", "economy", NAS, "ready"),
    ("agriculture share of gdp india", "economy", NAS, "ready"),
    ("india gdp sector wise", "economy", NAS, "ready"),
    ("india gdp history", "economy", NAS, "ready"),
    ("india gdp growth rate last 10 years", "economy", NAS, "ready"),
    ("india inflation rate last 10 years", "prices", CPI, "ready"),
    ("india unemployment rate last 10 years", "labour", PLFS, "ready"),
    ("female labour force participation rate india 2025", "labour", PLFS, "ready"),
    ("crime rate in india", "crime", "NCRB", "licence_check"),
]:
    add(k, "national topic", t, "national", "india", s, st)

# ---------- 11. District and city probes (do districts have demand at all?) ----------
for d in DISTRICTS:
    add(f"{d} district population", "{district} district population", "population", "metric", d, "Census 2011", "licence_check")
for d in DISTRICTS[:15]:
    add(f"literacy rate of {d} district", "literacy rate of {district} district", "population", "metric", d, "Census 2011", "licence_check")
    add(f"{d} district information", "{district} district information", "profile", "profile", d, "Census 2011 + others", "licence_check")
for c in CITIES:
    add(f"population of {c} 2026", "population of {city} {year}", "population", "metric", c, "Census 2011 only", "weak_data")

# ---------- 12. 2026-10 keywords that showed demand (refresh + worldwide volumes) ----------
prev = os.path.join(HERE, "2026-10", "scored.csv")
if os.path.exists(prev):
    for r in csv.DictReader(open(prev)):
        try:
            v = float(r["avg_monthly_searches"])
        except ValueError:
            v = 0.0
        if v > 0:
            rows.append(dict(keyword=r["keyword"], pattern="2026-10 keyword", topic=r["topic"],
                             page_type=r["page_type"], geo=r["geo"], source=r["source"],
                             data_status=r["data_status"], round="2026-10"))

# ---------- Clean: Keyword Planner limits (≤10 words, ≤80 chars, no special characters) ----------
tested_2026_10 = set()
if os.path.exists(prev):
    tested_2026_10 = {r["keyword"] for r in csv.DictReader(open(prev))}
seen, final, dropped = set(), [], []
for r in rows:
    k = r["keyword"]
    bad = len(k.split()) > 10 or len(k) > 80 or re.search(r"[^a-z0-9 \-]", k)
    already = r["round"] == "2026-12" and k in tested_2026_10  # tested last round with no demand
    if bad or already or k in seen:
        dropped.append(k)
        continue
    seen.add(k)
    final.append(r)

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "candidates-all.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(final[0].keys()))
    w.writeheader()
    w.writerows(final)
with open(os.path.join(OUT, "planner-upload.csv"), "w", newline="") as fh:
    fh.write("Keyword\n")
    for r in final:
        fh.write(r["keyword"] + "\n")

new = sum(1 for r in final if r["round"] == "2026-12")
print(f"{len(final)} keywords ({new} new, {len(final) - new} carried from 2026-10 with demand); "
      f"dropped {len(dropped)} (dupes, too long or already tested)")
