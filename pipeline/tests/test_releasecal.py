from datetime import date

from indicharts_pipeline import releasecal
from indicharts_pipeline.store import Store


def test_cpi_received_adds_the_next_month(tmp_path):
    s = Store(tmp_path)
    releasecal.mark_received(s, "mospi-cpi-2024", "2026-11", "mospi-cpi-2024@x", date(2026, 12, 21))
    rows = s.table("release_calendar.csv")
    assert [(r["reference"], r["status"], r["expected"]) for r in rows] == [
        ("2026-11", "received", ""), ("2026-12", "waiting", "2027-01-12")]
    releasecal.mark_received(s, "mospi-cpi-2024", "2026-12", "mospi-cpi-2024@y", date(2027, 1, 12))
    rows = s.table("release_calendar.csv")
    assert [(r["reference"], r["status"]) for r in rows][-2:] == [("2026-12", "received"), ("2027-01", "waiting")]


def test_rbi_next_edition_is_a_year_later(tmp_path):
    s = Store(tmp_path)
    releasecal.mark_received(s, "rbi-handbook-states", "2025-26 edition", "r@x", date(2026, 12, 21))
    nxt = s.table("release_calendar.csv")[-1]
    assert (nxt["reference"], nxt["expected"], nxt["arrives"]) == ("2026-27 edition", "2027-11-30", "manual")


def row(ds, ref, exp, arrives="api"):
    return {"dataset_id": ds, "expected": exp, "expected_basis": "estimated", "reference": ref,
            "arrives": arrives, "status": "waiting", "received_on": "", "release_id": ""}


def test_report_and_reminders():
    rows = [row("mospi-cpi-2024", "2026-12", "2027-01-12"),
            row("rbi-handbook-states", "2026-27 edition", "2027-11-30", "manual"),
            row("niti-mpi", "next report", "", "manual")]
    ds = [{"id": "rbi-handbook-states", "name": "RBI Handbook", "how": "Download it."},
          {"id": "mospi-cpi-2024", "name": "CPI", "how": ""}, {"id": "niti-mpi", "name": "MPI", "how": "x"}]
    assert releasecal.report(rows, date(2026, 12, 21))["upcoming"][0]["reference"] == "2026-12"
    assert releasecal.reminders(rows, ds, date(2027, 1, 20)) == []          # 8 days late: not yet
    r = releasecal.reminders(rows, ds, date(2027, 1, 27))                   # 15 days late
    assert [x["title"] for x in r] == ["⏰ Overdue: CPI 2026-12 (expected 2027-01-12)"]
    r = releasecal.reminders(rows, ds, date(2027, 11, 30))
    assert "📥 Download: RBI Handbook 2026-27 edition" in [x["title"] for x in r]
    assert "Download it." in r[-1]["body"]
