"""The facts command: one gate-checked JSON per page, plus site.json, cpi.json and text-standard.json.

Every page is built and checked in memory first; if any check fails, GateError lists every problem and nothing is
written. The output depends on /data only (no wall-clock dates), so the same data gives the same bytes.
"""
import json
from pathlib import Path

from . import calc, fmt, gate, geo_map, gsdp, ranking, slugs, text
from .load import Inputs, last_updated, load

SCHEMA = 1
DROP = ("obs", "datasets", "index_json")  # dataclasses and sets; the calculator index goes to cpi.json
RICH, POOR, CALC = f"/economy/{slugs.RICHEST}/", f"/economy/{slugs.POOREST}/", f"/tools/{slugs.CALC}/"


class GateError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


def _dump(x) -> str:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, indent=1) + "\n"


def _state_path(g: str) -> str:
    return f"/economy/gsdp/{slugs.slug(g)}/"


# --- map -------------------------------------------------------------------------------------------------------

class _Map:
    """Map outlines and label layers. A layer (shades, labels, legend) depends only on the measure, so it is computed
    once and shared; each page adds its own tooltips."""

    def __init__(self, geo_json: Path, geography: Path, inp: Inputs):
        self.geo_json, self.geography, self.inp = geo_json, geography, inp
        self.units, self.disputed, w, h = geo_map.map_units(geo_json, inp, geography=geography)
        self.size = (w, h)
        self._layers: dict[tuple[str, str], tuple[dict, dict]] = {}

    def _layer(self, key: str, lead: str, values: dict[str, float]) -> dict:
        if (key, lead) not in self._layers:
            self._layers[(key, lead)] = (values, geo_map.measure_layer(
                self.units, values, key, lead, key, names=self.inp.names, disputed=self.disputed, size=self.size))
        seen, layer = self._layers[(key, lead)]
        if seen != values:
            raise ValueError(f"map layer {key}/{lead}: two pages give different values")
        return layer

    def facts(self, f: dict, measures: list[tuple[str, str, dict[str, float], str, dict[str, str]]],
              mine: str | None = None) -> dict:
        """`measures`: (key, lead, values, year, tips). Adds the label and legend numbers to f["values"]."""
        v, layers = f["values"], []
        for key, lead, values, year, tips in measures:
            L = self._layer(key, lead, values)
            for g, lab in L["labels"].items():
                v[f"map:{key}:{g}:label"] = _token(lab["text"])
            for i, b in enumerate(L["legend"]):
                v[f"map:{key}:legend:{i}:lo"], v[f"map:{key}:legend:{i}:hi"] = _token(b["lo"]), _token(b["hi"])
            no_figure = {g: f"{self.inp.names[g]}: no figure for {year}" for g in self.units if g not in tips}
            layers.append({**L, "tips": {**tips, **no_figure}})
        m = geo_map.map_facts(self.geo_json, self.inp, layers, geography=self.geography)
        m["layers"] = [{k: x for k, x in L.items() if k != "tips"} for L in m["layers"]]  # the units carry the tips
        for u in m["units"]:
            u["mine"] = u["geo"] == mine
        return m


def _token(label: str) -> str:
    """The number the gate reads in a map label ("46.2", "6.5L" -> "6.5")."""
    (t,) = gate.numbers_in(label)
    return t


def _state_map(mp: _Map, inp: Inputs, f: dict) -> dict:
    ry, v, tips = f["rank_year"], f["values"], {}
    ranked = gsdp.ranking(inp, "gsdp_current", ry)
    for r, (g, val) in enumerate(ranked, 1):
        v[f"map:g:{g}"], v[f"map:g:{g}:rank"] = fmt.lakh_crore(val), str(r)
        tips[g] = f"{inp.names[g]}: ₹{v[f'map:g:{g}']} lakh crore ({ry}), rank {r}"   # as the rank bar titles
    return mp.facts(f, [("g", "max", dict(ranked), ry, tips)], mine=f["geo"])


def _ranking_map(mp: _Map, inp: Inputs, f: dict) -> dict:
    rows = {r["geo"]: r for r in f["table"]}
    layers = []
    for m in f["measures"]:
        k, n = m["key"], f["values"][f"n_ranked_{m['key']}"]
        tips = {g: f"{inp.names[g]}: {ranking._show(m, val)} ({m['year']}), rank {rows[g][f'rank_{k}']} of {n}"
                for g, val in m["values"].items()}                                      # as the bar titles
        layers.append((k, m["lead"], m["values"], m["year"], tips))
    return mp.facts(f, layers)


# --- pages -----------------------------------------------------------------------------------------------------

def _facts(inp: Inputs) -> list[tuple[str, dict]]:
    states = sorted(gsdp.ranked_units(inp), key=lambda g: inp.names[g])
    out = [("state", gsdp.state_facts(inp, g)) for g in states]
    out += [("ranking", ranking.page_facts(inp, k)) for k in ("richest", "poorest")]
    out.append(("calc", calc.page_facts(inp)))
    return out


def _page(kind: str, f: dict, inp: Inputs, mp: _Map) -> dict:
    """The page as checked: the facts plus kind, map and fixed text (still holding obs and datasets for the gate)."""
    lu = last_updated(inp, f["obs"])
    h1 = text.h1(kind, f)
    header, rows = text.csv_rows(kind, f, inp)
    p = {**f, "schema": SCHEMA, "kind": kind,
         "map": _state_map(mp, inp, f) if kind == "state" else _ranking_map(mp, inp, f) if kind == "ranking" else None}
    p.update({
        "h1": h1, "title": text.title(kind, f), "meta": text.meta_description(f["answer"]["text"]),
        "crumbs": text.breadcrumbs(h1, f["path"]), "last_updated": lu.isoformat(),
        # media addresses carry a content hash, known only once the site has drawn the card and CSV (media.json)
        "jsonld": text.jsonld(kind, f, None, None, inp),
        "csv": {"header": header, "rows": rows},
        "sources": text.sources(f, inp), "method": [list(r) for r in text.method_rows(kind, f, inp)],
        "citation": text.citation(h1, f["path"], lu.year, lu, text.publishers(f, inp)),
        "captions": text.captions(kind, f, inp), "notes": text.notes_for(None, {"notes": f["notes"]}, inp),
    })
    if kind == "state":
        p["neighbours"] = {k: None if g is None else {"geo": g, "name": inp.names[g], "path": _state_path(g)}
                           for k, g in f["neighbours"].items()}
    return p


def _links(p: dict) -> list[str]:
    if p["kind"] == "state":
        return [n["path"] for n in (p["neighbours"]["above"], p["neighbours"]["below"]) if n] + [RICH, POOR, CALC]
    if p["kind"] == "ranking":
        return [x["href"] for x in p["links"]]
    return [RICH, POOR]


def _written(p: dict) -> dict:
    out = {k: v for k, v in p.items() if k not in DROP}
    if "measures" in out:
        out["measures"] = [{k: v for k, v in m.items() if k != "obs"} for m in out["measures"]]
    return out


def _home(pages: dict[str, dict]) -> dict:
    """Three headline answers, each from its ranking page's own strings, and the state list."""
    def answer(page_id: str, key: str) -> dict:
        p = pages[page_id]
        tm = next(t for t in p["two_measures"] if t["key"] == key)
        m = next(m for m in p["measures"] if m["key"] == key)
        return {"key": key, "label": tm["label"], "name": tm["name"], "figure": tm["figure"], "year": m["year"],
                "path": p["path"]}
    states = sorted(({"name": p["name"], "path": p["path"]} for p in pages.values() if p["kind"] == "state"),
                    key=lambda s: s["name"])
    return {"answers": [answer(slugs.RICHEST, "g"), answer(slugs.RICHEST, "p"), answer(slugs.POOREST, "m")],
            "states": states, "links": [p["path"] for p in pages.values()]}


def write_all(data_dir: Path, geo_json: Path, out: Path) -> list[str]:
    """Build, check and write every page; returns the page ids written. Raises GateError (writing nothing)."""
    inp = load(data_dir)
    mp = _Map(geo_json, data_dir / "geography.csv", inp)
    pages = {f["page_id"]: _page(kind, f, inp, mp) for kind, f in _facts(inp)}

    problems = [x for p in pages.values() for x in gate.check_page(p, p["kind"])]
    problems += gate.check_site(list(pages.values()))
    paths = {p["path"] for p in pages.values()}
    entries = [{"page_id": i, "kind": p["kind"], "path": p["path"], "title": p["title"],
                "last_updated": p["last_updated"], "links": _links(p)} for i, p in pages.items()]
    for e in entries:
        problems += [f"{e['page_id']}: link {x!r} is not a page" for x in e["links"] if x not in paths - {e["path"]}]
    if problems:
        raise GateError(problems)

    site = {"schema": SCHEMA, "pages": entries, "home": _home(pages), "corrections": inp.corrections}
    files = {f"{i}.json": _dump(_written(p)) for i, p in pages.items()}
    files.update({"cpi.json": _dump(pages[slugs.CALC]["index_json"]), "site.json": _dump(site),
                  "text-standard.json": _dump({"banned": text.BANNED})})
    out.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        (out / name).write_text(body, encoding="utf-8")
    return list(pages)
