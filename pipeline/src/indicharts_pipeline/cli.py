"""indicharts-pipeline: refresh (daily, CI) | load-manual rbi|niti|states (owner's Mac) | due (reminders) | facts (site)."""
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
from .pages import build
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
    m.add_argument("source", choices=["rbi", "niti", "states"])
    d = sub.add_parser("due")
    d.add_argument("--reminders", type=Path, required=True)
    f = sub.add_parser("facts")
    f.add_argument("--out", type=Path, required=True)
    f.add_argument("--data", type=Path, default=argparse.SUPPRESS)  # also accepted after the sub-command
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
        elif a.cmd == "facts":
            ids = build.write_all(a.data, a.data / "geo" / "india-states.json", a.out)
            print(f"facts: wrote {len(ids)} pages to {a.out}")
        elif a.cmd == "load-manual":
            print(load.run(a.source, store, geo, MANUAL / a.source, now))
        else:
            items = releasecal.reminders(store.table("release_calendar.csv"), store.table("datasets.csv"), now.date())
            try:
                with mospi.client() as c:
                    states = mospi.new_base_states(c)
                if states:
                    items.append(releasecal.new_base(states))
            except mospi.FetchError as e:  # a warning on the run; the other reminders still go out
                print(f"::warning::check for the 2022-23 state series failed: {e}")
            a.reminders.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"{len(items)} reminder(s)")
    except build.GateError as e:
        print(f"facts: FAIL: {len(e.problems)} problem(s)", file=sys.stderr)
        for problem in e.problems:
            print(problem, file=sys.stderr)
        return 1
    except (mospi.FetchError, NormaliseError, GeoError, ManualError) as e:
        print(f"pipeline: FAIL: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
