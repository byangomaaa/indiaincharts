"""load-manual: read an owner-uploaded source, check it, and write its observations."""
from datetime import datetime
from pathlib import Path

from .. import checks, releasecal
from ..geo import Geo
from ..store import Key, Store, Value
from . import niti, rbi, states

DATASET = {"rbi": "rbi-handbook-states", "niti": "niti-mpi"}


def run(source: str, store: Store, geo: Geo, folder: Path, now: datetime) -> str:
    if source == "states":   # one dataset per state document
        return "\n".join(_write(ds, values, info, store, now) for ds, values, info in states.load_all(folder, geo))
    ds = DATASET[source]
    if source == "rbi":
        values, info = rbi.load(folder, geo, store.live("mospi-nas-state"))
    else:
        values, info = niti.load(folder, geo)
    return _write(ds, values, info, store, now)


def _write(ds: str, values: dict[Key, Value], info: dict, store: Store, now: datetime) -> str:
    changes = store.diff(ds, values)
    if not changes:
        return f"{ds}: no change"
    live = store.live(ds)
    after = live | {k: v.value for k, v in values.items()}
    reasons = checks.holds(changes, after, {k[1] for k in live}, checks.load_thresholds())
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    release = {"id": f"{ds}@{stamp}", "dataset_id": ds, "fetched_at": stamp, "published": info["published"],
               "reference": info["reference"], "snapshot": "", "sha256": info["sha256"],
               "source_unit": info["source_unit"]}
    store.write(ds, values, changes, release)
    if ds in releasecal.ARRIVES:   # a state's own document has no known next date
        releasecal.mark_received(store, ds, info["reference"], release["id"], now.date())
    lines = [f"{ds}: {len(changes)} change(s); {info['matched']} values cross-checked against {info.get('against', 'MoSPI')}"]
    lines += [f"HOLD: {r}" for r in reasons]
    return "\n".join(lines)
