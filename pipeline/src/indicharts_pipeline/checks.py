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
