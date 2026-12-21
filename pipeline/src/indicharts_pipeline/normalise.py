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
