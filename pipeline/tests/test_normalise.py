from datetime import date
from pathlib import Path

import httpx
import pytest

from indicharts_pipeline import normalise, tables
from indicharts_pipeline.fetch import mospi
from indicharts_pipeline.geo import Geo
from indicharts_pipeline.store import Value
from tests.replay import transport

FIX = Path(__file__).parent / "fixtures" / "mospi-2026-12-21.json"


@pytest.fixture
def geo(data_dir):
    return Geo(tables.read(data_dir / "geography.csv"))


@pytest.fixture
def c():
    return httpx.Client(transport=transport(FIX), headers=mospi.HEADERS)


def test_positive_keeps_the_source_digits():
    assert normalise.positive("1,76,235 ", "x") == "176235"
    assert normalise.positive("104.10", "x") == "104.10"
    for bad in ("", "abc", "0", "-5", "NaN"):
        with pytest.raises(normalise.NormaliseError):
            normalise.positive(bad, "x")


def test_nas_maps_four_indicators_and_skips_blanks(c, geo):
    v = normalise.nas(mospi.fetch_nas(c), geo)
    inds = {k[0] for k in v}
    assert inds == {"gsdp_current", "gsdp_constant", "pcnsdp_current", "pcnsdp_constant"}
    assert v[("gsdp_current", "28", "2025-26")] == Value("1762357")
    assert ("gsdp_current", "35", "2025-26") not in v  # Andaman 2025-26 is blank at source
    assert "18" not in {k[1] for k in v}  # Assam (LGD 18) is not in MoSPI's state series


def test_cpi_link_matches_the_published_factor(c, geo):
    c12 = normalise.cpi(mospi.fetch_cpi_2012(c), "cpi_2012", geo)
    c24 = normalise.cpi(mospi.fetch_cpi_2024(c, date(2026, 12, 21)), "cpi_2024", geo)
    linked = normalise.link(c12, c24)
    assert linked[("cpi_linked", "IN", "2025-12")] == Value("104.29", "linked")  # 198.0 × 0.5267
    assert linked[("cpi_linked", "IN", "2026-11")] == Value("110.43")
    assert linked[("cpi_linked", "IN", "2013-01")].flags == "linked"
    assert len(linked) == 13 * 12 + 11


def test_cpi_link_refuses_a_series_that_disagrees(geo):
    old = {("cpi_2012", "IN", f"2025-{m:02d}"): Value("198.0") for m in range(1, 13)}
    new = {("cpi_2024", "IN", f"2025-{m:02d}"): Value("104.29") for m in range(1, 13)}
    new[("cpi_2024", "IN", "2025-06")] = Value("110.00")
    with pytest.raises(normalise.NormaliseError, match="2025-06"):
        normalise.link(old, new)


def test_cpi_link_needs_all_of_2025(geo):
    old = {("cpi_2012", "IN", "2025-01"): Value("193.4")}
    new = {("cpi_2024", "IN", "2025-01"): Value("101.67")}
    with pytest.raises(normalise.NormaliseError, match="all 12 months"):
        normalise.link(old, new)
