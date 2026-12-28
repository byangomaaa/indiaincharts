from indicharts_pipeline import tables


def test_geography_has_36_units_plus_india_with_unique_ids(data_dir):
    rows = tables.read(data_dir / "geography.csv")
    ids = [r["id"] for r in rows]
    assert len(rows) == 37 and len(set(ids)) == 37 and "IN" in ids
    assert {r["type"] for r in rows} == {"country", "state", "ut"}


def test_reference_tables_point_at_each_other(data_dir):
    sources = {r["id"] for r in tables.read(data_dir / "sources.csv")}
    datasets = tables.read(data_dir / "datasets.csv")
    assert {d["source_id"] for d in datasets} <= sources
    assert {d["arrives"] for d in datasets} <= {"api", "manual", "derived"}
    assert all(d["how"] for d in datasets if d["arrives"] == "manual")
    for s in tables.read(data_dir / "sources.csv"):
        assert s["credit"].endswith("Visualised by IndiCharts."), s["id"]


def test_indicators_cover_the_first_release(data_dir):
    ids = {r["id"] for r in tables.read(data_dir / "indicators.csv")}
    assert ids == {"gsdp_current", "gsdp_constant", "pcnsdp_current", "pcnsdp_constant",
                   "cpi_2012", "cpi_2024", "cpi_linked", "mpi_headcount",
                   "gsdp_current_2022_23", "gsdp_constant_2022_23", "pcnsdp_current_2022_23"}
