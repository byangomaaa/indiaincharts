"""State governments' own GSDP on the 2022-23 base, from CSVs copied by hand out of each state's document.

One `<name>.csv` with a `<name>.csv.meta.yml` note per state. The note names the dataset, so each state keeps its own
source, date and history. Growth is recomputed and compared with the growth the document prints: a copying slip fails.
"""
from decimal import Decimal
from pathlib import Path

from .. import tables
from ..checks import fy_prev
from ..geo import Geo
from ..normalise import positive
from ..store import Key, Value
from .common import ManualError, check_sha, meta_value

INDICATORS = {"gsdp_current": "gsdp_current_2022_23", "gsdp_constant": "gsdp_constant_2022_23",
              "per_capita_income": "pcnsdp_current_2022_23"}
STATUS = {"", "final", "second-revised", "first-revised", "provisional", "advance"}   # as the document marks the year


def _load(path: Path, geo: Geo) -> tuple[str, dict[Key, Value], dict]:
    meta = path.with_name(path.name + ".meta.yml")
    sha = check_sha(path, meta)
    rows = tables.read(path)
    out: dict[Key, Value] = {}
    real: dict[tuple[str, str], Decimal] = {}
    for r in rows:
        g, year = geo.resolve(r["state_as_printed"]), r["year"]
        if r["status"] not in STATUS:
            raise ManualError(f"{path.name} {year}: unknown status {r['status']!r}")
        for col, ind in INDICATORS.items():
            out[(ind, g, year)] = Value(positive(r[col], f"{path.name} {year} {col}"), r["status"], f"p{r['pdf_page']}")
        real[(g, year)] = Decimal(r["gsdp_constant"])
    matched = 0
    for r in rows:
        if not (printed := r["growth_constant_printed"]):
            continue
        g, year = geo.resolve(r["state_as_printed"]), r["year"]
        if (g, fy_prev(year)) not in real:
            raise ManualError(f"{path.name} {year}: growth printed, but no figure for the year before")
        got = (real[(g, year)] / real[(g, fy_prev(year))] - 1) * 100
        if abs(got - Decimal(printed)) > Decimal(1).scaleb(Decimal(printed).as_tuple().exponent) / 2:
            raise ManualError(f"{path.name} {year}: growth {got:.3f}% does not match the printed {printed}%")
        matched += 1
    return meta_value(meta, "dataset"), out, {
        "sha256": meta_value(meta, "pdf_sha256"), "published": meta_value(meta, "published_or_updated"),
        "reference": max(r["year"] for r in rows), "matched": matched, "against": "the printed growth",
        "source_unit": "₹ crore (GSDP), ₹ (per capita)", "csv_sha256": sha}


def load_all(folder: Path, geo: Geo) -> list[tuple[str, dict[Key, Value], dict]]:
    files = sorted(folder.glob("*.csv"))
    if not files:
        raise ManualError(f"{folder}: no CSV files")
    return [_load(f, geo) for f in files]
