"""NITI Aayog national MPI 2023, Table 1 (PDF page 352), from the owner's hand-extracted CSV."""
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .. import tables
from ..geo import Geo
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
