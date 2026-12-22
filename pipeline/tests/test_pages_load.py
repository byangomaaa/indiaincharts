import shutil
from datetime import date

from conftest import DATA

from indicharts_pipeline import tables
from indicharts_pipeline.pages import load as L
from indicharts_pipeline.store import OBS_SORT


def test_live_values_with_sources(data_dir):
    inp = L.load(data_dir)
    mh = inp.nas["gsdp_current"]["27"]
    assert mh["2025-26"].value == 5100597 and mh["2025-26"].dataset == "mospi-nas-state"
    assert inp.nas["gsdp_current"]["18"]["2024-25"].dataset == "rbi-handbook-states"
    assert "2025-26" not in inp.nas["gsdp_current"]["18"]
    assert inp.cpi["2013-01"].value == 55.09 and inp.cpi["2026-11"].value == 110.43
    assert inp.mpi["10"].value == 33.76 and inp.mpi["IN"].value == 14.96
    assert inp.names["38"] == "Dadra and Nagar Haveli and Daman and Diu"


def test_publication_dates_only_for_manual_sources(data_dir):
    inp = L.load(data_dir)
    assert inp.published["rbi-handbook-states"] == date(2026, 11, 30)
    assert inp.published["niti-mpi"] == date(2023, 7, 17)
    assert inp.published["mospi-nas-state"] is None


def test_restrict_to_mospi(data_dir):
    inp = L.load(data_dir, datasets=("mospi-nas-state",))
    assert "18" not in inp.nas["gsdp_current"] and "6" not in inp.nas["gsdp_current"]


def test_last_updated_is_newest_release(data_dir):
    inp = L.load(data_dir)
    obs = list(inp.nas["gsdp_current"]["27"].values())
    assert L.last_updated(inp, obs) == date(2026, 12, 21)


def test_withdrawn_value_absent(tmp_path):
    shutil.copytree(DATA, tmp_path / "data", ignore=shutil.ignore_patterns("raw"))
    p = tmp_path / "data" / "observations" / "mospi-nas-state.csv"
    rows = tables.read(p)
    rows.append({"indicator_id": "gsdp_current", "geo_id": "27", "period": "2025-26", "value": "",
                 "release_id": "mospi-nas-state@2027-01-01T00:00:00Z", "flags": "withdrawn", "ref": ""})
    tables.write(p, list(rows[0]), rows, OBS_SORT)
    inp = L.load(tmp_path / "data")
    assert "2025-26" not in inp.nas["gsdp_current"]["27"]


def test_mospi_wins_on_shared_key(tmp_path):
    shutil.copytree(DATA, tmp_path / "data", ignore=shutil.ignore_patterns("raw"))
    p = tmp_path / "data" / "observations" / "rbi-handbook-states.csv"
    rows = tables.read(p)
    rows.append({"indicator_id": "gsdp_current", "geo_id": "18", "period": "2023-24", "value": "1",
                 "release_id": "rbi-handbook-states@2026-12-21T18:35:17Z", "flags": "", "ref": "x"})
    mp = tmp_path / "data" / "observations" / "mospi-nas-state.csv"
    mrows = tables.read(mp)
    mrows.append({"indicator_id": "gsdp_current", "geo_id": "18", "period": "2023-24", "value": "999",
                  "release_id": "mospi-nas-state@2026-12-21T18:35:10Z", "flags": "", "ref": ""})
    tables.write(mp, list(mrows[0]), mrows, OBS_SORT)
    tables.write(p, list(rows[0]), rows, OBS_SORT)
    o = L.load(tmp_path / "data").nas["gsdp_current"]["18"]["2023-24"]
    assert o.value == 999 and o.dataset == "mospi-nas-state"
