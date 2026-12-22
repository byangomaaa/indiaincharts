"""Map every source's place names to LGD state codes (data/geography.csv). Unknown names fail."""


class GeoError(Exception):
    pass


def _norm(name: str) -> str:
    return " ".join(name.replace("&", " and ").casefold().split())


class Geo:
    def __init__(self, rows: list[dict[str, str]]):
        self._by: dict[str, str] = {}
        for r in rows:
            for alias in [r["name"], *r.get("aliases", "").split("|")]:
                if not alias:
                    continue
                k = _norm(alias)
                if self._by.get(k, r["id"]) != r["id"]:
                    raise GeoError(f"alias {alias!r} belongs to both {self._by[k]} and {r['id']}")
                self._by[k] = r["id"]

    def resolve(self, name: str) -> str:
        try:
            return self._by[_norm(name)]
        except KeyError:
            raise GeoError(f"unknown place name {name.strip()!r}: add it to data/geography.csv aliases") from None
