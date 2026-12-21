"""RBI Handbook of Statistics on Indian States 2025-26, tables 19-22 (base 2011-12).

Only Assam and Haryana are kept (MoSPI's state series lacks them). Every other state is compared with
MoSPI's current values: any difference fails, because RBI reprints MoSPI's own figures.
"""
import re
from decimal import Decimal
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
KEEP = {"18": "Assam", "6": "Haryana"}  # LGD codes; MoSPI's state series lacks them
MIN_MATCHED = 1000
YEARS = re.compile(r"^\d{4}-\d{2}(?: \d{4}-\d{2})+$")
NUM = r"(?:-|[\d,]+(?:\.\d+)?)"
ROW = re.compile(rf"^(?P<name>[A-Za-z][A-Za-z&.'() -]*?)\s+(?P<vals>{NUM}(?:\s+{NUM})*)$")


def agrees(indicator: str, rbi_value: Decimal, mospi_value: str) -> bool:
    """RBI reprints MoSPI. GSDP: RBI's ₹ lakh ÷ 100 lies within MoSPI's whole-crore rounding (≤ 0.5 crore,
    either way: MoSPI rounds some exact halves down). Per capita: the same rupee figure."""
    gap = abs(rbi_value - Decimal(mospi_value))
    return gap <= Decimal("0.5") if indicator.startswith("gsdp") else gap == 0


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


def page_values(text: str, label: str, unit: str, geo: Geo) -> tuple[list[str], dict[str, list[str]]]:
    """parse_page, with names resolved to LGD codes. Assam and Haryana must be there: MoSPI cannot cross-check
    them, so a footnote mark or a wrapped name must fail rather than drop their row."""
    years, rows = parse_page(text, label, unit)
    by_geo = {geo.resolve(name): vals for name, vals in rows.items()}
    for g, name in KEEP.items():
        if g not in by_geo:
            raise ManualError(f"{name} ({g}) not found on {label.rstrip(':')}: check the PDF page layout")
    return years, by_geo


def load(folder: Path, geo: Geo, mospi_live: dict[Key, str]) -> tuple[dict[Key, Value], dict]:
    pdf, meta = folder / PDF, folder / f"{PDF}.meta.yml"
    sha = check_sha(pdf, meta)
    from pypdf import PdfReader

    reader = PdfReader(pdf)
    parsed: dict[Key, tuple[Decimal, str]] = {}
    for tid, label, indicator, pages, unit in TABLES:
        for pg in pages:
            years, rows = page_values(reader.pages[pg - 1].extract_text(), label, unit, geo)
            for g, vals in rows.items():
                for year, raw in zip(years, vals, strict=True):
                    if raw == "-":
                        continue
                    d = Decimal(raw.replace(",", ""))
                    parsed[(indicator, g, year)] = (d / 100 if unit == "(₹ Lakh)" else d, f"{tid} p{pg}")
    matched, bad = 0, []
    for k, (d, ref) in parsed.items():
        m = mospi_live.get(k)
        if m is None:
            continue
        if not agrees(k[0], d, m):
            bad.append(f"{k} RBI {d} ({ref}) vs MoSPI {m}")
        matched += 1
    if bad:
        raise ManualError(f"RBI differs from MoSPI on {len(bad)} values, e.g. {bad[:3]}")
    if matched < MIN_MATCHED:
        raise ManualError(f"only {matched} RBI values overlap MoSPI; expected at least {MIN_MATCHED}")
    values = {k: Value(format(d, "f"), "", ref) for k, (d, ref) in parsed.items() if k[1] in KEEP}
    return values, {"sha256": sha, "published": meta_value(meta, "published_or_updated"), "reference": EDITION,
                    "matched": matched, "source_unit": "₹ lakh (GSDP, converted ÷100 to ₹ crore), ₹ (per capita)"}
