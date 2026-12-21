from pathlib import Path

import pytest

from indicharts_pipeline import tables
from indicharts_pipeline.geo import Geo
from indicharts_pipeline.manual import rbi
from indicharts_pipeline.manual.common import ManualError, meta_value

PAGE = (Path(__file__).parent / "fixtures" / "rbi-t19-p77.txt").read_text(encoding="utf-8")
PDF = Path(__file__).resolve().parents[1] / "manual" / "rbi" / rbi.PDF


def test_parse_page_reads_rows_by_year():
    years, rows = rbi.parse_page(PAGE, "TABLE 19:", "(₹)")
    assert years[0] == "2011-12" and len(years) == 8
    assert rows["Haryana"][0] == "1,06,085" and rows["Assam"][-1] == "81,034"
    assert "Base" not in " ".join(rows)


def test_wrong_table_or_unit_fails():
    with pytest.raises(ManualError, match="not TABLE 21"):
        rbi.parse_page(PAGE, "TABLE 21:", "(₹ Lakh)")
    with pytest.raises(ManualError, match="unit"):
        rbi.parse_page(PAGE, "TABLE 19:", "(₹ Lakh)")


def test_wrapped_row_fails_instead_of_shifting_years():
    wrapped = PAGE.replace("Bihar 21,750 24,487 26,948 28,671", "Bihar 21,750 24,487 26,948\n28,671")
    with pytest.raises(ManualError, match="'Bihar' has 3 values for 8 years"):
        rbi.parse_page(wrapped, "TABLE 19:", "(₹)")


def test_meta_value_reads_one_line(tmp_path):
    m = tmp_path / "x.meta.yml"
    m.write_text("sha256: abc123  # note\npublished_or_updated: 2026-11-30\n")
    assert meta_value(m, "sha256") == "abc123" and meta_value(m, "published_or_updated") == "2026-11-30"


NAS = Path(__file__).resolve().parents[2] / "data" / "observations" / "mospi-nas-state.csv"


@pytest.mark.skipif(not (PDF.exists() and NAS.exists()), reason="needs the owner's RBI PDF and the first MoSPI load")
def test_real_handbook_matches_mospi(data_dir):
    from indicharts_pipeline.store import Store
    geo = Geo(tables.read(data_dir / "geography.csv"))
    values, info = rbi.load(PDF.parent, geo, Store(data_dir).live("mospi-nas-state"))
    assert info["matched"] >= 1000
    assert values[("gsdp_current", "18", "2024-25")].value == "643666.69"   # 6,43,66,669 lakh
    assert values[("pcnsdp_current", "6", "2024-25")].value == "353182"
    assert {k[1] for k in values} == {"18", "6"}


def test_rbi_agrees_with_mospi_up_to_whole_crore_rounding():
    from decimal import Decimal
    # RBI prints 4,21,05,150 lakh = 421051.50 crore; MoSPI publishes 421051 (Bihar 2016-17).
    assert rbi.agrees("gsdp_current", Decimal("421051.50"), "421051")
    assert rbi.agrees("gsdp_constant", Decimal("1476373.50"), "1476374")
    assert not rbi.agrees("gsdp_current", Decimal("421051.51"), "421051")
    assert not rbi.agrees("gsdp_current", Decimal(421053), "421051")
    assert rbi.agrees("pcnsdp_current", Decimal(69211), "69211")
    assert not rbi.agrees("pcnsdp_current", Decimal(69212), "69211")


def _geo():
    return Geo(tables.read(Path(__file__).resolve().parents[2] / "data" / "geography.csv"))


def test_page_values_keeps_assam_and_haryana_by_lgd_code():
    years, rows = rbi.page_values(PAGE, "TABLE 19:", "(₹)", _geo())
    assert rows["18"][0] == "41,142" and rows["6"][-1] == "2,23,022" and len(years) == 8


def test_a_kept_state_that_does_not_parse_fails_instead_of_vanishing():
    footnoted = PAGE.replace("\nAssam 41,142", "\nAssam* 41,142")
    with pytest.raises(ManualError, match="Assam .*18.* not found on TABLE 19"):
        rbi.page_values(footnoted, "TABLE 19:", "(₹)", _geo())
    name_alone = PAGE.replace("\nHaryana 1,06,085", "\nHaryana\n1,06,085")
    with pytest.raises(ManualError, match="Haryana .*6.* not found on TABLE 19"):
        rbi.page_values(name_alone, "TABLE 19:", "(₹)", _geo())
