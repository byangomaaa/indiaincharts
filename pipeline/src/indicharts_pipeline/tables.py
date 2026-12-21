"""Read and write the CSV tables in /data: UTF-8, one header row, rows sorted by key."""
import csv
from pathlib import Path


def read(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write(path: Path, columns: list[str], rows: list[dict[str, str]], key: list[str]) -> None:
    for r in rows:
        extra = set(r) - set(columns)
        if extra:
            raise ValueError(f"{path.name}: unexpected columns {sorted(extra)}")
    ordered = sorted(rows, key=lambda r: tuple(r.get(k, "") for k in key))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        for r in ordered:
            w.writerow({c: r.get(c, "") for c in columns})
