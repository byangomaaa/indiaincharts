"""Release calendar (data/release_calendar.csv): what is expected, what arrived, what to remind."""
from datetime import date, timedelta

from . import tables
from .checks import month_next
from .store import Store

CAL_COLUMNS = ["dataset_id", "expected", "expected_basis", "reference", "arrives", "status", "received_on", "release_id"]
CAL_KEY = ["dataset_id", "reference"]
OVERDUE_DAYS = 14
HORIZON_DAYS = 60
ARRIVES = {"mospi-cpi-2024": "api", "rbi-handbook-states": "manual", "niti-mpi": "manual"}


NEW_BASE_TITLE = "📊 MoSPI now has state GDP on the 2022-23 base"


def _cpi_next(ref: str) -> tuple[str, str, str]:
    nxt = month_next(ref)
    y, m = month_next(nxt).split("-")  # CPI for month M is released on the 12th of month M+1
    return nxt, f"{y}-{m}-12", "estimated"


def _rbi_next(ref: str) -> tuple[str, str, str]:
    y = int(ref[:4]) + 1
    return f"{y}-{(y + 1) % 100:02d} edition", f"{y + 1}-11-30", "estimated"


NEXT = {"mospi-cpi-2024": _cpi_next, "rbi-handbook-states": _rbi_next,
        "niti-mpi": lambda ref: ("next report", "", "")}


def mark_received(store: Store, dataset_id: str, reference: str, release_id: str, today: date) -> None:
    done = {"status": "received", "received_on": today.isoformat(), "release_id": release_id}
    rows = store.table("release_calendar.csv")
    for r in rows:  # this release also covers any earlier period still waiting (e.g. two CPI months in one run)
        if r["dataset_id"] == dataset_id and r["status"] == "waiting" and r["reference"] <= reference:
            r.update(done)
    if not any(r["dataset_id"] == dataset_id and r["reference"] == reference for r in rows):
        rows.append({"dataset_id": dataset_id, "expected": "", "expected_basis": "", "reference": reference,
                     "arrives": ARRIVES[dataset_id], **done})
    if dataset_id in NEXT:
        ref, exp, basis = NEXT[dataset_id](reference)
        if not any(r["dataset_id"] == dataset_id and r["reference"] == ref for r in rows):
            rows.append({"dataset_id": dataset_id, "expected": exp, "expected_basis": basis, "reference": ref,
                         "arrives": ARRIVES[dataset_id], "status": "waiting", "received_on": "", "release_id": ""})
    tables.write(store.root / "release_calendar.csv", CAL_COLUMNS, rows, CAL_KEY)


def report(rows: list[dict[str, str]], today: date) -> dict[str, list[dict[str, str]]]:
    out: dict[str, list[dict[str, str]]] = {"overdue": [], "due": [], "upcoming": []}
    for r in rows:
        if r["status"] != "waiting" or not r["expected"]:
            continue
        exp = date.fromisoformat(r["expected"])
        if today > exp + timedelta(days=OVERDUE_DAYS):
            out["overdue"].append(r)
        elif today >= exp:
            out["due"].append(r)
        elif exp - today <= timedelta(days=HORIZON_DAYS):
            out["upcoming"].append(r)
    return out


def reminders(rows: list[dict[str, str]], datasets: list[dict[str, str]], today: date) -> list[dict[str, str]]:
    ds = {d["id"]: d for d in datasets}
    rep = report(rows, today)
    out = []
    for r in rep["overdue"]:
        out.append({"title": f"⏰ Overdue: {ds[r['dataset_id']]['name']} {r['reference']} (expected {r['expected']})",
                    "body": "This release was expected more than 14 days ago and has not appeared. "
                            "Check the source's website for a delay, a new address or a changed format."})
    for r in rep["due"]:
        if r["arrives"] == "manual":
            d = ds[r["dataset_id"]]
            out.append({"title": f"📥 Download: {d['name']} {r['reference']}",
                        "body": f"{d['how']}\n\nExpected {r['expected']} ({r['expected_basis']})."})
    return out


def new_base(states: list[str]) -> dict[str, str]:
    return {"title": NEW_BASE_TITLE,
            "body": f"MoSPI's data service has figures for {len(states)} states and UTs: {', '.join(states)}.\n\n"
                    "The site still uses the 2011-12 base. Tell Claude, and plan the move of every state together: "
                    "the two bases must never share a ranking, a growth rate or a chart line. "
                    "Keep this issue open until the site has moved."}
