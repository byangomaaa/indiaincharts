from datetime import date
from pathlib import Path

import httpx
import pytest

from indicharts_pipeline.fetch import mospi
from tests.replay import transport

FIX = Path(__file__).parent / "fixtures" / "mospi-2026-12-21.json"


def client(edit=None):
    return httpx.Client(transport=transport(FIX, edit), headers=mospi.HEADERS)


def test_nas_pages_through_450_rows_per_indicator():
    rows = mospi.fetch_nas(client())
    assert len(rows["23"]) == len(rows["25"]) == 450
    assert {r["year"] for r in rows["23"]} >= {"2011-12", "2024-25", "2025-26"}


def test_cpi_series():
    assert len(mospi.fetch_cpi_2012(client())) == 13 * 12
    rows = mospi.fetch_cpi_2024(client(), date(2026, 12, 21))
    assert len(rows) == 12 + 11
    nov = [r for r in rows if str(r["year"]) == "2026" and r["month"] == "November"]
    assert str(nov[0]["index"]) == "110.43"


def test_current_year_without_data_is_fine_in_january():
    def no_2027(table):
        table[("/api/cpi/getCPIData", tuple(sorted({"base_year": "2024", "series": "Current", "year": "2027",
               "state_code": "1", "sector_code": "3", "division_code": "0", "limit": "100", "page": "1",
               "Format": "JSON"}.items())))] = {"data": [], "msg": "No Data Found", "statusCode": True}
    rows = mospi.fetch_cpi_2024(client(no_2027), date(2027, 1, 5))
    assert len(rows) == 23


def test_missing_page_fails():
    def drop_page_3(table):
        for k in [k for k in table if k[0] == "/api/nas/getNASData" and ("page", "3") in k[1]]:
            del table[k]
    with pytest.raises(mospi.FetchError, match="HTTP 404"):
        mospi.fetch_nas(client(drop_page_3))


def test_unit_change_fails():
    def crore_to_lakh(table):
        for k, body in table.items():
            if k[0] == "/api/nas/getNASData" and ("indicator_code", "23") in k[1]:
                for r in body["data"]:
                    r["unit"] = "₹ Lakh"
    with pytest.raises(mospi.FetchError, match="unit '₹ Lakh'"):
        mospi.fetch_nas(client(crore_to_lakh))


def test_short_paging_fails():
    def shrink(table):
        for k, body in table.items():
            if k[0] == "/api/nas/getNASData" and ("page", "5") in k[1]:
                body["data"] = body["data"][:10]
    with pytest.raises(mospi.FetchError, match="expected 450 rows"):
        mospi.fetch_nas(client(shrink))
