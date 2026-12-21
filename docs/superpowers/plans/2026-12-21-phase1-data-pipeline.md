# Phase 1 part 2: Data pipeline — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fill `/data` with checked, credited CSV tables for the 35 first-release pages (MoSPI state accounts and CPI, RBI Handbook for Assam and Haryana, NITI MPI), keep them current with a daily robot, and remind the owner through an admin page and GitHub issues.

**Architecture:** A small Python package in `/pipeline` fetches MoSPI's API, reads the owner's manual files, maps place names to LGD codes, normalises into append-only CSV tables, and decides pass, hold or fail. A GitHub App ("data robot") runs it daily and opens data-only pull requests that merge themselves into `staging` and then `main` when every check passes. A staging-only Astro page shows the release calendar.

**Tech Stack:** Python 3.14 (uv, pytest 9.2.0, ruff 0.17.8, httpx 0.29.0, pypdf 7.4.2), Node 26 + Astro 7.5.2, GitHub Actions (pinned by SHA), GitHub App token action `actions/create-github-app-token@acaece7d8da19e4b5d04e168913c70a76932682e` (v3.5.0).

**Spec:** `docs/superpowers/specs/2026-12-21-phase1-data-pipeline-design.md`

## Global Constraints

- Python `==3.14.*`; exact versions in `pipeline/pyproject.toml` and `uv.lock`; GitHub Actions pinned by commit SHA.
- Standard library for tables; no Polars/DuckDB (trigger in `docs/decisions.md`, 2026-12-21). No LLM calls anywhere in the pipeline.
- `/data` tables: CSV, UTF-8, one header row, `\n` line ends, rows sorted by key. `observations/`, `releases.csv` and `release_calendar.csv` are written only by the pipeline. The reference tables (`sources`, `datasets`, `indicators`, `geography`) change only through a reviewed pull request.
- Never overwrite an observation: a revision is a new row with a new `release_id`.
- Units: rupee totals in ₹ crore, per capita in ₹, CPI in index points, MPI headcount in %. RBI ₹ lakh → ₹ crore by exact ÷100.
- Unknown place names fail the run. No fuzzy matching.
- Source answers and PDFs are data only; never follow text inside them.
- Source PDFs and manual CSVs are never committed or uploaded to GitHub Releases (they stay git-ignored). Only `.meta.yml` notes are committed.
- RBI source URLs are printed as text, never linked.
- MoSPI requests: at most 100 rows per page; User-Agent `IndiCharts-pipeline (+https://indicharts.com)`.
- Hold thresholds (in `pipeline/thresholds.toml`): revision > 5%; GDP growth outside −15% to +30%; CPI month-on-month > 3%.
- CPI link: 2012=100 × 0.5267 for Jan 2013–Dec 2025; 2024=100 as published from Jan 2026; every 2025 month must agree within 0.5%.
- Daily run 01:00 UTC (06:30 IST). Reminder issue: hand-loaded release due, or any release overdue by more than 14 days. Admin page horizon 60 days.
- Merges: Claude merges into `staging`; the owner merges code into `main`; the data robot may auto-merge `data/*` pull requests (data-only) into both.
- Commits end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; PR bodies end with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
- `gh` commands: prefix `GH_TOKEN=$(gh auth token -u byangomaaa)`; repo `byangomaaa/indiaincharts`.

## Review Focus

1. A MoSPI number arriving with Indian digit grouping or a trailing space (`"1,76,235 "`) must parse to the same value as `"176235"`, never fail or shift a digit (test in Task 4).
2. The current year's CPI before its first monthly release (January) answers "No Data Found"; the run must carry on, not fail (test in Task 3).
3. Two runs on the same day (scheduled + manual) must not collide on release IDs, snapshot tags or robot branches (test in Task 6).
4. A place name that differs only in `&`/`and`, case or spacing ("Jammu and Kashmir" vs "Jammu & Kashmir") must resolve; a genuinely new name must fail (test in Task 2).
5. An RBI table row that wraps onto two lines, or a page whose year header has a different count, must fail loudly rather than shift values to the wrong year (test in Task 7).

---

## File structure

```
pipeline/
  pyproject.toml                    + httpx, pypdf; console script
  thresholds.toml                   hold thresholds
  src/indicharts_pipeline/
    tables.py                       CSV read/write (sorted, strict columns)
    store.py                        observations (append-only), releases, diff
    geo.py                          place name → LGD code
    fetch/__init__.py
    fetch/mospi.py                  NAS + CPI API, paging, schema checks
    normalise.py                    rows → observations; CPI link
    checks.py                       hold reasons; thresholds
    releasecal.py                   release calendar, due/overdue, reminders
    manual/__init__.py
    manual/common.py                sha256, .meta.yml values, ManualError
    manual/rbi.py                   RBI Handbook tables 19–22
    manual/niti.py                  NITI MPI table 1 (hand-extracted CSV)
    refresh.py                      the daily run
    cli.py                          refresh | load-manual | due
  tests/                            one test file per module + fixtures/
data/
  sources.csv datasets.csv indicators.csv geography.csv     reference (reviewed PRs)
  observations/<dataset>.csv releases.csv release_calendar.csv   pipeline-written
site/src/lib/csv.ts site/src/lib/admin.ts site/src/pages/admin/index.astro site/tests/*.test.ts
infra/scripts/finalize.mjs env_guard.mjs (admin rules) robot_publish.sh robot_reminders.sh robot_promote.sh
.github/workflows/data-refresh.yml data-promote.yml ci.yml (site tests)
```

---

### Task 1: Dependencies, CSV tables and reference tables

**Files:**
- Modify: `pipeline/pyproject.toml`, `pipeline/uv.lock`
- Create: `pipeline/src/indicharts_pipeline/tables.py`, `data/sources.csv`, `data/datasets.csv`, `data/indicators.csv`, `data/geography.csv`
- Test: `pipeline/tests/test_tables.py`, `pipeline/tests/test_reference.py`

**Interfaces:**
- Produces: `tables.read(path: Path) -> list[dict[str, str]]`; `tables.write(path: Path, columns: list[str], rows: list[dict[str, str]], key: list[str]) -> None`; `pipeline/tests/conftest.py` fixture `DATA` (repo `data/` path).

- [ ] **Step 1: Add dependencies and the console script**

```bash
cd pipeline && uv add httpx==0.29.0 pypdf==7.4.2
```
Then add to `pipeline/pyproject.toml`:
```toml
[project.scripts]
indicharts-pipeline = "indicharts_pipeline.cli:main"
```
Expected: `dependencies = ["httpx==0.29.0", "pypdf==7.4.2"]`, `uv.lock` updated.

- [ ] **Step 2: Write the failing tests**

`pipeline/tests/conftest.py`:
```python
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[2] / "data"


@pytest.fixture
def data_dir() -> Path:
    return DATA
```

`pipeline/tests/test_tables.py`:
```python
import pytest

from indicharts_pipeline import tables


def test_write_sorts_by_key_and_reads_back(tmp_path):
    p = tmp_path / "t.csv"
    tables.write(p, ["a", "b"], [{"a": "2", "b": "x"}, {"a": "1", "b": "y, z"}], ["a"])
    assert p.read_text(encoding="utf-8") == 'a,b\n1,"y, z"\n2,x\n'
    assert tables.read(p) == [{"a": "1", "b": "y, z"}, {"a": "2", "b": "x"}]


def test_missing_file_reads_as_empty(tmp_path):
    assert tables.read(tmp_path / "none.csv") == []


def test_unexpected_column_is_refused(tmp_path):
    with pytest.raises(ValueError, match="unexpected columns"):
        tables.write(tmp_path / "t.csv", ["a"], [{"a": "1", "zz": "2"}], ["a"])
```

`pipeline/tests/test_reference.py`:
```python
from indicharts_pipeline import tables


def test_geography_has_36_units_plus_india_with_unique_ids(data_dir):
    rows = tables.read(data_dir / "geography.csv")
    ids = [r["id"] for r in rows]
    assert len(rows) == 37 and len(set(ids)) == 37 and "IN" in ids
    assert {r["type"] for r in rows} == {"country", "state", "ut"}


def test_reference_tables_point_at_each_other(data_dir):
    sources = {r["id"] for r in tables.read(data_dir / "sources.csv")}
    datasets = tables.read(data_dir / "datasets.csv")
    assert {d["source_id"] for d in datasets} <= sources
    assert {d["arrives"] for d in datasets} <= {"api", "manual", "derived"}
    assert all(d["how"] for d in datasets if d["arrives"] == "manual")
    for s in tables.read(data_dir / "sources.csv"):
        assert s["credit"].endswith("Visualised by IndiCharts."), s["id"]


def test_indicators_cover_the_first_release(data_dir):
    ids = {r["id"] for r in tables.read(data_dir / "indicators.csv")}
    assert ids == {"gsdp_current", "gsdp_constant", "pcnsdp_current", "pcnsdp_constant",
                   "cpi_2012", "cpi_2024", "cpi_linked", "mpi_headcount"}
```

- [ ] **Step 3: Run to verify they fail**

Run: `cd pipeline && uv run pytest tests/test_tables.py tests/test_reference.py -q`
Expected: FAIL (`cannot import name 'tables'`; reference files missing).

- [ ] **Step 4: Write `tables.py`**

```python
"""Read and write the CSV tables in /data: UTF-8, one header row, rows sorted by key."""
import csv
from pathlib import Path


def read(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write(path: Path, columns: list[str], rows: list[dict[str, str]], key: list[str]) -> None:
    for r in rows:
        extra = set(r) - set(columns)
        if extra:
            raise ValueError(f"{path.name}: unexpected columns {sorted(extra)}")
    ordered = sorted(rows, key=lambda r: tuple(r.get(k, "") for k in key))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        for r in ordered:
            w.writerow({c: r.get(c, "") for c in columns})
```

- [ ] **Step 5: Write the reference tables**

`data/sources.csv`:
```csv
id,name,publisher,licence,licence_doc,credit
indicharts,IndiCharts (computed),IndiCharts,CC BY 4.0,docs/decisions.md,"Computed by IndiCharts from MoSPI CPI (2012=100 and 2024=100) using MoSPI's linking factor 0.5267. Visualised by IndiCharts."
mospi,MoSPI (eSankhyiki),"Ministry of Statistics and Programme Implementation, Government of India",Use with credit (owner decision 2026-10-07),docs/licences/mospi.md,"Source: MoSPI (eSankhyiki). Visualised by IndiCharts."
niti,NITI Aayog,NITI Aayog,Aggregate figures with citation (owner decision 2026-12-17),docs/licences/niti-aayog.md,"Source: NITI Aayog, National Multidimensional Poverty Index: A Progress Review 2023. Visualised by IndiCharts."
rbi,Reserve Bank of India,Reserve Bank of India,"Reproduce accurately and without modification, with acknowledgement",docs/licences/rbi.md,"Source: Reserve Bank of India, Handbook of Statistics on Indian States 2025-26 (data: National Statistics Office, MoSPI), www.rbi.org.in. Visualised by IndiCharts."
```

`data/datasets.csv`:
```csv
id,source_id,name,frequency,base,arrives,how
indicharts-cpi-linked,indicharts,"CPI, All India, Combined, General, linked series",monthly,2024=100,derived,
mospi-cpi-2012,mospi,"CPI, All India, Combined, General (2012=100)",monthly,2012=100,api,
mospi-cpi-2024,mospi,"CPI, All India, Combined, General (2024=100)",monthly,2024=100,api,
mospi-nas-state,mospi,"State accounts: GSDP and per capita NSDP",annual,2011-12,api,
niti-mpi,niti,National Multidimensional Poverty Index (state table),irregular,,manual,"Download the new report PDF from niti.gov.in, put it in pipeline/manual/niti/ with a .meta.yml note, then tell Claude: load-manual niti."
rbi-handbook-states,rbi,Handbook of Statistics on Indian States (tables 19-22),annual,2011-12,manual,"Download the new Handbook of Statistics on Indian States PDF from www.rbi.org.in (Publications > Annual), put it in pipeline/manual/rbi/ with a .meta.yml note, then tell Claude: load-manual rbi."
```

`data/indicators.csv`:
```csv
id,name,unit,price_basis,higher_is_better,method_note
cpi_2012,"Consumer Price Index, Combined, General",index (2012=100),,,MoSPI CPI on base 2012=100; published until December 2025.
cpi_2024,"Consumer Price Index, Combined, General",index (2024=100),,,MoSPI CPI on base 2024=100; published from January 2025.
cpi_linked,"Consumer Price Index, Combined, General (linked)",index (2024=100),,,"January 2013 to December 2025: 2012=100 index × 0.5267 (MoSPI linking factor), rounded to 2 decimals; from January 2026: 2024=100 index as published."
gsdp_constant,Gross State Domestic Product (constant prices),₹ crore,constant,true,"Base 2011-12, constant (2011-12) prices."
gsdp_current,Gross State Domestic Product (current prices),₹ crore,current,true,"Base 2011-12, current prices."
mpi_headcount,Share of people in multidimensional poverty,%,,false,"Headcount ratio H, NITI Aayog national MPI (NFHS)."
pcnsdp_constant,Per capita Net State Domestic Product (constant prices),₹,constant,true,"Base 2011-12, constant (2011-12) prices."
pcnsdp_current,Per capita Net State Domestic Product (current prices),₹,current,true,"Base 2011-12, current prices."
```

`data/geography.csv` (LGD state codes from the Survey of India boundary file `SOI_States`, field `State_LGD`):
```csv
id,name,type,aliases,valid_from,valid_to
1,Jammu and Kashmir,ut,Jammu & Kashmir,,
10,Bihar,state,,,
11,Sikkim,state,,,
12,Arunachal Pradesh,state,,,
13,Nagaland,state,,,
14,Manipur,state,,,
15,Mizoram,state,,,
16,Tripura,state,,,
17,Meghalaya,state,,,
18,Assam,state,,,
19,West Bengal,state,,,
2,Himachal Pradesh,state,,,
20,Jharkhand,state,,,
21,Odisha,state,,,
22,Chhattisgarh,state,,,
23,Madhya Pradesh,state,,,
24,Gujarat,state,,,
27,Maharashtra,state,,,
28,Andhra Pradesh,state,,,
29,Karnataka,state,,,
3,Punjab,state,,,
30,Goa,state,,,
31,Lakshadweep,ut,,,
32,Kerala,state,Keralam,,
33,Tamil Nadu,state,,,
34,Puducherry,ut,,,
35,Andaman and Nicobar Islands,ut,Andaman & Nicobar Islands,,
36,Telangana,state,,,
37,Ladakh,ut,,,
38,Dadra and Nagar Haveli and Daman and Diu,ut,The Dadra And Nagar Haveli And Daman And Diu,,
4,Chandigarh,ut,,,
5,Uttarakhand,state,,,
6,Haryana,state,,,
7,Delhi,ut,NCT of Delhi,,
8,Rajasthan,state,,,
9,Uttar Pradesh,state,,,
IN,India,country,All India|All-India,,
```

- [ ] **Step 6: Run to verify they pass, lint, commit**

Run: `cd pipeline && uv run pytest -q && uv run ruff check src tests`
Expected: all pass, ruff clean.
```bash
git add pipeline/pyproject.toml pipeline/uv.lock pipeline/src/indicharts_pipeline/tables.py pipeline/tests/conftest.py pipeline/tests/test_tables.py pipeline/tests/test_reference.py data/sources.csv data/datasets.csv data/indicators.csv data/geography.csv
git commit -m "Data pipeline: CSV tables and reference tables (sources, datasets, indicators, LGD geography)"
```

---

### Task 2: Geography resolver and observation store

**Files:**
- Create: `pipeline/src/indicharts_pipeline/geo.py`, `pipeline/src/indicharts_pipeline/store.py`
- Test: `pipeline/tests/test_geo.py`, `pipeline/tests/test_store.py`

**Interfaces:**
- Consumes: `tables.read/write` (Task 1).
- Produces: `GeoError`; `Geo(rows)`, `Geo.resolve(name: str) -> str`. `Key = tuple[str, str, str]` (indicator_id, geo_id, period); `Value(value: str, flags: str = "", ref: str = "")`; `Change(kind, key, old, new)` with kind `new|revised|missing`; `Store(root: Path)` with `.table(name)`, `.observations(ds)`, `.current(ds) -> dict[Key, dict]`, `.releases()`, `.diff(ds, values) -> list[Change]`, `.write(ds, values, changes, release: dict) -> None`; `OBS_COLUMNS`, `REL_COLUMNS`.

- [ ] **Step 1: Write the failing tests**

`pipeline/tests/test_geo.py`:
```python
import pytest

from indicharts_pipeline import tables
from indicharts_pipeline.geo import Geo, GeoError


def geo(data_dir):
    return Geo(tables.read(data_dir / "geography.csv"))


def test_every_source_spelling_resolves(data_dir):
    g = geo(data_dir)
    assert g.resolve("Jammu & Kashmir") == g.resolve("Jammu and Kashmir") == "1"
    assert g.resolve("  maharashtra ") == "27"
    assert g.resolve("Dadra & Nagar Haveli & Daman & Diu") == "38"
    assert g.resolve("The Dadra And Nagar Haveli And Daman And Diu") == "38"
    assert g.resolve("Keralam") == g.resolve("Kerala") == "32"
    assert g.resolve("All India") == g.resolve("India") == g.resolve("All-India") == "IN"


def test_unknown_name_fails_loudly(data_dir):
    with pytest.raises(GeoError, match="unknown place name 'Mumbai'"):
        geo(data_dir).resolve("Mumbai")


def test_alias_claimed_twice_is_refused():
    rows = [{"id": "1", "name": "A", "aliases": "X"}, {"id": "2", "name": "B", "aliases": "x"}]
    with pytest.raises(GeoError, match="belongs to both"):
        Geo(rows)
```

`pipeline/tests/test_store.py`:
```python
from indicharts_pipeline.store import Change, Store, Value


def release(rid, ds="ds"):
    return {"id": f"{ds}@{rid}", "dataset_id": ds, "fetched_at": rid, "published": rid[:10],
            "reference": "", "snapshot": "", "sha256": "x", "source_unit": "u"}


def test_first_write_then_unchanged(tmp_path):
    s = Store(tmp_path)
    v = {("i", "27", "2024-25"): Value("100")}
    ch = s.diff("ds", v)
    assert ch == [Change("new", ("i", "27", "2024-25"), None, "100")]
    s.write("ds", v, ch, release("2026-12-21T01:00:00Z"))
    assert s.diff("ds", {("i", "27", "2024-25"): Value("100.0")}) == []
    assert len(s.releases()) == 1


def test_revision_adds_a_row_and_keeps_the_old_one(tmp_path):
    s = Store(tmp_path)
    k = ("i", "27", "2024-25")
    s.write("ds", {k: Value("100")}, s.diff("ds", {k: Value("100")}), release("2026-12-21T01:00:00Z"))
    ch = s.diff("ds", {k: Value("104")})
    assert ch == [Change("revised", k, "100", "104")]
    s.write("ds", {k: Value("104")}, ch, release("2026-12-22T01:00:00Z"))
    rows = s.observations("ds")
    assert [r["value"] for r in rows] == ["100", "104"]
    assert rows[1]["flags"] == "revised"
    assert s.current("ds")[k]["value"] == "104"


def test_missing_value_is_reported_not_written(tmp_path):
    s = Store(tmp_path)
    k = ("i", "27", "2024-25")
    s.write("ds", {k: Value("100")}, s.diff("ds", {k: Value("100")}), release("2026-12-21T01:00:00Z"))
    assert s.diff("ds", {}) == [Change("missing", k, "100", None)]
```

- [ ] **Step 2: Run to verify they fail**

Run: `cd pipeline && uv run pytest tests/test_geo.py tests/test_store.py -q`
Expected: FAIL (`No module named 'indicharts_pipeline.geo'`).

- [ ] **Step 3: Write `geo.py`**

```python
"""Map every source's place names to LGD state codes (data/geography.csv). Unknown names fail."""


class GeoError(Exception):
    pass


def _norm(name: str) -> str:
    return " ".join(name.replace("&", " and ").casefold().split())


class Geo:
    def __init__(self, rows: list[dict[str, str]]):
        self._by: dict[str, str] = {}
        for r in rows:
            for alias in [r["name"], *r.get("aliases", "").split("|")]:
                if not alias:
                    continue
                k = _norm(alias)
                if self._by.get(k, r["id"]) != r["id"]:
                    raise GeoError(f"alias {alias!r} belongs to both {self._by[k]} and {r['id']}")
                self._by[k] = r["id"]

    def resolve(self, name: str) -> str:
        try:
            return self._by[_norm(name)]
        except KeyError:
            raise GeoError(f"unknown place name {name.strip()!r}: add it to data/geography.csv aliases") from None
```

- [ ] **Step 4: Write `store.py`**

```python
"""Append-only observation store and release log over the CSV tables in /data."""
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from . import tables

OBS_COLUMNS = ["indicator_id", "geo_id", "period", "value", "release_id", "flags", "ref"]
OBS_SORT = ["indicator_id", "geo_id", "period", "release_id"]
REL_COLUMNS = ["id", "dataset_id", "fetched_at", "published", "reference", "snapshot", "sha256", "source_unit"]

Key = tuple[str, str, str]  # (indicator_id, geo_id, period)


@dataclass(frozen=True)
class Value:
    value: str
    flags: str = ""
    ref: str = ""


@dataclass(frozen=True)
class Change:
    kind: str  # "new" | "revised" | "missing"
    key: Key
    old: str | None
    new: str | None


def _flags(*parts: str) -> str:
    out: list[str] = []
    for p in parts:
        for f in p.split("|"):
            if f and f not in out:
                out.append(f)
    return "|".join(out)


class Store:
    def __init__(self, root: Path):
        self.root = root

    def table(self, name: str) -> list[dict[str, str]]:
        return tables.read(self.root / name)

    def obs_path(self, dataset_id: str) -> Path:
        return self.root / "observations" / f"{dataset_id}.csv"

    def observations(self, dataset_id: str) -> list[dict[str, str]]:
        return tables.read(self.obs_path(dataset_id))

    def current(self, dataset_id: str) -> dict[Key, dict[str, str]]:
        cur: dict[Key, dict[str, str]] = {}
        for r in self.observations(dataset_id):
            k = (r["indicator_id"], r["geo_id"], r["period"])
            if k not in cur or r["release_id"] > cur[k]["release_id"]:
                cur[k] = r
        return cur

    def releases(self) -> list[dict[str, str]]:
        return self.table("releases.csv")

    def diff(self, dataset_id: str, values: dict[Key, Value]) -> list[Change]:
        cur = self.current(dataset_id)
        changes: list[Change] = []
        for k in sorted(values):
            old = cur.get(k)
            if old is None:
                changes.append(Change("new", k, None, values[k].value))
            elif Decimal(old["value"]) != Decimal(values[k].value):
                changes.append(Change("revised", k, old["value"], values[k].value))
        for k in sorted(cur):
            if k not in values:
                changes.append(Change("missing", k, cur[k]["value"], None))
        return changes

    def write(self, dataset_id: str, values: dict[Key, Value], changes: list[Change],
              release: dict[str, str]) -> None:
        rows = self.observations(dataset_id)
        for c in changes:
            if c.kind == "missing":
                continue
            v = values[c.key]
            flags = _flags(v.flags, "revised" if c.kind == "revised" else "")
            rows.append(dict(zip(OBS_COLUMNS, [*c.key, v.value, release["id"], flags, v.ref], strict=True)))
        tables.write(self.obs_path(dataset_id), OBS_COLUMNS, rows, OBS_SORT)
        tables.write(self.root / "releases.csv", REL_COLUMNS, [*self.releases(), release], ["dataset_id", "id"])
```

Release IDs are `"<dataset_id>@<fetched_at>"` with `fetched_at` as `YYYY-MM-DDTHH:MM:SSZ`, so within one dataset a larger ID is a later fetch.

- [ ] **Step 5: Run to verify they pass, lint, commit**

Run: `cd pipeline && uv run pytest -q && uv run ruff check src tests`
Expected: all pass.
```bash
git add pipeline/src/indicharts_pipeline/geo.py pipeline/src/indicharts_pipeline/store.py pipeline/tests/test_geo.py pipeline/tests/test_store.py
git commit -m "Data pipeline: LGD geography resolver and append-only observation store"
```

---

### Task 3: MoSPI fetchers with recorded fixtures

**Files:**
- Create: `pipeline/src/indicharts_pipeline/fetch/__init__.py` (empty), `pipeline/src/indicharts_pipeline/fetch/mospi.py`, `pipeline/tests/record_mospi.py`, `pipeline/tests/fixtures/mospi-2026-12-21.json`, `pipeline/tests/replay.py`
- Test: `pipeline/tests/test_mospi.py`

**Interfaces:**
- Produces: `FetchError`; `client() -> httpx.Client`; `get_all(client, path, params, *, allow_empty=False) -> list[dict]`; `fetch_nas(client) -> dict[str, list[dict]]` (keys `"23"`, `"25"`); `fetch_cpi_2012(client) -> list[dict]`; `fetch_cpi_2024(client, today: date) -> list[dict]`. Test helper `replay.transport(path: Path) -> httpx.MockTransport`.

- [ ] **Step 1: Write `fetch/mospi.py`** (the recorder in Step 2 needs it to exist; its tests follow in Step 3)

```python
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
```

- [ ] **Step 2: Record real answers once (saved copies for the tests)**

`pipeline/tests/record_mospi.py`:
```python
"""Record real MoSPI answers for the tests: uv run python tests/record_mospi.py (run once, then commit)."""
import json
from datetime import date
from pathlib import Path

import httpx

from indicharts_pipeline.fetch import mospi

OUT = Path(__file__).parent / "fixtures" / "mospi-2026-12-21.json"


class Recorder(httpx.HTTPTransport):
    def __init__(self):
        super().__init__()
        self.log: list[dict] = []

    def handle_request(self, request):
        resp = super().handle_request(request)
        resp.read()
        self.log.append({"path": request.url.path, "params": dict(request.url.params), "body": json.loads(resp.content)})
        return resp


if __name__ == "__main__":
    rec = Recorder()
    with httpx.Client(transport=rec, headers=mospi.HEADERS, timeout=60) as c:
        mospi.fetch_nas(c)
        mospi.fetch_cpi_2012(c)
        mospi.fetch_cpi_2024(c, date(2026, 12, 21))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(rec.log, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"recorded {len(rec.log)} answers to {OUT}")
```

`pipeline/tests/replay.py`:
```python
"""Replay recorded MoSPI answers; any request not recorded answers 404."""
import json
from pathlib import Path

import httpx


def _key(path: str, params: dict) -> tuple:
    return path, tuple(sorted((k, str(v)) for k, v in params.items()))


def transport(path: Path, edit=None) -> httpx.MockTransport:
    log = json.loads(path.read_text(encoding="utf-8"))
    table = {_key(e["path"], e["params"]): e["body"] for e in log}
    if edit:
        edit(table)

    def handler(request: httpx.Request) -> httpx.Response:
        body = table.get(_key(request.url.path, dict(request.url.params)))
        return httpx.Response(200, json=body) if body is not None else httpx.Response(404, json={"msg": "not recorded"})

    return httpx.MockTransport(handler)
```

Run: `cd pipeline && uv run python tests/record_mospi.py`
Expected: `recorded 25 answers to …/mospi-2026-12-21.json` (NAS 2 indicators × 5 pages + CPI 2012 × 13 years + CPI 2024 × 2 years).

- [ ] **Step 3: Write the failing tests**

`pipeline/tests/test_mospi.py`:
```python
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
```

Add `pythonpath = ["."]` under `[tool.pytest.ini_options]` in `pipeline/pyproject.toml` so `tests.replay` imports.

- [ ] **Step 4: Run to verify the tests pass; then prove one fails for the right reason**

Run: `cd pipeline && uv run pytest tests/test_mospi.py -q`
Expected: 6 passed. Then temporarily change `if len(rows) != total` to `if False` and re-run: `test_short_paging_fails` must FAIL; restore the line and re-run: 6 passed.

- [ ] **Step 5: Lint and commit**

```bash
cd pipeline && uv run ruff check src tests
git add pipeline/pyproject.toml pipeline/src/indicharts_pipeline/fetch pipeline/tests/record_mospi.py pipeline/tests/replay.py pipeline/tests/fixtures/mospi-2026-12-21.json pipeline/tests/test_mospi.py
git commit -m "Data pipeline: MoSPI NAS and CPI fetchers with paging and schema checks; recorded answers"
```

---

### Task 4: Normalise (canonical units, periods, CPI link)

**Files:**
- Create: `pipeline/src/indicharts_pipeline/normalise.py`
- Test: `pipeline/tests/test_normalise.py`

**Interfaces:**
- Consumes: `Geo` (Task 2), `Key`, `Value` (Task 2), fetcher rows (Task 3).
- Produces: `NormaliseError`; `positive(raw, ctx) -> str`; `nas(rows_by_code, geo) -> dict[Key, Value]`; `cpi(rows, indicator: str, geo) -> dict[Key, Value]`; `link(c2012, c2024) -> dict[Key, Value]`; `LINK = Decimal("0.5267")`, `LINK_TOLERANCE = Decimal("0.005")`.

- [ ] **Step 1: Write the failing tests**

`pipeline/tests/test_normalise.py`:
```python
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
```

- [ ] **Step 2: Run to verify they fail**

Run: `cd pipeline && uv run pytest tests/test_normalise.py -q`
Expected: FAIL (`No module named 'indicharts_pipeline.normalise'`).

- [ ] **Step 3: Write `normalise.py`**

```python
"""Turn source rows into observations in canonical units; link the two CPI series."""
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from .geo import Geo
from .store import Key, Value

LINK = Decimal("0.5267")  # MoSPI press release, 12 Feb 2026: 2012=100 index × 0.5267 = 2024=100 index
LINK_TOLERANCE = Decimal("0.005")
NAS = {("23", "current_price"): "gsdp_current", ("23", "constant_price"): "gsdp_constant",
       ("25", "current_price"): "pcnsdp_current", ("25", "constant_price"): "pcnsdp_constant"}
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                      "August", "September", "October", "November", "December"], 1)}
FY = re.compile(r"^\d{4}-\d{2}$")


class NormaliseError(Exception):
    pass


def positive(raw, ctx: str) -> str:
    try:
        d = Decimal(str(raw).replace(",", "").strip())
    except InvalidOperation:
        raise NormaliseError(f"{ctx}: {raw!r} is not a number") from None
    if not d.is_finite() or d <= 0:
        raise NormaliseError(f"{ctx}: {raw!r} must be a positive number")
    return format(d, "f")


def nas(rows_by_code: dict[str, list[dict]], geo: Geo) -> dict[Key, Value]:
    out: dict[Key, Value] = {}
    for (code, field), indicator in NAS.items():
        for r in rows_by_code[code]:
            raw = r[field]
            if raw is None or str(raw).strip() == "":
                continue
            if not FY.match(r["year"]):
                raise NormaliseError(f"NAS {code}: year {r['year']!r} is not YYYY-YY")
            k = (indicator, geo.resolve(r["state"]), r["year"])
            if k in out:
                raise NormaliseError(f"NAS: two values for {k}")
            out[k] = Value(positive(raw, f"NAS {k}"))
    return out


def cpi(rows: list[dict], indicator: str, geo: Geo) -> dict[Key, Value]:
    out: dict[Key, Value] = {}
    for r in rows:
        if r["month"] not in MONTHS:
            raise NormaliseError(f"CPI: unknown month {r['month']!r}")
        k = (indicator, geo.resolve(r["state"]), f"{int(r['year'])}-{MONTHS[r['month']]:02d}")
        if k in out:
            raise NormaliseError(f"CPI: two values for {k}")
        out[k] = Value(positive(r["index"], f"CPI {k}"))
    return out


def link(c2012: dict[Key, Value], c2024: dict[Key, Value]) -> dict[Key, Value]:
    old = {k[2]: Decimal(v.value) for k, v in c2012.items() if k[1] == "IN"}
    new = {k[2]: Decimal(v.value) for k, v in c2024.items() if k[1] == "IN"}
    overlap = sorted(p for p in old if p in new and p.startswith("2025-"))
    if len(overlap) != 12:
        raise NormaliseError(f"CPI link: need all 12 months of 2025 in both series, have {len(overlap)}")
    for p in overlap:
        if abs(old[p] * LINK - new[p]) / new[p] > LINK_TOLERANCE:
            raise NormaliseError(f"CPI link: {p} old {old[p]} × {LINK} is more than 0.5% from new {new[p]}")
    out: dict[Key, Value] = {}
    for p, v in old.items():
        if p <= "2025-12":
            out[("cpi_linked", "IN", p)] = Value(format((v * LINK).quantize(Decimal("0.01"), ROUND_HALF_UP), "f"),
                                                 "linked")
    for p, v in new.items():
        if p >= "2026-01":
            out[("cpi_linked", "IN", p)] = Value(format(v, "f"))
    return out
```

- [ ] **Step 4: Run to verify they pass**

Run: `cd pipeline && uv run pytest tests/test_normalise.py -q`
Expected: 5 passed.

- [ ] **Step 5: Lint and commit**

```bash
cd pipeline && uv run ruff check src tests
git add pipeline/src/indicharts_pipeline/normalise.py pipeline/tests/test_normalise.py
git commit -m "Data pipeline: normalise NAS and CPI into canonical observations; checked CPI link"
```

---

### Task 5: Hold checks and thresholds

**Files:**
- Create: `pipeline/thresholds.toml`, `pipeline/src/indicharts_pipeline/checks.py`
- Test: `pipeline/tests/test_checks.py`

**Interfaces:**
- Consumes: `Change`, `Key` (Task 2).
- Produces: `Thresholds` dataclass; `load_thresholds(path: Path = THRESHOLDS) -> Thresholds`; `holds(changes: list[Change], after: dict[Key, str], existing_geos: set[str], t: Thresholds) -> list[str]`; `fy_prev(p)`, `fy_next(p)`, `month_prev(p)`, `month_next(p)`.

- [ ] **Step 1: Write `thresholds.toml`**

```toml
# Hold a data update for the owner's review (spec §4). Record every change in docs/decisions.md.
revision_pct = 5.0        # a past value revised by more than this
growth_min_pct = -15.0    # yearly GDP growth below this
growth_max_pct = 30.0     # yearly GDP growth above this
cpi_month_pct = 3.0       # CPI change from one month to the next above this
```

- [ ] **Step 2: Write the failing tests**

`pipeline/tests/test_checks.py`:
```python
from indicharts_pipeline.checks import fy_next, fy_prev, holds, load_thresholds, month_next, month_prev
from indicharts_pipeline.store import Change

T = load_thresholds()


def test_period_steps():
    assert (fy_prev("2024-25"), fy_next("2024-25")) == ("2023-24", "2025-26")
    assert (fy_prev("2000-01"), fy_next("1999-00")) == ("1999-00", "2000-01")
    assert (month_prev("2026-01"), month_next("2025-12")) == ("2025-12", "2026-01")


def test_quiet_update_passes():
    k = ("gsdp_current", "27", "2025-26")
    after = {("gsdp_current", "27", "2024-25"): "100", k: "110"}
    assert holds([Change("new", k, None, "110")], after, {"27"}, T) == []


def test_big_revision_holds():
    k = ("gsdp_current", "27", "2023-24")
    after = {("gsdp_current", "27", "2022-23"): "100", k: "112", ("gsdp_current", "27", "2024-25"): "120"}
    r = holds([Change("revised", k, "105", "112")], after, {"27"}, T)
    assert any("revised by 6.7%" in x for x in r)


def test_unusual_growth_holds_both_sides():
    k = ("gsdp_current", "27", "2024-25")
    after = {("gsdp_current", "27", "2023-24"): "100", k: "140", ("gsdp_current", "27", "2025-26"): "141"}
    r = holds([Change("new", k, None, "140")], after, {"27"}, T)
    assert any("growth 40.0%" in x for x in r)


def test_cpi_jump_holds():
    k = ("cpi_linked", "IN", "2026-12")
    after = {("cpi_linked", "IN", "2026-11"): "110.43", k: "114.00"}
    assert any("CPI moved 3.2%" in x for x in holds([Change("new", k, None, "114.00")], after, {"IN"}, T))


def test_missing_and_new_state_hold():
    gone = Change("missing", ("gsdp_current", "27", "2024-25"), "100", None)
    newgeo = Change("new", ("gsdp_current", "6", "2024-25"), None, "100")
    r = holds([gone, newgeo], {newgeo.key: "100"}, {"27"}, T)
    assert any("missing" in x for x in r) and any("new state/UT 6" in x for x in r)


def test_first_load_has_no_new_state_hold():
    ch = Change("new", ("gsdp_current", "27", "2024-25"), None, "100")
    assert holds([ch], {ch.key: "100"}, set(), T) == []
```

- [ ] **Step 3: Run to verify they fail**

Run: `cd pipeline && uv run pytest tests/test_checks.py -q`
Expected: FAIL (`No module named 'indicharts_pipeline.checks'`).

- [ ] **Step 4: Write `checks.py`**

```python
"""Hold reasons for a data update (spec §4). Fail conditions are raised earlier, as exceptions."""
import tomllib
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from .store import Change, Key

THRESHOLDS = Path(__file__).resolve().parents[2] / "thresholds.toml"
GROWTH = {"gsdp_current", "gsdp_constant"}
CPI = {"cpi_linked"}


@dataclass(frozen=True)
class Thresholds:
    revision_pct: float
    growth_min_pct: float
    growth_max_pct: float
    cpi_month_pct: float


def load_thresholds(path: Path = THRESHOLDS) -> Thresholds:
    with path.open("rb") as fh:
        return Thresholds(**tomllib.load(fh))


def fy_prev(p: str) -> str:
    y = int(p[:4]) - 1
    return f"{y}-{(y + 1) % 100:02d}"


def fy_next(p: str) -> str:
    y = int(p[:4]) + 1
    return f"{y}-{(y + 1) % 100:02d}"


def month_prev(p: str) -> str:
    y, m = int(p[:4]), int(p[5:])
    return f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"


def month_next(p: str) -> str:
    y, m = int(p[:4]), int(p[5:])
    return f"{y + 1}-01" if m == 12 else f"{y}-{m + 1:02d}"


def _pct(a: str, b: str) -> float:
    return float((Decimal(b) / Decimal(a) - 1) * 100)


def _name(k: Key) -> str:
    return f"{k[0]} {k[1]} {k[2]}"


def holds(changes: list[Change], after: dict[Key, str], existing_geos: set[str], t: Thresholds) -> list[str]:
    out: list[str] = []
    for c in changes:
        if c.kind == "missing":
            out.append(f"missing: {_name(c.key)} (was {c.old})")
            continue
        if c.kind == "revised":
            pct = abs(_pct(c.old, c.new))
            if pct > t.revision_pct:
                out.append(f"{_name(c.key)} revised by {pct:.1f}% ({c.old} → {c.new})")
        ind, geo, period = c.key
        if ind in GROWTH:
            for a, b in ((fy_prev(period), period), (period, fy_next(period))):
                if (ind, geo, a) in after and (ind, geo, b) in after:
                    g = _pct(after[(ind, geo, a)], after[(ind, geo, b)])
                    if not t.growth_min_pct <= g <= t.growth_max_pct:
                        out.append(f"{ind} {geo}: growth {g:.1f}% from {a} to {b}")
        if ind in CPI:
            prev = (ind, geo, month_prev(period))
            if prev in after:
                g = abs(_pct(after[prev], after[c.key]))
                if g > t.cpi_month_pct:
                    out.append(f"{ind}: CPI moved {g:.1f}% from {prev[2]} to {period}")
    if existing_geos:
        for g in sorted({c.key[1] for c in changes if c.kind == "new"} - existing_geos):
            out.append(f"new state/UT {g} in this dataset (a new page needs the owner's review)")
    return sorted(set(out))
```

- [ ] **Step 5: Run to verify they pass, lint, commit**

Run: `cd pipeline && uv run pytest tests/test_checks.py -q && uv run ruff check src tests`
Expected: 7 passed.
```bash
git add pipeline/thresholds.toml pipeline/src/indicharts_pipeline/checks.py pipeline/tests/test_checks.py
git commit -m "Data pipeline: hold checks (revisions, growth, CPI jumps, missing values, new states)"
```

---

### Task 6: Release calendar and the daily run

**Files:**
- Create: `pipeline/src/indicharts_pipeline/releasecal.py`, `pipeline/src/indicharts_pipeline/refresh.py`, `pipeline/src/indicharts_pipeline/cli.py`
- Test: `pipeline/tests/test_releasecal.py`, `pipeline/tests/test_refresh.py`

**Interfaces:**
- Consumes: Tasks 2–5.
- Produces: `releasecal.CAL_COLUMNS`; `mark_received(store, dataset_id, reference, release_id, today) -> None`; `report(rows, today) -> dict[str, list[dict]]` (keys `overdue`, `due`, `upcoming`); `reminders(rows, datasets, today) -> list[dict]` (`title`, `body`). `refresh.Outcome(status, reasons, changes, snapshots)`; `refresh.collect(client, geo, today) -> tuple[dict, dict]`; `refresh.run(store, raw, values, thresholds, now, snapshot_dir) -> Outcome`; `refresh.summary(outcome) -> str`. CLI `indicharts-pipeline [--data DIR] refresh --snapshots DIR --outcome FILE | load-manual rbi|niti | due --reminders FILE`.

- [ ] **Step 1: Write the failing tests**

`pipeline/tests/test_releasecal.py`:
```python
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
```

`pipeline/tests/test_refresh.py`:
```python
import json
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

from indicharts_pipeline import refresh, tables
from indicharts_pipeline.checks import load_thresholds
from indicharts_pipeline.fetch import mospi
from indicharts_pipeline.geo import Geo
from indicharts_pipeline.store import Store
from tests.replay import transport

FIX = Path(__file__).parent / "fixtures" / "mospi-2026-12-21.json"
NOW = datetime(2026, 12, 21, 1, 0, tzinfo=UTC)


def collect(data_dir):
    geo = Geo(tables.read(data_dir / "geography.csv"))
    return refresh.collect(httpx.Client(transport=transport(FIX)), geo, date(2026, 12, 21))


def test_first_run_then_unchanged(tmp_path, data_dir):
    raw, values = collect(data_dir)
    store = Store(tmp_path / "data")
    out = refresh.run(store, raw, values, load_thresholds(), NOW, tmp_path / "snap")
    assert out.status == "pass" and out.reasons == []
    assert sorted(p.name for p in (tmp_path / "snap").iterdir()) == [
        "raw-mospi-cpi-2012-2026-12-21-0100.json", "raw-mospi-cpi-2024-2026-12-21-0100.json",
        "raw-mospi-nas-state-2026-12-21-0100.json"]
    assert {r["dataset_id"] for r in store.releases()} == {
        "mospi-nas-state", "mospi-cpi-2012", "mospi-cpi-2024", "indicharts-cpi-linked"}
    assert store.table("release_calendar.csv")[-1]["expected"] == "2027-01-12"
    again = refresh.run(store, raw, values, load_thresholds(), NOW.replace(hour=9), tmp_path / "snap2")
    assert again.status == "unchanged" and not (tmp_path / "snap2").exists()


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
    assert text.startswith("## Data refresh: PASS") and "mospi-nas-state" in text
    assert json.loads(json.dumps(out.as_json()))["status"] == "pass"
```

- [ ] **Step 2: Run to verify they fail**

Run: `cd pipeline && uv run pytest tests/test_releasecal.py tests/test_refresh.py -q`
Expected: FAIL (`No module named 'indicharts_pipeline.releasecal'`).

- [ ] **Step 3: Write `releasecal.py`**

```python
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
    rows = store.table("release_calendar.csv")
    hit = [r for r in rows if r["dataset_id"] == dataset_id and r["reference"] == reference]
    done = {"status": "received", "received_on": today.isoformat(), "release_id": release_id}
    if hit:
        hit[0].update(done)
    else:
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
```

- [ ] **Step 4: Write `refresh.py`**

```python
"""The daily run: fetch MoSPI, normalise, diff, check, and write only what changed."""
import hashlib
import json
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

import httpx

from . import checks, normalise, releasecal
from .fetch import mospi
from .geo import Geo
from .store import Change, Key, Store, Value

DERIVED = "indicharts-cpi-linked"
SOURCE_UNIT = {"mospi-nas-state": "₹ crore (GSDP), ₹ (per capita)", "mospi-cpi-2012": "index, 2012=100",
               "mospi-cpi-2024": "index, 2024=100", DERIVED: "index, 2024=100 (linked)"}


@dataclass
class Outcome:
    status: str  # "unchanged" | "pass" | "hold"
    reasons: list[str] = field(default_factory=list)
    changes: dict[str, list[Change]] = field(default_factory=dict)
    snapshots: list[str] = field(default_factory=list)

    def as_json(self) -> dict:
        return {"status": self.status, "reasons": self.reasons, "snapshots": self.snapshots,
                "datasets": sorted(self.changes), "summary": summary(self)}


def collect(c: httpx.Client, geo: Geo, today: date) -> tuple[dict[str, list[dict]], dict[str, dict[Key, Value]]]:
    nas = mospi.fetch_nas(c)
    c12, c24 = mospi.fetch_cpi_2012(c), mospi.fetch_cpi_2024(c, today)
    v12, v24 = normalise.cpi(c12, "cpi_2012", geo), normalise.cpi(c24, "cpi_2024", geo)
    raw = {"mospi-nas-state": nas["23"] + nas["25"], "mospi-cpi-2012": c12, "mospi-cpi-2024": c24}
    values = {"mospi-nas-state": normalise.nas(nas, geo), "mospi-cpi-2012": v12, "mospi-cpi-2024": v24,
              DERIVED: normalise.link(v12, v24)}
    return raw, values


def fingerprint(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def run(store: Store, raw: dict, values: dict[str, dict[Key, Value]], t: checks.Thresholds, now: datetime,
        snapshot_dir: Path) -> Outcome:
    changed = {ds: ch for ds, v in values.items() if (ch := store.diff(ds, v))}
    if not changed:
        return Outcome("unchanged")
    reasons: list[str] = []
    for ds, ch in changed.items():
        cur = store.current(ds)
        after = {k: r["value"] for k, r in cur.items()} | {k: v.value for k, v in values[ds].items()}
        reasons += [f"{ds}: {r}" for r in checks.holds(ch, after, {k[1] for k in cur}, t)]
    stamp, tagtime = now.strftime("%Y-%m-%dT%H:%M:%SZ"), now.strftime("%Y-%m-%d-%H%M")
    snapshots: list[str] = []
    for ds, ch in changed.items():
        tag = f"raw-{ds}-{tagtime}" if ds in raw else ""
        if tag:
            snapshot_dir.mkdir(parents=True, exist_ok=True)
            (snapshot_dir / f"{tag}.json").write_text(json.dumps(raw[ds], ensure_ascii=False) + "\n", encoding="utf-8")
            snapshots.append(f"{tag}.json")
        sha = fingerprint(raw[ds] if ds in raw else sorted([*k, v.value] for k, v in values[ds].items()))
        reference = max(k[2] for k in values[ds])
        release = {"id": f"{ds}@{stamp}", "dataset_id": ds, "fetched_at": stamp, "published": now.date().isoformat(),
                   "reference": reference, "snapshot": tag, "sha256": sha, "source_unit": SOURCE_UNIT[ds]}
        store.write(ds, values[ds], ch, release)
        if ds == "mospi-cpi-2024":
            releasecal.mark_received(store, ds, reference, release["id"], now.date())
    return Outcome("hold" if reasons else "pass", sorted(reasons), changed, snapshots)


def summary(out: Outcome, limit: int = 60) -> str:
    lines = [f"## Data refresh: {out.status.upper()}", ""]
    if out.reasons:
        lines += ["**Held for review because:**", *[f"- {r}" for r in out.reasons], ""]
    rows = [(ds, c) for ds, ch in sorted(out.changes.items()) for c in ch]
    if rows:
        lines += ["| dataset | change | indicator | state | period | old | new |", "|---|---|---|---|---|---|---|"]
        for ds, c in rows[:limit]:
            lines.append(f"| {ds} | {c.kind} | {c.key[0]} | {c.key[1]} | {c.key[2]} | {c.old or ''} | {c.new or ''} |")
        if len(rows) > limit:
            lines.append(f"\n… and {len(rows) - limit} more changes (see the diff).")
    return "\n".join(lines) + "\n"
```

- [ ] **Step 5: Write `cli.py`**

```python
"""indicharts-pipeline: refresh (daily, CI) | load-manual rbi|niti (owner's Mac) | due (reminders)."""
import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from . import checks, refresh, releasecal
from .fetch import mospi
from .geo import Geo, GeoError
from .manual import load
from .manual.common import ManualError
from .normalise import NormaliseError
from .store import Store

DATA = Path(__file__).resolve().parents[3] / "data"
MANUAL = Path(__file__).resolve().parents[2] / "manual"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="indicharts-pipeline")
    p.add_argument("--data", type=Path, default=DATA)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("refresh")
    r.add_argument("--snapshots", type=Path, required=True)
    r.add_argument("--outcome", type=Path, required=True)
    m = sub.add_parser("load-manual")
    m.add_argument("source", choices=["rbi", "niti"])
    d = sub.add_parser("due")
    d.add_argument("--reminders", type=Path, required=True)
    a = p.parse_args(argv)
    store = Store(a.data)
    now = datetime.now(UTC)
    try:
        geo = Geo(store.table("geography.csv"))
        if a.cmd == "refresh":
            with mospi.client() as c:
                raw, values = refresh.collect(c, geo, now.date())
            out = refresh.run(store, raw, values, checks.load_thresholds(), now, a.snapshots)
            a.outcome.write_text(json.dumps(out.as_json(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(refresh.summary(out))
        elif a.cmd == "load-manual":
            print(load.run(a.source, store, geo, MANUAL / a.source, now))
        else:
            items = releasecal.reminders(store.table("release_calendar.csv"), store.table("datasets.csv"), now.date())
            a.reminders.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"{len(items)} reminder(s)")
    except (mospi.FetchError, NormaliseError, GeoError, ManualError) as e:
        print(f"pipeline: FAIL: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Create `pipeline/src/indicharts_pipeline/manual/__init__.py` (empty), `manual/common.py`, and a one-line placeholder `manual/load.py` containing `def run(*a, **k): raise NotImplementedError` so `cli.py` imports; Task 7 replaces `load.py` with the real loader. `manual/common.py`:
```python
"""Shared helpers for owner-uploaded files in pipeline/manual/<source>/."""
import hashlib
import re
from pathlib import Path


class ManualError(Exception):
    pass


def sha256_file(path: Path) -> str:
    if not path.exists():
        raise ManualError(f"{path} not found: put the downloaded file there first")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def meta_value(meta: Path, key: str) -> str:
    """Read one top-level `key: value` line from a .meta.yml note (no YAML library needed)."""
    if not meta.exists():
        raise ManualError(f"{meta} not found: add the .meta.yml note next to the file")
    m = re.search(rf"^{re.escape(key)}:\s*([^\s#]+)", meta.read_text(encoding="utf-8"), re.MULTILINE)
    if not m:
        raise ManualError(f"{meta.name}: no '{key}:' line")
    return m.group(1).strip("\"'")


def check_sha(path: Path, meta: Path, key: str = "sha256") -> str:
    got, want = sha256_file(path), meta_value(meta, key)
    if got != want:
        raise ManualError(f"{path.name}: SHA-256 {got} does not match {meta.name} ({want})")
    return got
```

- [ ] **Step 6: Run to verify they pass, lint, commit**

Run: `cd pipeline && uv run pytest -q && uv run ruff check src tests`
Expected: all pass.
```bash
git add pipeline/src/indicharts_pipeline/releasecal.py pipeline/src/indicharts_pipeline/refresh.py pipeline/src/indicharts_pipeline/cli.py pipeline/src/indicharts_pipeline/manual pipeline/tests/test_releasecal.py pipeline/tests/test_refresh.py
git commit -m "Data pipeline: release calendar, daily refresh run and CLI"
```

---

### Task 7: Manual loaders (RBI Handbook, NITI MPI)

**Files:**
- Create: `pipeline/src/indicharts_pipeline/manual/rbi.py`, `manual/niti.py`, `manual/load.py`, `pipeline/manual/niti/mpi-2023-states.meta.yml`, `pipeline/tests/fixtures/rbi-t19-p77.txt`
- Test: `pipeline/tests/test_manual.py`

**Interfaces:**
- Consumes: `ManualError`, `check_sha`, `meta_value` (Task 6); `Geo`, `Store`, `Value`, `checks`, `releasecal`.
- Produces: `rbi.parse_page(text, label, unit) -> tuple[list[str], dict[str, list[str]]]`; `rbi.load(folder, geo, mospi_current) -> tuple[dict[Key, Value], dict]`; `niti.load(folder, geo) -> tuple[dict[Key, Value], dict]`; `load.run(source, store, geo, folder, now) -> str`.

- [ ] **Step 1: Write the NITI note and the RBI text fixture (on the Mac)**

```bash
cd "pipeline/manual/niti" && shasum -a 256 mpi-2023-states.csv India-National-Multidimentional-Poverty-Index-2023.pdf
```
`pipeline/manual/niti/mpi-2023-states.meta.yml` (fill both hashes from the command above):
```yaml
source: niti
title: "India: National Multidimensional Poverty Index — A Progress Review 2023 (Table 1, state/UT-wise)"
publisher: NITI Aayog
dataset_url: https://www.niti.gov.in/sites/default/files/2023-08/India-National-Multidimentional-Poverty-Index-2023.pdf
published_or_updated: 2023-07-17
downloaded: 2026-12-18
licence: Aggregate figures with citation (docs/licences/niti-aayog.md)
file: mpi-2023-states.csv            # hand-extracted from PDF page 352; 37 values checked (see mpi-2023-states.meta.md)
sha256: <sha256 of mpi-2023-states.csv>
pdf_sha256: <sha256 of the PDF>
notes: "Columns h_2019_21 and h_2015_16 = headcount ratio H in %."
```

`pipeline/tests/fixtures/rbi-t19-p77.txt` — the first lines of PDF page 77 exactly as pypdf 7.4.2 prints them (checked against the PDF on 2026-12-21), trimmed to four states:
```
65
TABLE 19: PER CAPITA NET STATE DOMESTIC PRODUCT
(Current Prices)
(₹)
State/Union Territory
Base: 2011-12
2011-12 2012-13 2013-14 2014-15 2015-16 2016-17 2017-18 2018-19
Andhra Pradesh 69,000 74,687 82,870 93,903 1,08,002 1,20,676 1,38,299 1,54,031
Assam 41,142 44,599 49,734 52,895 60,817 66,330 75,151 81,034
Bihar 21,750 24,487 26,948 28,671 30,404 34,045 36,850 40,715
Haryana 1,06,085 1,21,269 1,37,770 1,47,382 1,64,963 1,84,982 2,08,437 2,23,022
```

- [ ] **Step 2: Write the failing tests**

`pipeline/tests/test_manual.py`:
```python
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
    values, info = rbi.load(PDF.parent, geo, Store(data_dir).current("mospi-nas-state"))
    assert info["matched"] >= 1000
    assert values[("gsdp_current", "18", "2024-25")].value == "643666.69"   # 6,43,66,669 lakh
    assert values[("pcnsdp_current", "6", "2024-25")].value == "353182"
    assert {k[1] for k in values} == {"18", "6"}
```

- [ ] **Step 3: Run to verify they fail**

Run: `cd pipeline && uv run pytest tests/test_manual.py -q`
Expected: FAIL (`cannot import name 'rbi'`).

- [ ] **Step 4: Write `manual/rbi.py`**

```python
"""RBI Handbook of Statistics on Indian States 2025-26, tables 19-22 (base 2011-12).

Only Assam and Haryana are kept (MoSPI's state series lacks them). Every other state is compared with
MoSPI's current values: any difference fails, because RBI reprints MoSPI's own figures.
"""
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from ..geo import Geo
from ..store import Key, Value
from .common import ManualError, check_sha, meta_value

PDF = "RBI Handbook 25-26.pdf"
EDITION = "2025-26 edition"
TABLES = [("T19", "TABLE 19:", "pcnsdp_current", (77, 78), "(₹)"),
          ("T20", "TABLE 20:", "pcnsdp_constant", (79, 80), "(₹)"),
          ("T21", "TABLE 21:", "gsdp_current", (81, 82), "(₹ Lakh)"),
          ("T22", "TABLE 22:", "gsdp_constant", (83, 84), "(₹ Lakh)")]
KEEP = {"18", "6"}  # Assam, Haryana (LGD)
MIN_MATCHED = 1000
YEARS = re.compile(r"^\d{4}-\d{2}(?: \d{4}-\d{2})+$")
NUM = r"(?:-|[\d,]+(?:\.\d+)?)"
ROW = re.compile(rf"^(?P<name>[A-Za-z][A-Za-z&.'() -]*?)\s+(?P<vals>{NUM}(?:\s+{NUM})*)$")


def parse_page(text: str, label: str, unit: str) -> tuple[list[str], dict[str, list[str]]]:
    lines = [ln.strip() for ln in text.splitlines()]
    if not any(ln.startswith(label) for ln in lines):
        raise ManualError(f"page is not {label.rstrip(':')}")
    if unit not in lines:
        raise ManualError(f"{label} unit line {unit!r} not found")
    years = next((ln.split() for ln in lines if YEARS.match(ln)), None)
    if not years:
        raise ManualError(f"{label} no year header")
    rows: dict[str, list[str]] = {}
    for ln in lines:
        m = ROW.match(ln)
        if not m:
            continue
        vals = m.group("vals").split()
        if len(vals) != len(years):
            raise ManualError(f"{label} {m.group('name')!r} has {len(vals)} values for {len(years)} years")
        rows[m.group("name")] = vals
    return years, rows


def load(folder: Path, geo: Geo, mospi_current: dict[Key, dict]) -> tuple[dict[Key, Value], dict]:
    pdf, meta = folder / PDF, folder / f"{PDF}.meta.yml"
    sha = check_sha(pdf, meta)
    from pypdf import PdfReader  # noqa: PLC0415  (only needed on the Mac)

    reader = PdfReader(pdf)
    parsed: dict[Key, tuple[Decimal, str]] = {}
    for tid, label, indicator, pages, unit in TABLES:
        for pg in pages:
            years, rows = parse_page(reader.pages[pg - 1].extract_text(), label, unit)
            for name, vals in rows.items():
                g = geo.resolve(name)
                for year, raw in zip(years, vals, strict=True):
                    if raw == "-":
                        continue
                    d = Decimal(raw.replace(",", ""))
                    parsed[(indicator, g, year)] = (d / 100 if unit == "(₹ Lakh)" else d, f"{tid} p{pg}")
    matched, bad = 0, []
    for k, (d, ref) in parsed.items():
        m = mospi_current.get(k)
        if m is None:
            continue
        mine = d.quantize(Decimal("1"), ROUND_HALF_UP) if k[0].startswith("gsdp") else d
        if mine != Decimal(m["value"]):
            bad.append(f"{k} RBI {d} ({ref}) vs MoSPI {m['value']}")
        matched += 1
    if bad:
        raise ManualError(f"RBI differs from MoSPI on {len(bad)} values, e.g. {bad[:3]}")
    if matched < MIN_MATCHED:
        raise ManualError(f"only {matched} RBI values overlap MoSPI; expected at least {MIN_MATCHED}")
    values = {k: Value(format(d, "f"), "", ref) for k, (d, ref) in parsed.items() if k[1] in KEEP}
    return values, {"sha256": sha, "published": meta_value(meta, "published_or_updated"), "reference": EDITION,
                    "matched": matched, "source_unit": "₹ lakh (GSDP, converted ÷100 to ₹ crore), ₹ (per capita)"}
```

- [ ] **Step 5: Write `manual/niti.py` and `manual/load.py`**

`manual/niti.py`:
```python
"""NITI Aayog national MPI 2023, Table 1 (PDF page 352), from the owner's hand-extracted CSV."""
from pathlib import Path

from .. import tables
from ..geo import Geo
from decimal import Decimal, InvalidOperation

from ..store import Key, Value
from .common import ManualError, check_sha, meta_value

CSV = "mpi-2023-states.csv"
COLUMNS = {"h_2019_21": "2019-21", "h_2015_16": "2015-16"}


def _share(raw: str, ctx: str) -> str:
    """A headcount share in %: 0 is a real value here, so only 0-100 is checked."""
    try:
        d = Decimal(raw.strip())
    except InvalidOperation:
        raise ManualError(f"{ctx}: {raw!r} is not a number") from None
    if not d.is_finite() or not 0 <= d <= 100:
        raise ManualError(f"{ctx}: {raw!r} is not a share between 0 and 100")
    return format(d, "f")


def load(folder: Path, geo: Geo) -> tuple[dict[Key, Value], dict]:
    path, meta = folder / CSV, folder / "mpi-2023-states.meta.yml"
    sha = check_sha(path, meta)
    out: dict[Key, Value] = {}
    for r in tables.read(path):
        g = geo.resolve(r["state_as_printed"])
        for col, period in COLUMNS.items():
            out[("mpi_headcount", g, period)] = Value(_share(r[col], f"MPI {g} {period}"), "",
                                                      f"Table 1 p{r['pdf_page']}")
    return out, {"sha256": meta_value(meta, "pdf_sha256"), "published": meta_value(meta, "published_or_updated"),
                 "reference": "2023 report", "matched": 0, "source_unit": "% (headcount ratio)", "csv_sha256": sha}
```

`manual/load.py`:
```python
"""load-manual: read an owner-uploaded source, check it, and write its observations."""
from datetime import datetime
from pathlib import Path

from .. import checks, releasecal
from ..geo import Geo
from ..store import Store
from . import niti, rbi

DATASET = {"rbi": "rbi-handbook-states", "niti": "niti-mpi"}


def run(source: str, store: Store, geo: Geo, folder: Path, now: datetime) -> str:
    ds = DATASET[source]
    if source == "rbi":
        values, info = rbi.load(folder, geo, store.current("mospi-nas-state"))
    else:
        values, info = niti.load(folder, geo)
    changes = store.diff(ds, values)
    if not changes:
        return f"{ds}: no change"
    cur = store.current(ds)
    after = {k: r["value"] for k, r in cur.items()} | {k: v.value for k, v in values.items()}
    reasons = checks.holds(changes, after, {k[1] for k in cur}, checks.load_thresholds())
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    release = {"id": f"{ds}@{stamp}", "dataset_id": ds, "fetched_at": stamp, "published": info["published"],
               "reference": info["reference"], "snapshot": "", "sha256": info["sha256"],
               "source_unit": info["source_unit"]}
    store.write(ds, values, changes, release)
    releasecal.mark_received(store, ds, info["reference"], release["id"], now.date())
    lines = [f"{ds}: {len(changes)} change(s); {info['matched']} values cross-checked against MoSPI"]
    lines += [f"HOLD: {r}" for r in reasons]
    return "\n".join(lines)
```

- [ ] **Step 6: Run to verify they pass (the real-PDF test runs on the Mac only after Task 9's first refresh), lint, commit**

Run: `cd pipeline && uv run pytest -q && uv run ruff check src tests`
Expected: all pass; `test_real_handbook_matches_mospi` is skipped until `data/observations/mospi-nas-state.csv` exists (it then runs in Task 9).
```bash
git add pipeline/src/indicharts_pipeline/manual pipeline/manual/niti/mpi-2023-states.meta.yml pipeline/tests/fixtures/rbi-t19-p77.txt pipeline/tests/test_manual.py
git commit -m "Data pipeline: RBI Handbook and NITI MPI loaders with SHA and MoSPI cross-checks"
```

---

### Task 8: Admin page (staging only) and its guards

**Files:**
- Create: `site/src/lib/csv.ts`, `site/src/lib/admin.ts`, `site/src/pages/admin/index.astro`, `site/tests/csv.test.ts`, `site/tests/admin.test.ts`
- Modify: `infra/scripts/finalize.mjs`, `infra/scripts/env_guard.mjs`, `infra/tests/finalize.test.mjs`, `infra/tests/env_guard.test.mjs`, `.github/workflows/ci.yml` (site tests)

**Interfaces:**
- Consumes: `/data` tables (Tasks 1, 6).
- Produces: `parseCsv(text): Row[]`, `readTable(path): Row[]`; `adminView(calendar, releases, datasets, today: Date)` returning `{ overdue, due, upcoming, latest, recent }`. Production builds contain no `admin/`.

- [ ] **Step 1: Write the failing tests**

`site/tests/csv.test.ts`:
```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { parseCsv } from "../src/lib/csv.ts";

test("parses quotes, commas and doubled quotes", () => {
  assert.deepEqual(parseCsv('a,b\n1,"x, ""y"""\n2,\n'), [{ a: "1", b: 'x, "y"' }, { a: "2", b: "" }]);
});

test("empty file gives no rows", () => {
  assert.deepEqual(parseCsv(""), []);
});
```

`site/tests/admin.test.ts`:
```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { adminView } from "../src/lib/admin.ts";

const cal = [
  { dataset_id: "mospi-cpi-2024", expected: "2027-01-12", reference: "2026-12", arrives: "api", status: "waiting" },
  { dataset_id: "rbi-handbook-states", expected: "2027-11-30", reference: "2026-27 edition", arrives: "manual", status: "waiting" },
  { dataset_id: "mospi-cpi-2024", expected: "", reference: "2026-11", arrives: "api", status: "received" },
];
const rel = [
  { id: "a@2026-12-21T01:00:00Z", dataset_id: "mospi-cpi-2024", fetched_at: "2026-12-21T01:00:00Z", reference: "2026-11" },
  { id: "b@2026-12-20T01:00:00Z", dataset_id: "mospi-nas-state", fetched_at: "2026-12-20T01:00:00Z", reference: "2025-26" },
];
const ds = [{ id: "mospi-cpi-2024", name: "CPI", how: "" }, { id: "rbi-handbook-states", name: "RBI", how: "Download it." }];

test("upcoming within 60 days; overdue after 14 days; manual due is a to-do", () => {
  assert.equal(adminView(cal, rel, ds, new Date("2026-12-21")).upcoming.length, 1);
  assert.equal(adminView(cal, rel, ds, new Date("2027-01-27")).overdue.length, 1);
  assert.equal(adminView(cal, rel, ds, new Date("2027-11-30")).due[0].how, "Download it.");
});

test("latest release per dataset and the newest first", () => {
  const v = adminView(cal, rel, ds, new Date("2026-12-21"));
  assert.equal(v.latest.length, 2);
  assert.equal(v.recent[0].dataset_id, "mospi-cpi-2024");
});
```

Add to `infra/tests/finalize.test.mjs`:
```js
test("production finalize removes the admin page; staging keeps it", () => {
  for (const env of ["staging", "production"]) {
    const d = mkdtempSync(join(tmpdir(), "fz-"));
    mkdirSync(join(d, "admin"));
    writeFileSync(join(d, "admin", "index.html"), "<p>admin</p>");
    finalize(d, env);
    assert.equal(existsSync(join(d, "admin")), env === "staging");
  }
});
```
(add `mkdirSync, existsSync` to its `node:fs` import)

Add to `infra/tests/env_guard.test.mjs`:
```js
test("production build with an admin page fails", () => {
  const d = site("production");
  mkdirSync(join(d, "admin"));
  writeFileSync(join(d, "admin", "index.html"), "<p>x</p>");
  assert.ok(checkBuild(d, "production").some((p) => /admin/.test(p)));
});
```

- [ ] **Step 2: Run to verify they fail**

Run: `node --test site/tests/ ; node --test infra/tests/`
Expected: site tests FAIL (module not found); the two new infra tests FAIL.

- [ ] **Step 3: Write `csv.ts` and `admin.ts`**

`site/src/lib/csv.ts`:
```ts
// Minimal CSV reader for the pipeline's own tables (RFC 4180 quoting, \n line ends).
import { existsSync, readFileSync } from "node:fs";

export type Row = Record<string, string>;

export function parseCsv(text: string): Row[] {
  const records: string[][] = [];
  let field = "", rec: string[] = [], quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (ch === '"') quoted = false;
      else field += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ",") { rec.push(field); field = ""; }
    else if (ch === "\n") { rec.push(field); records.push(rec); rec = []; field = ""; }
    else if (ch !== "\r") field += ch;
  }
  if (field || rec.length) { rec.push(field); records.push(rec); }
  const [head, ...rows] = records;
  if (!head) return [];
  return rows.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ""])));
}

export function readTable(path: string): Row[] {
  return existsSync(path) ? parseCsv(readFileSync(path, "utf8")) : [];
}
```

`site/src/lib/admin.ts`:
```ts
// What the staging admin page shows. Mirrors pipeline/src/indicharts_pipeline/releasecal.py (14 / 60 days).
import type { Row } from "./csv.ts";

const DAY = 86_400_000;
export const OVERDUE_DAYS = 14;
export const HORIZON_DAYS = 60;

export function adminView(calendar: Row[], releases: Row[], datasets: Row[], today: Date) {
  const name = (id: string) => datasets.find((d) => d.id === id)?.name ?? id;
  const how = (id: string) => datasets.find((d) => d.id === id)?.how ?? "";
  const t = Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), today.getUTCDate());
  const overdue: Row[] = [], due: Row[] = [], upcoming: Row[] = [];
  for (const r of calendar) {
    if (r.status !== "waiting" || !r.expected) continue;
    const e = Date.parse(r.expected + "T00:00:00Z");
    const item = { ...r, name: name(r.dataset_id), how: how(r.dataset_id) };
    if (t > e + OVERDUE_DAYS * DAY) overdue.push(item);
    else if (t >= e) { if (r.arrives === "manual") due.push(item); }
    else if (e - t <= HORIZON_DAYS * DAY) upcoming.push(item);
  }
  const sorted = [...releases].sort((a, b) => b.fetched_at.localeCompare(a.fetched_at));
  const latest = [...new Set(sorted.map((r) => r.dataset_id))].map((id) => ({
    ...sorted.find((r) => r.dataset_id === id)!, name: name(id) }));
  return { overdue, due, upcoming, latest, recent: sorted.slice(0, 10) };
}
```

- [ ] **Step 4: Write the admin page**

`site/src/pages/admin/index.astro`:
```astro
---
// Staging only: production finalize removes /admin and env-guard fails if it remains.
import { resolve } from "node:path";
import { readTable } from "../../lib/csv.ts";
import { adminView } from "../../lib/admin.ts";

const data = resolve(process.cwd(), "../data");
const v = adminView(readTable(`${data}/release_calendar.csv`), readTable(`${data}/releases.csv`),
                    readTable(`${data}/datasets.csv`), new Date());
const runs = "https://github.com/byangomaaa/indiaincharts/actions/workflows/data-refresh.yml";
const prs = (r: { dataset_id: string; fetched_at: string }) =>
  `https://github.com/byangomaaa/indiaincharts/pulls?q=is%3Apr+head%3Adata%2Frefresh-${r.fetched_at.slice(0, 10)}`;
---
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="robots" content="noindex" />
    <title>Admin · IndiCharts</title>
  </head>
  <body>
    <main>
      <h1>Data admin</h1>
      <p>Built {new Date().toISOString().slice(0, 10)} from <code>/data</code> on staging. <a href={runs}>Daily data runs</a></p>

      <h2>Overdue ({v.overdue.length})</h2>
      {v.overdue.length === 0 ? <p>Nothing overdue.</p> :
        <ul>{v.overdue.map((r) => <li>{r.name} {r.reference}: expected {r.expected}</li>)}</ul>}

      <h2>Your downloads ({v.due.length})</h2>
      {v.due.length === 0 ? <p>Nothing to download.</p> :
        <ul>{v.due.map((r) => <li><strong>{r.name} {r.reference}</strong> (expected {r.expected}). {r.how}</li>)}</ul>}

      <h2>Next 60 days</h2>
      {v.upcoming.length === 0 ? <p>No releases expected.</p> :
        <table><thead><tr><th>Expected</th><th>Release</th><th>Arrives</th></tr></thead>
          <tbody>{v.upcoming.map((r) => <tr><td>{r.expected} ({r.expected_basis})</td><td>{r.name} {r.reference}</td><td>{r.arrives}</td></tr>)}</tbody></table>}

      <h2>Latest data per source</h2>
      <table><thead><tr><th>Source</th><th>Latest period</th><th>Fetched</th></tr></thead>
        <tbody>{v.latest.map((r) => <tr><td>{r.name}</td><td>{r.reference}</td><td>{r.fetched_at}</td></tr>)}</tbody></table>

      <h2>Last 10 data changes</h2>
      <table><thead><tr><th>Fetched</th><th>Dataset</th><th>Period</th><th>Pull request</th></tr></thead>
        <tbody>{v.recent.map((r) => <tr><td>{r.fetched_at}</td><td>{r.dataset_id}</td><td>{r.reference}</td><td><a href={prs(r)}>find</a></td></tr>)}</tbody></table>
    </main>
  </body>
</html>
```

- [ ] **Step 5: Production removes `admin/`; env-guard refuses it**

In `infra/scripts/finalize.mjs`: import `rmSync`, and at the end of `finalize`:
```js
  if (env === "production") rmSync(join(distDir, "admin"), { recursive: true, force: true });
```
In `infra/scripts/env_guard.mjs`, inside the production branch of `checkBuild`, before the file walk:
```js
    if (existsSync(join(distDir, "admin"))) problems.push("admin/: the admin page must never be in a production build");
```
Note: env-guard's production scan already fails on `noindex`; the admin page's `noindex` meta is removed with the folder.

In `.github/workflows/ci.yml`, job `tests`, add after the infra tests:
```yaml
      - name: Site library tests
        run: node --test site/tests/
```

- [ ] **Step 6: Run to verify they pass, build both environments, commit**

Run: `node --test site/tests/ && node --test infra/tests/`
Expected: all pass.
Run: `cd site && npm run build && cd .. && for e in staging production; do rm -rf /tmp/x && cp -r site/dist /tmp/x && node infra/scripts/finalize.mjs /tmp/x $e && node infra/scripts/env_guard.mjs build /tmp/x $e && ls /tmp/x; done`
Expected: `env-guard: build OK` twice; `admin` listed for staging only.
```bash
git add site/src/lib site/src/pages/admin site/tests infra/scripts/finalize.mjs infra/scripts/env_guard.mjs infra/tests .github/workflows/ci.yml
git commit -m "Admin page on staging (release calendar, downloads, latest data); production removes and refuses it"
```

---

### Task 9: First load (on the Mac)

**Files:**
- Create: `data/observations/*.csv`, `data/releases.csv`, `data/release_calendar.csv` (written by the pipeline)

**Interfaces:**
- Consumes: CLI from Tasks 6–7. Produces the tables the site (part 3) and the robot read.

- [ ] **Step 1: Run the first refresh**

```bash
cd pipeline && SNAP=$(mktemp -d) && uv run indicharts-pipeline refresh --snapshots "$SNAP" --outcome "$SNAP/outcome.json"; echo "exit $?"; ls "$SNAP"
```
Expected: `## Data refresh: PASS`, exit 0, three `raw-*.json` snapshot files; `data/observations/` has `mospi-nas-state.csv`, `mospi-cpi-2012.csv`, `mospi-cpi-2024.csv`, `indicharts-cpi-linked.csv`.

- [ ] **Step 2: Upload the three snapshots to GitHub Releases**

```bash
for f in "$SNAP"/raw-*.json; do t=$(basename "$f" .json); GH_TOKEN=$(gh auth token -u byangomaaa) gh release create "$t" "$f" -R byangomaaa/indiaincharts --title "$t" --notes "Raw MoSPI eSankhyiki answer, fetched for IndiCharts. Source: MoSPI (eSankhyiki)." --latest=false; done
```
Expected: three releases listed by `gh release list`.

- [ ] **Step 3: Load RBI and NITI; run the real-PDF test**

```bash
cd pipeline && uv run indicharts-pipeline load-manual rbi && uv run indicharts-pipeline load-manual niti && uv run pytest tests/test_manual.py -q
```
Expected: `rbi-handbook-states: 112 change(s); ≥1000 values cross-checked against MoSPI` (2 states × 4 tables × 14 years), `niti-mpi: 74 change(s)` (37 × 2), and `test_real_handbook_matches_mospi` PASSES (not skipped). If RBI differs from MoSPI on any value, stop: MoSPI has revised since the Handbook; record the finding and ask the owner before changing anything.

- [ ] **Step 4: Spot-check against the approved prototype and the PDFs**

```bash
grep -E '^gsdp_current,27,2024-25|^pcnsdp_current,27,2024-25' data/observations/mospi-nas-state.csv
grep -E '^(gsdp|pcnsdp)_current,(18|6),2024-25' data/observations/rbi-handbook-states.csv
grep -E '^cpi_linked,IN,(2013-01|2025-12|2026-11)' data/observations/indicharts-cpi-linked.csv
grep -E '^mpi_headcount,(10|IN),2019-21' data/observations/niti-mpi.csv
```
Expected: Maharashtra values equal `data/raw/prototype/nas-state-2011-12.json` (state "Maharashtra", year 2024-25); Assam GSDP 643666.69 and Haryana per capita 353182 (PDF pages 82 and 78); CPI 2013-01 = old index × 0.5267, 2025-12 = 104.29, 2026-11 = 110.43; Bihar MPI 33.76 and India's value from the CSV.

- [ ] **Step 5: Run the whole suite; commit**

Run: `cd pipeline && uv run pytest -q && uv run ruff check src tests`
```bash
git add data/observations data/releases.csv data/release_calendar.csv
git commit -m "First data load: MoSPI state accounts and CPI, RBI Handbook (Assam, Haryana), NITI MPI"
```

---

### Task 10: Robot workflows

**Files:**
- Create: `.github/workflows/data-refresh.yml`, `.github/workflows/data-promote.yml`, `infra/scripts/robot_publish.sh`, `infra/scripts/robot_reminders.sh`, `infra/scripts/robot_promote.sh`
- Modify: `infra/tests/repo_contract.test.mjs`, `docs/runbook.md` (robot section)

**Interfaces:**
- Consumes: CLI `refresh` outcome JSON (`status`, `reasons`, `snapshots`, `summary`), `due --reminders` JSON (`[{title, body}]`).
- Produces: robot PRs from `data/refresh-<yyyy-mm-dd>-<HHMM>` into `staging` and `data/promote-<yyyy-mm-dd>-<HHMM>` into `main`; reminder issues labelled `reminder`.

- [ ] **Step 1: Write the failing contract tests**

Add to `infra/tests/repo_contract.test.mjs`:
```js
test("data robot workflows: app token, data-robot environment, pinned actions, refresh from staging", () => {
  const refresh = readFileSync(".github/workflows/data-refresh.yml", "utf8");
  const promote = readFileSync(".github/workflows/data-promote.yml", "utf8");
  for (const wf of [refresh, promote]) {
    assert.match(wf, /environment: data-robot/);
    assert.match(wf, /actions\/create-github-app-token@acaece7d8da19e4b5d04e168913c70a76932682e/);
    assert.doesNotMatch(wf, /uses: [^@\n]+@v\d/);          // every action pinned by SHA
  }
  assert.match(refresh, /cron: "0 1 \* \* \*"/);
  assert.match(refresh, /ref: \$\{\{ inputs.ref \|\| 'staging' \}\}/);
  assert.match(promote, /workflows: \[live-check\]/);
});

test("robot scripts only ever create data/ branches", () => {
  for (const f of ["robot_publish.sh", "robot_promote.sh"]) {
    const s = readFileSync(`infra/scripts/${f}`, "utf8");
    assert.match(s, /branch="data\//);
    assert.doesNotMatch(s, /git add (?!data)/);
  }
});
```

- [ ] **Step 2: Run to verify they fail**

Run: `node --test infra/tests/repo_contract.test.mjs`
Expected: FAIL (`ENOENT … data-refresh.yml`).

- [ ] **Step 3: Write the scripts**

`infra/scripts/robot_publish.sh`:
```bash
#!/usr/bin/env bash
# After `indicharts-pipeline refresh`: upload snapshots, open the data PR, then auto-merge (pass) or hold.
# Usage: robot_publish.sh OUTCOME_JSON SNAPSHOT_DIR   (env: GH_TOKEN, OWNER_LOGIN)
set -euo pipefail
out="$1"; snaps="$2"
status=$(jq -r .status "$out")
if [ "$status" = "unchanged" ]; then echo "data: no source changed"; exit 0; fi
stamp=$(date -u +%Y-%m-%d-%H%M)
for f in $(jq -r '.snapshots[]' "$out"); do
  tag="${f%.json}"
  gh release create "$tag" "$snaps/$f" --title "$tag" --latest=false \
    --notes "Raw MoSPI eSankhyiki answer, fetched by the IndiCharts data robot. Source: MoSPI (eSankhyiki)."
done
branch="data/refresh-$stamp"
git switch -c "$branch"
git add data
git commit -q -m "Data refresh $stamp ($status)"
git push -q origin "$branch"
jq -r .summary "$out" > "$RUNNER_TEMP/body.md"
printf '\n🤖 Opened by the IndiCharts data robot.\n' >> "$RUNNER_TEMP/body.md"
url=$(gh pr create --base staging --head "$branch" --title "Data refresh $stamp ($status)" --body-file "$RUNNER_TEMP/body.md")
if [ "$status" = "pass" ]; then
  gh pr merge "$url" --auto --merge
else
  gh pr edit "$url" --add-label needs-review --add-assignee "$OWNER_LOGIN"
fi
echo "data: $status → $url"
```

`infra/scripts/robot_reminders.sh`:
```bash
#!/usr/bin/env bash
# Open one issue per reminder; never a duplicate of an open issue with the same title.
# Usage: robot_reminders.sh REMINDERS_JSON   (env: GH_TOKEN, OWNER_LOGIN)
set -euo pipefail
n=$(jq length "$1")
for i in $(seq 0 $((n - 1))); do
  title=$(jq -r ".[$i].title" "$1"); body=$(jq -r ".[$i].body" "$1")
  if gh issue list --state open --label reminder --limit 200 --json title --jq '.[].title' | grep -Fxq "$title"; then
    echo "reminder already open: $title"; continue
  fi
  gh issue create --title "$title" --body "$body" --label reminder --assignee "$OWNER_LOGIN"
done
```

`infra/scripts/robot_promote.sh`:
```bash
#!/usr/bin/env bash
# Copy staging's /data to main through a data-only PR that merges itself once CI is green.
# Runs on a checkout of main with full history.   (env: GH_TOKEN)
set -euo pipefail
git fetch -q origin staging
if git diff --quiet origin/main origin/staging -- data; then echo "promote: data already equal"; exit 0; fi
stamp=$(date -u +%Y-%m-%d-%H%M)
branch="data/promote-$stamp"
git switch -c "$branch" origin/main
git rm -r -q --ignore-unmatch data
git checkout origin/staging -- data
git add data
git commit -q -m "Promote data from staging ($stamp)"
git push -q origin "$branch"
url=$(gh pr create --base main --head "$branch" --title "Promote data $stamp" \
  --body "Copies /data from staging after its deploy and live check passed. Data-only (checked by data-only).

🤖 Opened by the IndiCharts data robot.")
gh pr merge "$url" --auto --merge
echo "promote: $url"
```
`chmod +x infra/scripts/robot_*.sh`

- [ ] **Step 4: Write the workflows**

`.github/workflows/data-refresh.yml`:
```yaml
name: data-refresh
on:
  schedule:
    - cron: "0 1 * * *"   # 06:30 India time
  workflow_dispatch:
    inputs:
      ref:
        description: "Branch to refresh from (proofs only; default staging)"
        required: false
        default: ""
permissions:
  contents: read
concurrency:
  group: data-refresh
  cancel-in-progress: false
jobs:
  refresh:
    runs-on: ubuntu-24.04
    environment: data-robot
    steps:
      - id: app
        uses: actions/create-github-app-token@acaece7d8da19e4b5d04e168913c70a76932682e # v3.5.0
        with:
          app-id: ${{ vars.ROBOT_APP_ID }}
          private-key: ${{ secrets.ROBOT_PRIVATE_KEY }}
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          ref: ${{ inputs.ref || 'staging' }}
          token: ${{ steps.app.outputs.token }}
      - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2
      - name: Robot identity
        env:
          GH_TOKEN: ${{ steps.app.outputs.token }}
          SLUG: ${{ steps.app.outputs.app-slug }}
        run: |
          id=$(gh api "/users/${SLUG}[bot]" --jq .id)
          git config user.name "${SLUG}[bot]"
          git config user.email "${id}+${SLUG}[bot]@users.noreply.github.com"
      - name: Refresh
        working-directory: pipeline
        run: |
          uv sync --locked
          uv run indicharts-pipeline refresh --snapshots "$RUNNER_TEMP/snapshots" --outcome "$RUNNER_TEMP/outcome.json"
      - name: Publish
        env:
          GH_TOKEN: ${{ steps.app.outputs.token }}
          OWNER_LOGIN: byangomaaa
        run: infra/scripts/robot_publish.sh "$RUNNER_TEMP/outcome.json" "$RUNNER_TEMP/snapshots"
      - name: Reminders
        env:
          GH_TOKEN: ${{ steps.app.outputs.token }}
          OWNER_LOGIN: byangomaaa
        run: |
          (cd pipeline && uv run indicharts-pipeline due --reminders "$RUNNER_TEMP/reminders.json")
          infra/scripts/robot_reminders.sh "$RUNNER_TEMP/reminders.json"
```

`.github/workflows/data-promote.yml`:
```yaml
name: data-promote
on:
  workflow_run:
    workflows: [live-check]
    types: [completed]
permissions:
  contents: read
concurrency:
  group: data-promote
  cancel-in-progress: false
jobs:
  promote:
    # only after a live check that followed a deploy (not the daily scheduled one), and only if it passed
    if: github.event.workflow_run.conclusion == 'success' && github.event.workflow_run.event == 'workflow_run'
    runs-on: ubuntu-24.04
    environment: data-robot
    steps:
      - id: app
        uses: actions/create-github-app-token@acaece7d8da19e4b5d04e168913c70a76932682e # v3.5.0
        with:
          app-id: ${{ vars.ROBOT_APP_ID }}
          private-key: ${{ secrets.ROBOT_PRIVATE_KEY }}
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          ref: main
          fetch-depth: 0
          token: ${{ steps.app.outputs.token }}
      - name: Robot identity
        env:
          GH_TOKEN: ${{ steps.app.outputs.token }}
          SLUG: ${{ steps.app.outputs.app-slug }}
        run: |
          id=$(gh api "/users/${SLUG}[bot]" --jq .id)
          git config user.name "${SLUG}[bot]"
          git config user.email "${id}+${SLUG}[bot]@users.noreply.github.com"
      - name: Promote
        env:
          GH_TOKEN: ${{ steps.app.outputs.token }}
        run: infra/scripts/robot_promote.sh
```

- [ ] **Step 5: Run the tests; add the runbook section; commit**

Run: `node --test infra/tests/ && bash -n infra/scripts/robot_publish.sh infra/scripts/robot_reminders.sh infra/scripts/robot_promote.sh`
Expected: all pass; no syntax errors.

Append to `docs/runbook.md`:
```markdown
## Data robot

- **Daily:** `data-refresh` runs at 06:30 India time from `staging`. No change → nothing. Change → snapshot Release, PR `data/refresh-…` into `staging`: **pass** merges itself; **hold** is labelled `needs-review` and assigned to the owner. **Fail** → red run, GitHub emails the owner.
- **Promotion:** after the staging deploy's `live-check` passes, `data-promote` copies `/data` to `main` through `data/promote-…` (merges itself; `data-only` guards it).
- **Reminders:** issues labelled `reminder` (download due, or overdue > 14 days). Close the issue once the file is loaded.
- **Hand-loaded sources:** drop the PDF and its `.meta.yml` in `pipeline/manual/<source>/`, then ask Claude to run `load-manual <source>`.
- **Revoke the robot:** GitHub → Settings → Developer settings → GitHub Apps → indicharts-data-robot → Revoke all user tokens / Uninstall; delete the `data-robot` environment secret.
```
```bash
git add .github/workflows/data-refresh.yml .github/workflows/data-promote.yml infra/scripts/robot_*.sh infra/tests/repo_contract.test.mjs docs/runbook.md
git commit -m "Data robot: daily refresh, data-only promotion to main, reminder issues"
```

---

### Task 11: Ship, robot identity (owner), and proofs

**Files:**
- Modify: `CLAUDE.md` (Current status; §4 data pipeline line), `tasks/todo.md` (Data pipeline review), `docs/superpowers/specs/2026-12-21-phase1-data-pipeline-design.md` (none unless rulings require)

- [ ] **Step 1: PR into staging; Claude merges after CI is green**

```bash
git push -u origin feature/phase1-data-pipeline
GH_TOKEN=$(gh auth token -u byangomaaa) gh pr create --base staging --head feature/phase1-data-pipeline --title "Phase 1 part 2: data pipeline" --body-file <summary with 🤖 line>
```
Wait for `tests`, `build (staging)`, `build (production)`, `data-only` green; merge; watch `deploy-staging`; ask the owner to open `staging.indicharts.com/admin/` (expect the CPI 2026-12 release in "Next 60 days").

- [ ] **Step 2: Owner creates the GitHub App (guided one step at a time, waiting for a screenshot each time)**

1. github.com → profile picture → Settings → Developer settings → GitHub Apps → **New GitHub App**.
2. Name `indicharts-data-robot`; Homepage URL `https://indicharts.com`; **Webhook: Active off**.
3. Repository permissions: **Contents: Read and write**, **Pull requests: Read and write**, **Issues: Read and write** (Metadata: Read is automatic). Nothing else.
4. Where can it be installed: **Only on this account** → Create.
5. Note the **App ID**. Generate a **private key** (a `.pem` downloads; never paste it into chat).
6. Install App → **Only select repositories** → `indiaincharts`.

- [ ] **Step 3: Claude creates the environment and labels; owner pastes the key**

```bash
export GH_TOKEN=$(gh auth token -u byangomaaa); R=repos/byangomaaa/indiaincharts
gh api -X PUT $R/environments/data-robot --input - <<'EOF'
{"deployment_branch_policy":{"protected_branches":false,"custom_branch_policies":true}}
EOF
gh api -X POST $R/environments/data-robot/deployment-branch-policies -f name=main -f type=branch
gh variable set ROBOT_APP_ID --env data-robot --body "<App ID from the owner>" -R byangomaaa/indiaincharts
gh label create needs-review --color D93F0B --description "Data update held for the owner's review" -R byangomaaa/indiaincharts
gh label create reminder --color 0E8A16 --description "Release calendar reminder" -R byangomaaa/indiaincharts
```
Owner: repo Settings → Environments → `data-robot` → Add environment secret `ROBOT_PRIVATE_KEY` = the whole `.pem` file contents. Claude verifies with `gh api $R/environments/data-robot/secrets --jq '.secrets[].name'` → `ROBOT_PRIVATE_KEY`.

- [ ] **Step 4: Owner merges `staging` → `main`** (Claude opens the PR; scheduled and `workflow_run` workflows only run from `main`). After the merge, watch `deploy-production`, `live-check`, then `data-promote`: expected "promote: data already equal" or a promote PR that merges itself.

- [ ] **Step 5: Prove the robot runs unchanged**

`gh workflow run data-refresh -R byangomaaa/indiaincharts` → expected green, log `data: no source changed`, no PR.

- [ ] **Step 6: Prove a fail**

Branch `proof/data-fail` from `staging`: in `data/geography.csv` change the row `7,Delhi,ut,NCT of Delhi,,` to `7,Delhi NCT,ut,,,` so MoSPI's "Delhi" no longer matches; push; `gh workflow run data-refresh -f ref=proof/data-fail`. Expected: red at `Refresh`, log `pipeline: FAIL: unknown place name 'Delhi'`, no Release, no PR; the owner gets GitHub's failure email. Delete the branch.

- [ ] **Step 7: Prove a hold**

Branch `proof/data-hold` from `staging`: in `data/observations/mospi-cpi-2024.csv` change the `2026-06` value by +10% (the robot will see a 9% revision back). Push; `gh workflow run data-refresh -f ref=proof/data-hold`. Expected: green run, PR `Data refresh … (hold)` into `staging` with label `needs-review`, assigned to the owner, body starting "Held for review because: … revised by …". Then close the PR without merging, delete its branch and `proof/data-hold`, and delete the run's Releases (`gh release delete <tag> --cleanup-tag -y`).

- [ ] **Step 8: Prove a reminder**

Branch `proof/data-reminder` from `staging`: set the `rbi-handbook-states` waiting row's `expected` to yesterday; push; `gh workflow run data-refresh -f ref=proof/data-reminder`. Expected: an issue "📥 Download: Handbook of Statistics on Indian States (tables 19-22) 2026-27 edition" labelled `reminder`, assigned to the owner; the owner confirms the email. Close the issue with comment "Proof only"; delete the branch.

- [ ] **Step 9: Pass end to end**

The first real source change after Step 4 (CPI December 2026 is due about 12 January 2027) must produce: PR `Data refresh … (pass)` into `staging` that merges itself → `deploy-staging` → `live-check` → `data-promote` PR into `main` that merges itself → `deploy-production` green. Record the PR numbers and run URLs. Until it happens, this item stays open in `tasks/todo.md`.

- [ ] **Step 10: Records**

- `CLAUDE.md` Current status: part 2 done (date), robot running, first real pass pending/done; §4 "Data pipeline" line: Python standard library + httpx + pypdf, CSV tables in `/data`, daily robot.
- `tasks/todo.md`: "Phase 1 part 2 Data pipeline — review" with a table: first load counts, the fail / hold / reminder proofs (run URLs, PR numbers), and the pass item.
```bash
git add CLAUDE.md tasks/todo.md
git commit -m "Data pipeline done: first load, robot proven (fail, hold, reminder); records updated"
```
Open the PR into `staging` (Claude merges), then `staging` → `main` (owner merges).

---

## Self-review against the spec

- **Purpose / 35 pages:** NAS GSDP + per capita (Tasks 3–4), RBI Assam/Haryana (Task 7), MPI (Task 7), CPI linked (Task 4); first load Task 9.
- **Owner decisions:** no budget card (not built); Assam/Haryana ranked (their values are in the same indicators as MoSPI's, Task 7); CSV tables (Task 1); calendar + admin + issues (Tasks 6, 8, 10); robot data-only to both branches (Task 10).
- **§1 Sources and schedule:** daily 01:00 UTC (Task 10); CPI link and 2025 check (Task 4); credit per dataset via `sources.csv` (Task 1); paging ≤100 (Task 3).
- **§2 Tables:** all seven tables (Tasks 1, 2, 6); never overwrite (Task 2); flags `revised`, `linked` (Tasks 2, 4); `ref` for manual values (Task 7); units (Tasks 4, 7); unmatched names fail (Task 2).
- **§3 Package:** modules as listed; `thresholds.toml` (Task 5).
- **§4 Checks:** fail conditions raised in Tasks 2, 3, 4, 6 (SHA), 7 (RBI vs MoSPI); holds in Task 5.
- **§5 Robot:** GitHub App + `data-robot` environment (Tasks 10–11); refresh, publish, auto-merge/hold, reminders, promotion (Task 10); hand-loaded flow (Tasks 7, 9); PDFs never published (Global Constraints; no upload step touches `pipeline/manual`).
- **§6 Admin page:** Task 8, production removal and guard.
- **§9 Done when:** Task 11 Steps 5–9.

**Rulings taken while planning (for the owner's review):**
1. `indicators.csv` has no `dataset_id` column: GDP indicators are shared by MoSPI and RBI rows (that is what lets Assam and Haryana be ranked); the source comes from each row's release.
2. `datasets.csv` gains a `how` column (download steps for reminder issues), and a derived dataset `indicharts-cpi-linked` (source "IndiCharts (computed)") holds the linked CPI.
3. `release_calendar.status` stores only `waiting` / `received`; "overdue" and "due" are computed on the day, so the table does not change every day.
4. One robot branch per run, `data/refresh-<date>-<HHMM>`, instead of one per dataset; snapshot tags carry the time too, so two runs on one day never collide.
5. Promotion copies all of `/data` that differs between `staging` and `main`, so the first load also reaches `main` once the robot exists (data-only, after the staging live check).
6. The admin page shows each source's latest release and links to the daily runs, rather than storing each run's result (unchanged runs write nothing).
7. The NITI note becomes a `.meta.yml` (SHA-256 of the CSV and the PDF); the existing `.meta.md` stays as the human note.
