import json
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

from indicharts_pipeline import refresh, tables
from indicharts_pipeline.checks import load_thresholds
from indicharts_pipeline.geo import Geo
from indicharts_pipeline.store import Store, Value
from tests.replay import transport

FIX = Path(__file__).parent / "fixtures" / "mospi-2026-12-21.json"
NOW = datetime(2026, 12, 21, 1, 0, tzinfo=UTC)
# Real extremes in MoSPI's published series: a first load holds them for the owner's review.
FIRST_LOAD_HOLDS = [
    "mospi-nas-state: gsdp_constant 30: growth -15.4% from 2011-12 to 2012-13",
    "mospi-nas-state: gsdp_current 15: growth 31.2% from 2013-14 to 2014-15",
    "mospi-nas-state: gsdp_current 30: growth 33.1% from 2013-14 to 2014-15",
]


def collect(data_dir):
    geo = Geo(tables.read(data_dir / "geography.csv"))
    return refresh.collect(httpx.Client(transport=transport(FIX)), geo, date(2026, 12, 21))


def test_first_run_then_unchanged(tmp_path, data_dir):
    raw, values = collect(data_dir)
    store = Store(tmp_path / "data")
    out = refresh.run(store, raw, values, load_thresholds(), NOW, tmp_path / "snap")
    assert out.status == "hold" and out.reasons == FIRST_LOAD_HOLDS
    assert sorted(p.name for p in (tmp_path / "snap").iterdir()) == [
        "raw-mospi-cpi-2012-2026-12-21-0100.json", "raw-mospi-cpi-2024-2026-12-21-0100.json",
        "raw-mospi-nas-state-2026-12-21-0100.json"]
    assert {r["dataset_id"] for r in store.releases()} == {
        "mospi-nas-state", "mospi-cpi-2012", "mospi-cpi-2024", "indicharts-cpi-linked"}
    assert store.table("release_calendar.csv")[-1]["expected"] == "2027-01-12"
    again = refresh.run(store, raw, values, load_thresholds(), NOW.replace(hour=9), tmp_path / "snap2")
    assert again.status == "unchanged" and not (tmp_path / "snap2").exists()


def test_a_normal_new_month_passes(tmp_path, data_dir):
    raw, values = collect(data_dir)
    store = Store(tmp_path / "data")
    refresh.run(store, raw, values, load_thresholds(), NOW, tmp_path / "snap")
    values["mospi-cpi-2024"][("cpi_2024", "IN", "2026-12")] = Value("111.00")
    out = refresh.run(store, raw, values, load_thresholds(), NOW.replace(day=22), tmp_path / "snap")
    assert out.status == "pass" and out.reasons == []
    assert list(out.changes) == ["mospi-cpi-2024"]
    assert store.table("release_calendar.csv")[-1]["expected"] == "2027-02-12"


def test_two_runs_on_one_day_do_not_collide(tmp_path, data_dir):
    raw, values = collect(data_dir)
    store = Store(tmp_path / "data")
    refresh.run(store, raw, values, load_thresholds(), NOW, tmp_path / "snap")
    k = next(iter(values["mospi-cpi-2024"]))
    values["mospi-cpi-2024"][k] = type(values["mospi-cpi-2024"][k])("999.99")
    out = refresh.run(store, raw, values, load_thresholds(), NOW.replace(hour=9, minute=30), tmp_path / "snap")
    assert out.status == "hold"
    ids = [r["id"] for r in store.releases()]
    assert len(ids) == len(set(ids))
    assert (tmp_path / "snap" / "raw-mospi-cpi-2024-2026-12-21-0930.json").exists()


def test_summary_lists_changes(tmp_path, data_dir):
    raw, values = collect(data_dir)
    out = refresh.run(Store(tmp_path / "d"), raw, values, load_thresholds(), NOW, tmp_path / "s")
    text = refresh.summary(out)
    assert text.startswith("## Data refresh: HOLD") and "gsdp_constant 30: growth -15.4%" in text
    assert "| dataset | new | revised | missing |" in text and "| mospi-nas-state | " in text and "more changes (see the diff)" in text
    assert json.loads(json.dumps(out.as_json()))["status"] == "hold"


def test_a_withdrawn_value_holds_once_not_every_day(tmp_path, data_dir):
    raw, values = collect(data_dir)
    store = Store(tmp_path / "data")
    refresh.run(store, raw, values, load_thresholds(), NOW, tmp_path / "s")
    del values["mospi-nas-state"][("gsdp_current", "27", "2025-26")]
    day2 = refresh.run(store, raw, values, load_thresholds(), NOW.replace(day=22), tmp_path / "s")
    assert day2.status == "hold" and day2.reasons == [
        "mospi-nas-state: missing: gsdp_current 27 2025-26 (was " + day2.changes["mospi-nas-state"][0].old + ")"]
    day3 = refresh.run(store, raw, values, load_thresholds(), NOW.replace(day=23), tmp_path / "s")
    assert day3.status == "unchanged"
