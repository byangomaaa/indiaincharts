"""The daily watch for state GDP on MoSPI's 2022-23 base."""
import json

import httpx
import pytest

from indicharts_pipeline import cli, releasecal
from indicharts_pipeline.fetch import mospi


def client(body, status=200, seen=None):
    def handler(request):
        if seen is not None:
            seen.append(dict(request.url.params))
        return httpx.Response(status, json=body)
    return httpx.Client(transport=httpx.MockTransport(handler))


def row(state, value):
    return {"year": "2025-26", "state": state, "indicator": "Gross State Domestic Product", "unit": "₹ Crore",
            "base_year": "2022-23", "series": "Current", "current_price": value, "constant_price": value}


EMPTY = {"data": [], "msg": "No Data Found"}   # MoSPI's real answer on 2026-12-27
FILLED = {"data": [row("Maharashtra", "5064408"), row("Andhra Pradesh", "1625000"), row("Goa", None)],
          "meta_data": {"totalRecords": 3, "totalPages": 1}}


def run_due(tmp_path, monkeypatch, c):
    monkeypatch.setattr(mospi, "client", lambda: c)
    out = tmp_path / "reminders.json"
    code = cli.main(["due", "--reminders", str(out)])
    return code, [i for i in json.loads(out.read_text(encoding="utf-8")) if i["title"] == releasecal.NEW_BASE_TITLE]


def test_asks_for_the_new_base_and_finds_nothing_yet():
    seen = []
    assert mospi.new_base_states(client(EMPTY, seen=seen)) == []
    assert (seen[0]["base_year"], seen[0]["indicator_code"]) == ("2022-23", "23")


def test_only_states_with_a_figure_count():
    assert mospi.new_base_states(client(FILLED)) == ["Andhra Pradesh", "Maharashtra"]


def test_due_reminds_once_figures_exist(tmp_path, monkeypatch):
    assert run_due(tmp_path, monkeypatch, client(EMPTY)) == (0, [])
    code, items = run_due(tmp_path, monkeypatch, client(FILLED))
    assert code == 0 and len(items) == 1
    assert "2 states and UTs" in items[0]["body"] and "Andhra Pradesh, Maharashtra" in items[0]["body"]


def test_a_failed_check_warns_and_keeps_the_other_reminders(tmp_path, monkeypatch, capsys):
    assert run_due(tmp_path, monkeypatch, client({}, status=500)) == (0, [])
    assert "::warning::" in capsys.readouterr().out


def test_an_unexpected_answer_is_an_error_not_an_empty_list():
    with pytest.raises(mospi.FetchError, match="missing fields"):
        mospi.new_base_states(client({"data": [{"year": "2025-26"}], "meta_data": {"totalRecords": 1, "totalPages": 1}}))
