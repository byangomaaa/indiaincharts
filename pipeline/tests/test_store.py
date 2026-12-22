from indicharts_pipeline.store import Change, Store, Value


def release(rid, ds="ds"):
    return {"id": f"{ds}@{rid}", "dataset_id": ds, "fetched_at": rid, "published": rid[:10],
            "reference": "", "snapshot": "", "sha256": "x", "source_unit": "u"}


def test_first_write_then_unchanged(tmp_path):
    s = Store(tmp_path)
    v = {("i", "27", "2024-25"): Value("100")}
    ch = s.diff("ds", v)
    assert ch == [Change("new", ("i", "27", "2024-25"), None, "100")]
    s.write("ds", v, ch, release("2026-12-21T01:00:00Z"))
    assert s.diff("ds", {("i", "27", "2024-25"): Value("100.0")}) == []
    assert len(s.releases()) == 1


def test_revision_adds_a_row_and_keeps_the_old_one(tmp_path):
    s = Store(tmp_path)
    k = ("i", "27", "2024-25")
    s.write("ds", {k: Value("100")}, s.diff("ds", {k: Value("100")}), release("2026-12-21T01:00:00Z"))
    ch = s.diff("ds", {k: Value("104")})
    assert ch == [Change("revised", k, "100", "104")]
    s.write("ds", {k: Value("104")}, ch, release("2026-12-22T01:00:00Z"))
    rows = s.observations("ds")
    assert [r["value"] for r in rows] == ["100", "104"]
    assert rows[1]["flags"] == "revised"
    assert s.current("ds")[k]["value"] == "104"


def test_missing_value_is_reported_not_written(tmp_path):
    s = Store(tmp_path)
    k = ("i", "27", "2024-25")
    s.write("ds", {k: Value("100")}, s.diff("ds", {k: Value("100")}), release("2026-12-21T01:00:00Z"))
    assert s.diff("ds", {}) == [Change("missing", k, "100", None)]


def test_withdrawn_value_is_recorded_once_then_quiet_and_can_return(tmp_path):
    s = Store(tmp_path)
    k = ("i", "27", "2024-25")
    s.write("ds", {k: Value("100")}, s.diff("ds", {k: Value("100")}), release("2026-12-21T01:00:00Z"))
    gone = s.diff("ds", {})
    assert gone == [Change("missing", k, "100", None)]
    s.write("ds", {}, gone, release("2026-12-22T01:00:00Z"))
    assert s.diff("ds", {}) == []                                   # day 3: nothing new to report
    assert s.observations("ds")[-1]["flags"] == "withdrawn" and s.observations("ds")[-1]["value"] == ""
    assert s.live("ds") == {}
    back = s.diff("ds", {k: Value("101")})
    assert back == [Change("new", k, None, "101")]
    s.write("ds", {k: Value("101")}, back, release("2026-12-23T01:00:00Z"))
    assert s.live("ds") == {k: "101"} and [r["value"] for r in s.observations("ds")] == ["100", "", "101"]
