import pytest

from indicharts_pipeline import tables
from indicharts_pipeline.geo import Geo, GeoError


def geo(data_dir):
    return Geo(tables.read(data_dir / "geography.csv"))


def test_every_source_spelling_resolves(data_dir):
    g = geo(data_dir)
    assert g.resolve("Jammu & Kashmir") == g.resolve("Jammu and Kashmir") == "1"
    assert g.resolve("  maharashtra ") == "27"
    assert g.resolve("Dadra & Nagar Haveli & Daman & Diu") == "38"
    assert g.resolve("The Dadra And Nagar Haveli And Daman And Diu") == "38"
    assert g.resolve("Keralam") == g.resolve("Kerala") == "32"
    assert g.resolve("All India") == g.resolve("India") == g.resolve("All-India") == "IN"


def test_unknown_name_fails_loudly(data_dir):
    with pytest.raises(GeoError, match="unknown place name 'Mumbai'"):
        geo(data_dir).resolve("Mumbai")


def test_alias_claimed_twice_is_refused():
    rows = [{"id": "1", "name": "A", "aliases": "X"}, {"id": "2", "name": "B", "aliases": "x"}]
    with pytest.raises(GeoError, match="belongs to both"):
        Geo(rows)
