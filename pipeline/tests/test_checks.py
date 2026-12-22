from indicharts_pipeline.checks import fy_next, fy_prev, holds, load_thresholds, month_next, month_prev
from indicharts_pipeline.store import Change

T = load_thresholds()


def test_period_steps():
    assert (fy_prev("2024-25"), fy_next("2024-25")) == ("2023-24", "2025-26")
    assert (fy_prev("2000-01"), fy_next("1999-00")) == ("1999-00", "2000-01")
    assert (month_prev("2026-01"), month_next("2025-12")) == ("2025-12", "2026-01")


def test_quiet_update_passes():
    k = ("gsdp_current", "27", "2025-26")
    after = {("gsdp_current", "27", "2024-25"): "100", k: "110"}
    assert holds([Change("new", k, None, "110")], after, {"27"}, T) == []


def test_big_revision_holds():
    k = ("gsdp_current", "27", "2023-24")
    after = {("gsdp_current", "27", "2022-23"): "100", k: "112", ("gsdp_current", "27", "2024-25"): "120"}
    r = holds([Change("revised", k, "105", "112")], after, {"27"}, T)
    assert any("revised by 6.7%" in x for x in r)


def test_unusual_growth_holds_both_sides():
    k = ("gsdp_current", "27", "2024-25")
    after = {("gsdp_current", "27", "2023-24"): "100", k: "140", ("gsdp_current", "27", "2025-26"): "141"}
    r = holds([Change("new", k, None, "140")], after, {"27"}, T)
    assert any("growth 40.0%" in x for x in r)


def test_cpi_jump_holds():
    k = ("cpi_linked", "IN", "2026-12")
    after = {("cpi_linked", "IN", "2026-11"): "110.43", k: "114.00"}
    assert any("CPI moved 3.2%" in x for x in holds([Change("new", k, None, "114.00")], after, {"IN"}, T))


def test_missing_and_new_state_hold():
    gone = Change("missing", ("gsdp_current", "27", "2024-25"), "100", None)
    newgeo = Change("new", ("gsdp_current", "6", "2024-25"), None, "100")
    r = holds([gone, newgeo], {newgeo.key: "100"}, {"27"}, T)
    assert any("missing" in x for x in r) and any("new state/UT 6" in x for x in r)


def test_first_load_has_no_new_state_hold():
    ch = Change("new", ("gsdp_current", "27", "2024-25"), None, "100")
    assert holds([ch], {ch.key: "100"}, set(), T) == []
