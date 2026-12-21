"""Shared helpers for owner-uploaded files in pipeline/manual/<source>/."""
import hashlib
import re
from pathlib import Path


class ManualError(Exception):
    pass


def sha256_file(path: Path) -> str:
    if not path.exists():
        raise ManualError(f"{path} not found: put the downloaded file there first")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def meta_value(meta: Path, key: str) -> str:
    """Read one top-level `key: value` line from a .meta.yml note (no YAML library needed)."""
    if not meta.exists():
        raise ManualError(f"{meta} not found: add the .meta.yml note next to the file")
    m = re.search(rf"^{re.escape(key)}:\s*([^\s#]+)", meta.read_text(encoding="utf-8"), re.MULTILINE)
    if not m:
        raise ManualError(f"{meta.name}: no '{key}:' line")
    return m.group(1).strip("\"'")


def check_sha(path: Path, meta: Path, key: str = "sha256") -> str:
    got, want = sha256_file(path), meta_value(meta, key)
    if got != want:
        raise ManualError(f"{path.name}: SHA-256 {got} does not match {meta.name} ({want})")
    return got
