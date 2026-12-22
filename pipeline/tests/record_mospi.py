"""Record real MoSPI answers for the tests: uv run python tests/record_mospi.py (run once, then commit)."""
import json
from datetime import date
from pathlib import Path

import httpx

from indicharts_pipeline.fetch import mospi

OUT = Path(__file__).parent / "fixtures" / "mospi-2026-12-21.json"


class Recorder(httpx.HTTPTransport):
    def __init__(self):
        super().__init__()
        self.log: list[dict] = []

    def handle_request(self, request):
        resp = super().handle_request(request)
        resp.read()
        self.log.append({"path": request.url.path, "params": dict(request.url.params), "body": json.loads(resp.content)})
        return resp


if __name__ == "__main__":
    rec = Recorder()
    with httpx.Client(transport=rec, headers=mospi.HEADERS, timeout=60) as c:
        mospi.fetch_nas(c)
        mospi.fetch_cpi_2012(c)
        mospi.fetch_cpi_2024(c, date(2026, 12, 21))
        # January case: a year with no month yet answers "No Data Found" (true until mid-February 2027).
        mospi.get_all(c, "/api/cpi/getCPIData", {"base_year": "2024", "series": "Current", "year": 2027,
                      "state_code": 1, "sector_code": 3, "division_code": 0}, allow_empty=True)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(rec.log, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"recorded {len(rec.log)} answers to {OUT}")
