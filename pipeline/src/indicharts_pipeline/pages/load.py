"""Page inputs: the live values of /data, with the dataset and release behind each one."""
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .. import tables
from ..store import Store

NAS_INDICATORS = ("gsdp_current", "gsdp_constant", "pcnsdp_current", "pcnsdp_constant")
NAS_DATASETS = ("mospi-nas-state", "rbi-handbook-states")
NEW_BASE = "2022-23"
RBI_GEOS = {"18", "6"}
INDIA = ZoneInfo("Asia/Kolkata")  # fetched_at is UTC; pages print the date in India


@dataclass(frozen=True)
class Obs:
    value: float
    dataset: str        # e.g. "mospi-nas-state" or "rbi-handbook-states"
    release: str        # release_id
    ref: str = ""       # e.g. "T22 p83" for RBI rows, "" for MoSPI
    status: str = ""    # as a state's document marks the year, e.g. "provisional"


@dataclass(frozen=True)
class NewBase:
    """One state's own figures on the 2022-23 base, kept apart from `nas`: they never enter a rank, chart or growth."""
    publisher: str
    published: date
    document: str                       # what the state calls it, e.g. "Press note"
    series: dict[str, dict[str, Obs]]   # indicator_id -> period -> Obs


@dataclass
class Inputs:
    names: dict[str, str]                                  # geo_id -> display name
    types: dict[str, str]                                  # geo_id -> state | ut | country
    nas: dict[str, dict[str, dict[str, Obs]]]              # indicator_id -> geo_id -> period -> Obs
    cpi: dict[str, Obs]                                    # "YYYY-MM" -> Obs
    mpi: dict[str, Obs]                                    # geo_id -> Obs (2019-21)
    release_date: dict[str, date]                          # release_id -> fetched_at date in India (IST)
    published: dict[str, date | None]                      # dataset_id -> publication date if manual
    reference: dict[str, str]                              # dataset_id -> `reference` of its newest release
    corrections: list[dict[str, str]] = field(default_factory=list)
    # dataset_id -> (expected date or None, expected_basis) of its next waiting release (release_calendar.csv)
    next_release: dict[str, tuple[date | None, str]] = field(default_factory=dict)
    new_base: dict[str, NewBase] = field(default_factory=dict)   # geo_id -> the state's own 2022-23 base figures
    base_status: dict[str, dict[str, str]] = field(default_factory=dict)   # geo_id -> its state_base_year.csv row


def india_date(fetched_at: str) -> date:
    """The date in India of a UTC fetch time, e.g. "2026-12-21T18:35:10Z" -> 22 December 2026."""
    t = datetime.fromisoformat(fetched_at)
    if t.tzinfo is None:
        raise ValueError(f"fetched_at without a time zone: {fetched_at!r}")
    return t.astimezone(INDIA).date()


def _live_rows(store: Store, ds: str):
    for k, r in store.current(ds).items():
        if "withdrawn" in r["flags"].split("|") or r["value"] == "":
            continue
        yield k, r


def load(data_dir: Path, *, datasets: tuple[str, ...] | None = None) -> Inputs:
    store = Store(data_dir)
    geo = tables.read(data_dir / "geography.csv")
    nas: dict[str, dict[str, dict[str, Obs]]] = {i: {} for i in NAS_INDICATORS}
    for ds in datasets or NAS_DATASETS:  # MoSPI first: it wins on a shared key
        for (ind, g, period), r in _live_rows(store, ds):
            if ind not in nas or (ds == "rbi-handbook-states" and g not in RBI_GEOS):
                continue
            nas[ind].setdefault(g, {}).setdefault(period, Obs(float(r["value"]), ds, r["release_id"], r["ref"]))
    cpi = {p: Obs(float(r["value"]), "indicharts-cpi-linked", r["release_id"], r["ref"])
           for (ind, g, p), r in _live_rows(store, "indicharts-cpi-linked") if ind == "cpi_linked" and g == "IN"}
    mpi = {g: Obs(float(r["value"]), "niti-mpi", r["release_id"], r["ref"])
           for (ind, g, p), r in _live_rows(store, "niti-mpi") if ind == "mpi_headcount" and p == "2019-21"}
    rel = store.releases()
    ds_rows = tables.read(data_dir / "datasets.csv")
    manual = {d["id"] for d in ds_rows if d["arrives"] == "manual"}
    published: dict[str, date | None] = {d["id"]: None for d in ds_rows}
    reference: dict[str, str] = {}
    for r in sorted(rel, key=lambda r: r["fetched_at"]):
        reference[r["dataset_id"]] = r["reference"]
        if r["dataset_id"] in manual and r["published"]:
            published[r["dataset_id"]] = date.fromisoformat(r["published"])
    next_release: dict[str, tuple[date | None, str]] = {}
    for r in tables.read(data_dir / "release_calendar.csv"):
        if r["status"] != "waiting":
            continue
        when = date.fromisoformat(r["expected"]) if r["expected"] else None
        had = next_release.get(r["dataset_id"])
        if had is None or (when and (had[0] is None or when < had[0])):  # the earliest dated waiting release
            next_release[r["dataset_id"]] = (when, r["expected_basis"] if when else "")
    publisher = {s["id"]: s["publisher"] for s in tables.read(data_dir / "sources.csv")}
    document = {d["id"]: d["name"].rsplit(" (", 1)[-1].rstrip(")").capitalize() for d in ds_rows}   # "... (press note)"
    new_base: dict[str, NewBase] = {}
    for d in ds_rows:
        if d["base"] != NEW_BASE:
            continue
        for (ind, g, period), r in _live_rows(store, d["id"]):
            nb = new_base.setdefault(g, NewBase(publisher[d["source_id"]], published[d["id"]], document[d["id"]], {}))
            nb.series.setdefault(ind, {})[period] = Obs(float(r["value"]), d["id"], r["release_id"], r["ref"], r["flags"])
    return Inputs(
        names={g["id"]: g["name"] for g in geo}, types={g["id"]: g["type"] for g in geo},
        nas=nas, cpi=cpi, mpi=mpi,
        release_date={r["id"]: india_date(r["fetched_at"]) for r in rel},
        published=published, reference=reference, corrections=tables.read(data_dir / "corrections.csv"),
        next_release=next_release, new_base=new_base,
        base_status={r["geo_id"]: r for r in tables.read(data_dir / "state_base_year.csv")})


def last_updated(inp: Inputs, obs: Iterable[Obs]) -> date:
    return max(inp.release_date[o.release] for o in obs)
