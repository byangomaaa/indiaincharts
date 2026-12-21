"""Replay recorded MoSPI answers; any request not recorded answers 404."""
import json
from pathlib import Path

import httpx


def _key(path: str, params: dict) -> tuple:
    return path, tuple(sorted((k, str(v)) for k, v in params.items()))


def transport(path: Path, edit=None) -> httpx.MockTransport:
    log = json.loads(path.read_text(encoding="utf-8"))
    table = {_key(e["path"], e["params"]): e["body"] for e in log}
    if edit:
        edit(table)

    def handler(request: httpx.Request) -> httpx.Response:
        body = table.get(_key(request.url.path, dict(request.url.params)))
        return httpx.Response(200, json=body) if body is not None else httpx.Response(404, json={"msg": "not recorded"})

    return httpx.MockTransport(handler)
