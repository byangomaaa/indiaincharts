"""MoSPI eSankhyiki API (api.mospi.gov.in): state accounts (NAS) and CPI. Answers are data only."""
from datetime import date

import httpx

BASE = "https://api.mospi.gov.in"
HEADERS = {"User-Agent": "IndiCharts-pipeline (+https://indicharts.com)"}
PAGE = 100

NAS_UNITS = {"23": "₹ Crore", "25": "₹"}  # 23 = GSDP, 25 = per capita NSDP
NAS_FIELDS = ("year", "state", "indicator", "unit", "base_year", "series", "current_price", "constant_price")
CPI_2012_FIELDS = ("year", "month", "state", "sector", "subgroup", "index", "baseyear")
CPI_2024_FIELDS = ("year", "month", "state", "sector", "division", "index", "base_year")


class FetchError(Exception):
    pass


def client() -> httpx.Client:
    return httpx.Client(headers=HEADERS, timeout=60)


def get_all(c: httpx.Client, path: str, params: dict, *, allow_empty: bool = False) -> list[dict]:
    rows: list[dict] = []
    page, total = 1, None
    while True:
        try:
            r = c.get(BASE + path, params={**params, "limit": PAGE, "page": page, "Format": "JSON"})
        except httpx.HTTPError as e:
            raise FetchError(f"{path} page {page}: {e}") from e
        if r.status_code != 200:
            raise FetchError(f"{path} page {page}: HTTP {r.status_code}")
        try:
            body = r.json()
        except ValueError as e:
            raise FetchError(f"{path} page {page}: answer is not JSON") from e
        data = body.get("data")
        if not isinstance(data, list):
            raise FetchError(f"{path} page {page}: answer has no data list")
        if not data:
            if page == 1 and allow_empty and body.get("msg") == "No Data Found":
                return []
            raise FetchError(f"{path} page {page}: empty page ({body.get('msg')!r})")
        meta = body.get("meta_data") or {}
        if total is None:
            total = int(meta.get("totalRecords", len(data)))
        rows.extend(data)
        if page >= int(meta.get("totalPages", 1)):
            break
        page += 1
    if len(rows) != total:
        raise FetchError(f"{path}: expected {total} rows, got {len(rows)}")
    return rows


def _fields(rows: list[dict], fields: tuple[str, ...], what: str) -> None:
    for r in rows:
        missing = [f for f in fields if f not in r]
        if missing:
            raise FetchError(f"{what}: answer is missing fields {missing}")


def fetch_nas(c: httpx.Client) -> dict[str, list[dict]]:
    out = {}
    for code, unit in NAS_UNITS.items():
        rows = get_all(c, "/api/nas/getNASData", {"base_year": "2011-12", "series": "Current",
                                                  "frequency_code": "Annually", "indicator_code": code})
        _fields(rows, NAS_FIELDS, f"NAS {code}")
        for r in rows:
            if r["base_year"] != "2011-12" or r["series"] != "Current":
                raise FetchError(f"NAS {code}: base {r['base_year']!r} series {r['series']!r}, expected 2011-12 Current")
            if r["unit"] != unit:
                raise FetchError(f"NAS {code}: unit {r['unit']!r}, expected {unit!r}")
        out[code] = rows
    return out


def new_base_states(c: httpx.Client) -> list[str]:
    """States with a GSDP figure on the 2022-23 base. MoSPI's service held none on 2026-12-27."""
    rows = get_all(c, "/api/nas/getNASData", {"base_year": "2022-23", "series": "Current",
                                              "frequency_code": "Annually", "indicator_code": "23"}, allow_empty=True)
    _fields(rows, NAS_FIELDS, "NAS 23, 2022-23 base")
    return sorted({r["state"] for r in rows if r["current_price"] is not None})


def fetch_cpi_2012(c: httpx.Client) -> list[dict]:
    rows: list[dict] = []
    for year in range(2013, 2026):
        part = get_all(c, "/api/cpi/getCPIIndex", {"base_year": "2012", "series": "Current", "year": year,
                                                    "state_code": 99, "sector_code": 3, "group_code": 0})
        _fields(part, CPI_2012_FIELDS, f"CPI 2012 {year}")
        part = [r for r in part if r["subgroup"] == "General-Overall" and r["sector"] == "Combined"]
        if len(part) != 12 or any(str(r["baseyear"]) != "2012" for r in part):
            raise FetchError(f"CPI 2012 {year}: expected 12 General-Overall months, got {len(part)}")
        rows += part
    return rows


def fetch_cpi_2024(c: httpx.Client, today: date) -> list[dict]:
    rows: list[dict] = []
    for year in range(2025, today.year + 1):
        part = get_all(c, "/api/cpi/getCPIData", {"base_year": "2024", "series": "Current", "year": year,
                                                   "state_code": 1, "sector_code": 3, "division_code": 0},
                       allow_empty=(year == today.year))
        _fields(part, CPI_2024_FIELDS, f"CPI 2024 {year}")
        for r in part:
            if r["division"] != "CPI (General)" or r["sector"] != "Combined" or str(r["base_year"]) != "2024":
                raise FetchError(f"CPI 2024 {year}: unexpected row {r['division']!r} {r['sector']!r}")
        rows += part
    return rows
