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
