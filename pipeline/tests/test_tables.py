import pytest

from indicharts_pipeline import tables


def test_write_sorts_by_key_and_reads_back(tmp_path):
    p = tmp_path / "t.csv"
    tables.write(p, ["a", "b"], [{"a": "2", "b": "x"}, {"a": "1", "b": "y, z"}], ["a"])
    assert p.read_text(encoding="utf-8") == 'a,b\n1,"y, z"\n2,x\n'
    assert tables.read(p) == [{"a": "1", "b": "y, z"}, {"a": "2", "b": "x"}]


def test_missing_file_reads_as_empty(tmp_path):
    assert tables.read(tmp_path / "none.csv") == []


def test_unexpected_column_is_refused(tmp_path):
    with pytest.raises(ValueError, match="unexpected columns"):
        tables.write(tmp_path / "t.csv", ["a"], [{"a": "1", "zz": "2"}], ["a"])
