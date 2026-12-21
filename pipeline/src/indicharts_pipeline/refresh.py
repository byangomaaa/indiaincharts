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
    if out.changes:
        lines += ["| dataset | new | revised | missing |", "|---|---|---|---|"]
        for ds, ch in sorted(out.changes.items()):
            n = {k: sum(c.kind == k for c in ch) for k in ("new", "revised", "missing")}
            lines.append(f"| {ds} | {n['new']} | {n['revised']} | {n['missing']} |")
        lines.append("")
    rows = [(ds, c) for ds, ch in sorted(out.changes.items()) for c in ch]
    if rows:
        lines += ["| dataset | change | indicator | state | period | old | new |", "|---|---|---|---|---|---|---|"]
        for ds, c in rows[:limit]:
            lines.append(f"| {ds} | {c.kind} | {c.key[0]} | {c.key[1]} | {c.key[2]} | {c.old or ''} | {c.new or ''} |")
        if len(rows) > limit:
            lines.append(f"\n… and {len(rows) - limit} more changes (see the diff).")
    return "\n".join(lines) + "\n"
