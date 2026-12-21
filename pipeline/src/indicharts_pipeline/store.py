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

    def live(self, dataset_id: str) -> dict[Key, str]:
        """Current values, leaving out ones the source has withdrawn."""
        return {k: r["value"] for k, r in self.current(dataset_id).items() if "withdrawn" not in r["flags"].split("|")}

    def releases(self) -> list[dict[str, str]]:
        return self.table("releases.csv")

    def diff(self, dataset_id: str, values: dict[Key, Value]) -> list[Change]:
        live = self.live(dataset_id)
        changes: list[Change] = []
        for k in sorted(values):
            old = live.get(k)
            if old is None:
                changes.append(Change("new", k, None, values[k].value))
            elif Decimal(old) != Decimal(values[k].value):
                changes.append(Change("revised", k, old, values[k].value))
        for k in sorted(live):
            if k not in values:
                changes.append(Change("missing", k, live[k], None))
        return changes

    def write(self, dataset_id: str, values: dict[Key, Value], changes: list[Change],
              release: dict[str, str]) -> None:
        rows = self.observations(dataset_id)
        for c in changes:
            if c.kind == "missing":  # a tombstone, so the withdrawal is reported once, never overwritten
                rows.append(dict(zip(OBS_COLUMNS, [*c.key, "", release["id"], "withdrawn", ""], strict=True)))
                continue
            v = values[c.key]
            flags = _flags(v.flags, "revised" if c.kind == "revised" else "")
            rows.append(dict(zip(OBS_COLUMNS, [*c.key, v.value, release["id"], flags, v.ref], strict=True)))
        tables.write(self.obs_path(dataset_id), OBS_COLUMNS, rows, OBS_SORT)
        tables.write(self.root / "releases.csv", REL_COLUMNS, [*self.releases(), release], ["dataset_id", "id"])
