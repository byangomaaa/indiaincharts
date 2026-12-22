"""Map units by LGD id, quintile classes and fitted labels (data only; Task 9 draws them)."""
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

from indicharts_pipeline.pages import geo_map, gsdp
from indicharts_pipeline.pages import maplabels as ml
from indicharts_pipeline.pages.load import load

GEO = Path(__file__).resolve().parents[2] / "data" / "geo" / "india-states.json"
MH, ASSAM, HARYANA, KERALA, DNH, JK = "27", "18", "6", "32", "38", "1"


@pytest.fixture(scope="module")
def inp():
    from conftest import FROZEN
    return load(FROZEN)


@pytest.fixture(scope="module")
def mapped(inp):
    return geo_map.map_units(GEO, inp)


@pytest.fixture(scope="module")
def gsdp_values(inp):
    year = gsdp.rank_year(inp, "gsdp_current", gsdp.ranked_units(inp))
    return year, {g: v for g, v in gsdp.ranking(inp, "gsdp_current", year)}


@pytest.fixture(scope="module")
def layer(inp, mapped, gsdp_values):
    units, disputed, w, h = mapped
    year, vals = gsdp_values
    return geo_map.measure_layer(
        units, vals, "g", "max", "g", names=inp.names, disputed=disputed, size=(w, h),
        tip=lambda n, v, r: f"{n}: ₹{v / 1e5:.2f} lakh crore, rank {r} ({year})",
        no_figure=lambda n: f"{n}: no figure for {year}")


def test_all_36_units_match(mapped):
    units, disputed, w, h = mapped
    assert len(units) == 36 and len(disputed) == 4
    assert (w, h) == (600, 689.3)
    assert {MH, ASSAM, HARYANA, KERALA, DNH, JK} <= set(units)
    assert all({"d", "c", "area_px", "soi_name"} <= set(u) for u in units.values())
    assert all(set(d) == {"d", "between"} for d in disputed)


def test_diacritics_and_ampersands_match(mapped):
    units = mapped[0]
    assert units[DNH]["soi_name"].startswith("DĀDRA")
    assert units["35"]["soi_name"] == "ANDAMAN & NICOBAR"


def test_unknown_soi_name_raises(tmp_path, inp):
    geo = json.loads(GEO.read_text(encoding="utf-8"))
    geo["units"]["ATLANTIS"] = next(iter(geo["units"].values()))
    p = tmp_path / "g.json"
    p.write_text(json.dumps(geo), encoding="utf-8")
    with pytest.raises(ValueError, match="'ATLANTIS'"):
        geo_map.map_units(p, inp)


def test_geography_alias_matches(tmp_path, inp):
    """A boundary file that says Keralam still lands on LGD 32 (alias from geography.csv)."""
    geo = json.loads(GEO.read_text(encoding="utf-8"))
    geo["units"]["KERALAM"] = geo["units"].pop("KERALA")
    p = tmp_path / "g.json"
    p.write_text(json.dumps(geo), encoding="utf-8")
    assert geo_map.map_units(p, inp, geography=GEO.parents[1] / "geography.csv")[0][KERALA]["soi_name"] == "KERALAM"


def test_paths_are_compacted(mapped):
    raw = json.loads(GEO.read_text(encoding="utf-8"))["units"]["MAHĀRĀSHTRA"]["d"]
    assert len(mapped[0][MH]["d"]) < len(raw)


def test_bins_are_quintiles(layer):
    assert len(layer["bins"]) == 32
    counts = [list(layer["bins"].values()).count(b) for b in range(5)]
    assert all(c in (6, 7) for c in counts), counts
    assert layer["bins"][MH] == 4


def test_leader_max_and_min(inp, mapped, gsdp_values):
    units, disputed, w, h = mapped
    vals = gsdp_values[1]
    top = geo_map.measure_layer(units, vals, "g", "max", "g", disputed=disputed, size=(w, h))
    low = geo_map.measure_layer(units, vals, "g", "min", "g", disputed=disputed, size=(w, h))
    assert top["lead"] == MH and low["lead"] == min(vals, key=vals.get)


def test_legend_five_printed_ranges(layer):
    assert len(layer["legend"]) == 5
    assert layer["legend"][4]["hi"] == "46.2"
    assert all(set(r) == {"lo", "hi"} for r in layer["legend"])


def test_labels_fit_or_absent(layer, mapped):
    units = mapped[0]
    assert layer["labels"][MH]["text"] == "46.2"
    assert layer["labels"][MH]["size"] in {fs for _, fs in ml.LEVELS}
    for g, u in units.items():
        if u["area_px"] < 60:
            assert g not in layer["labels"]
    assert len(layer["labels"]) >= 15
    for lab in layer["labels"].values():
        assert set(lab) == {"x", "y", "text", "size"}


def _rhu(v):
    return str((Decimal(repr(v)) / 100000).quantize(Decimal("0.1"), ROUND_HALF_UP))


def test_label_text_is_rounded_value(layer, gsdp_values):
    for g, lab in layer["labels"].items():
        assert lab["text"] == _rhu(gsdp_values[1][g])


def test_map_facts(inp, mapped, layer):
    units, _, w, h = mapped
    facts = geo_map.map_facts(GEO, inp, [layer])
    assert (facts["w"], facts["h"]) == (w, h)
    assert len(facts["units"]) == 36 and len(facts["disputed"]) == 4
    by = {u["geo"]: u for u in facts["units"]}
    assert by[MH]["name"] == "Maharashtra" and by[MH]["classes"] == {"g": "g4"} and by[MH]["marker"] is None
    assert re.fullmatch(r"Maharashtra: ₹46\.22 lakh crore, rank 1 \(2024-25\)", by[MH]["tips"]["g"])
    areas = [units[u["geo"]]["area_px"] for u in facts["units"]]
    assert areas == sorted(areas, reverse=True)
    small = [u for u in facts["units"] if units[u["geo"]]["area_px"] < 60]
    assert small and all(u["marker"] == units[u["geo"]]["c"] for u in small)
    assert facts["layers"] == [layer]
    assert all(d["title"].startswith("Area under inter-state boundary dispute (") for d in facts["disputed"])
    assert any("(Madhya Pradesh & Gujarat)" in d["title"] for d in facts["disputed"])


def test_no_figure_unit(inp, mapped, gsdp_values):
    units, disputed, w, h = mapped
    vals = {g: v for g, v in gsdp_values[1].items() if g != MH}
    lay = geo_map.measure_layer(units, vals, "g", "max", "g", names=inp.names, disputed=disputed, size=(w, h),
                                no_figure=lambda n: f"{n}: no figure for 2024-25")
    facts = geo_map.map_facts(GEO, inp, [lay])
    mh = {u["geo"]: u for u in facts["units"]}[MH]
    assert mh["classes"] == {"g": "gnd"} and mh["tips"]["g"] == "Maharashtra: no figure for 2024-25"


def test_fmt_label_units():
    assert ml.fmt_label("g", 4622000.0) == "46.2"
    assert ml.fmt_label("p", 250000.0) == "2.5L"
    assert ml.fmt_label("m", 33.85) == "33.9"
    with pytest.raises(ValueError):
        ml.fmt_label("x", 1.0)


def test_box_fits_in_square_and_not_across_edge():
    sq = ml.edges_of(ml.parse_rings("M0 0l100 0 0 100 -100 0z"))
    assert ml.box_fits(sq, 50, 50, 40, 14)
    assert not ml.box_fits(sq, 10, 50, 40, 14)
    assert not ml.box_fits(sq, 50, 50, 40, 14, markers=[(55, 50)])
    assert not ml.box_fits(sq, 50, 50, 40, 14, brand=(40, 40, 60, 60))


def test_parse_rings_rejects_unsupported_commands():
    with pytest.raises(ValueError):
        ml.parse_rings("M0 0L10 10z")
