import shutil
from datetime import date

from conftest import FROZEN

from indicharts_pipeline import tables
from indicharts_pipeline.pages import load as L
from indicharts_pipeline.store import OBS_SORT, Store


def test_live_values_with_sources(frozen_dir):
    inp = L.load(frozen_dir)
    mh = inp.nas["gsdp_current"]["27"]
    assert mh["2025-26"].value == 5100597 and mh["2025-26"].dataset == "mospi-nas-state"
    assert inp.nas["gsdp_current"]["18"]["2024-25"].dataset == "rbi-handbook-states"
    assert "2025-26" not in inp.nas["gsdp_current"]["18"]
    assert inp.cpi["2013-01"].value == 55.09 and inp.cpi["2026-11"].value == 110.43
    assert inp.mpi["10"].value == 33.76 and inp.mpi["IN"].value == 14.96
    assert inp.names["38"] == "Dadra and Nagar Haveli and Daman and Diu"


def test_publication_dates_only_for_manual_sources(frozen_dir):
    inp = L.load(frozen_dir)
    assert inp.published["rbi-handbook-states"] == date(2026, 11, 30)
    assert inp.published["niti-mpi"] == date(2023, 7, 17)
    assert inp.published["mospi-nas-state"] is None


def test_restrict_to_mospi(frozen_dir):
    inp = L.load(frozen_dir, datasets=("mospi-nas-state",))
    assert "18" not in inp.nas["gsdp_current"] and "6" not in inp.nas["gsdp_current"]


def test_last_updated_is_newest_release(frozen_dir):
    inp = L.load(frozen_dir)
    obs = list(inp.nas["gsdp_current"]["27"].values())
    assert L.last_updated(inp, obs) == date(2026, 12, 22)   # fetched 18:35 UTC on 21 Dec = 00:05 IST on 22 Dec


def test_withdrawn_value_absent(tmp_path):
    shutil.copytree(FROZEN, tmp_path / "data", ignore=shutil.ignore_patterns("raw"))
    p = tmp_path / "data" / "observations" / "mospi-nas-state.csv"
    rows = tables.read(p)
    rows.append({"indicator_id": "gsdp_current", "geo_id": "27", "period": "2025-26", "value": "",
                 "release_id": "mospi-nas-state@2027-01-01T00:00:00Z", "flags": "withdrawn", "ref": ""})
    tables.write(p, list(rows[0]), rows, OBS_SORT)
    inp = L.load(tmp_path / "data")
    assert "2025-26" not in inp.nas["gsdp_current"]["27"]


def test_mospi_wins_on_shared_key(tmp_path):
    shutil.copytree(FROZEN, tmp_path / "data", ignore=shutil.ignore_patterns("raw"))
    p = tmp_path / "data" / "observations" / "rbi-handbook-states.csv"
    rows = tables.read(p)
    rows.append({"indicator_id": "gsdp_current", "geo_id": "18", "period": "2023-24", "value": "1",
                 "release_id": "rbi-handbook-states@2026-12-22T00:00:00Z", "flags": "", "ref": "x"})
    mp = tmp_path / "data" / "observations" / "mospi-nas-state.csv"
    mrows = tables.read(mp)
    mrows.append({"indicator_id": "gsdp_current", "geo_id": "18", "period": "2023-24", "value": "999",
                  "release_id": "mospi-nas-state@2026-12-21T18:35:10Z", "flags": "", "ref": ""})
    tables.write(mp, list(mrows[0]), mrows, OBS_SORT)
    tables.write(p, list(rows[0]), rows, OBS_SORT)
    rbi = L.load(tmp_path / "data", datasets=("rbi-handbook-states",)).nas["gsdp_current"]["18"]["2023-24"]
    assert rbi.value == 1 and rbi.dataset == "rbi-handbook-states"
    o = L.load(tmp_path / "data").nas["gsdp_current"]["18"]["2023-24"]
    assert o.value == 999 and o.dataset == "mospi-nas-state"


def test_live_data_invariants(data_dir):
    inp = L.load(data_dir)
    for ind, by_geo in inp.nas.items():
        for g, periods in by_geo.items():
            assert g in inp.names
            for o in periods.values():
                if o.dataset == "rbi-handbook-states":
                    assert g in ("18", "6")
    withdrawn = {
        (r["indicator_id"], r["geo_id"], r["period"])
        for r in Store(data_dir).current("mospi-nas-state").values() if "withdrawn" in r["flags"].split("|")}
    for ind, g, p in withdrawn:
        assert p not in inp.nas.get(ind, {}).get(g, {}) or inp.nas[ind][g][p].dataset != "mospi-nas-state"


def test_release_dates_are_india_dates(tmp_path):
    """fetched_at is UTC; the page date is the date in India (UTC+5:30), so 18:30 UTC is midnight IST."""
    shutil.copytree(FROZEN, tmp_path / "data", ignore=shutil.ignore_patterns("raw"))
    p = tmp_path / "data" / "releases.csv"
    rows = tables.read(p)
    base = next(r for r in rows if r["dataset_id"] == "mospi-cpi-2024")
    for t in ("2027-01-11T18:29:59Z", "2027-01-11T18:30:01Z"):
        rows.append({**base, "id": f"mospi-cpi-2024@{t}", "fetched_at": t})
    tables.write(p, list(rows[0]), rows, ("dataset_id", "fetched_at"))
    inp = L.load(tmp_path / "data")
    assert inp.release_date["mospi-cpi-2024@2027-01-11T18:29:59Z"] == date(2027, 1, 11)
    assert inp.release_date["mospi-cpi-2024@2027-01-11T18:30:01Z"] == date(2027, 1, 12)
