"""States and UTs that share a land border, by LGD code: read off the Survey of India outlines of data/geo and checked
against them by tests/test_pages_income.py. One entry per pair. The map draws only the largest part of Puducherry, so its
borders with Andhra Pradesh (Yanam) and Kerala (Mahe) are added by hand."""

_PAIRS = """1-2 1-3 1-37 2-3 2-5 2-6 2-9 2-37 3-4 3-6 3-8 4-6 5-9 6-7 6-8 6-9 7-9 8-9 8-23 8-24 9-10 9-20 9-22 9-23
10-19 10-20 11-19 12-13 12-18 13-14 13-18 14-15 14-18 15-16 15-18 16-18 17-18 18-19 19-20 19-21 20-21 20-22 21-22 21-28
22-23 22-27 22-28 22-36 23-24 23-27 24-27 24-38 27-29 27-30 27-36 27-38 28-29 28-33 28-34 28-36 29-30 29-32 29-33 29-36
32-33 32-34 33-34"""

BY_HAND = {frozenset(("28", "34")), frozenset(("32", "34"))}
PAIRS = {frozenset(p.split("-")) for p in _PAIRS.split()}


def of(geo: str) -> set[str]:
    return {g for p in PAIRS if geo in p for g in p if g != geo}
