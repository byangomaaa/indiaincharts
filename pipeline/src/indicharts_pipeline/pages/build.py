"""The facts command: one gate-checked JSON per page, plus site.json, cpi.json and text-standard.json.

Every page is built and checked in memory first; if any check fails, GateError lists every problem and nothing is
written. The output depends on /data only (no wall-clock dates), so the same data gives the same bytes.
"""
import json
import shutil
import tempfile
from pathlib import Path

from . import baseyear, calc, fmt, gate, geo_map, gsdp, income, ranking, slugs, statewise, text, texts
from . import maplabels as ml
from .load import Inputs, last_updated, load

SCHEMA = 1
DROP = ("obs", "datasets", "index_json", "csv_rows")  # dataclasses and sets; the calculator index goes to cpi.json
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
    """Map outlines, parsed once, and label layers. A layer (shades, labels, legend) depends only on the measure and
    its values, so it is computed once and shared; each page adds one title per unit (the SVG <title>)."""

    def __init__(self, geo_json: Path, geography: Path, inp: Inputs):
        self.geo_json, self.geography, self.inp = geo_json, geography, inp
        self.mapped = geo_map.map_units(geo_json, inp, geography=geography)
        self.units, self.disputed, w, h = self.mapped
        self.size = (w, h)
        self._layers: dict[tuple, dict] = {}

    def _layer(self, key: str, lead: str, values: dict[str, float]) -> dict:
        k = (key, lead, tuple(sorted(values.items())))
        if k not in self._layers:
            self._layers[k] = geo_map.measure_layer(self.units, values, key, lead, key, names=self.inp.names,
                                                    disputed=self.disputed, size=self.size)
        return self._layers[k]

    def _map_facts(self, layers: list[dict]) -> dict:
        return geo_map.map_facts(self.geo_json, self.inp, layers, geography=self.geography, mapped=self.mapped)

    def facts(self, f: dict, measures: list[tuple[str, str, dict[str, float]]], titles: dict[str, str],
              mine: str | None = None) -> dict:
        """`measures`: (key, lead, values) per layer; `titles`: geo -> title. Adds the label and legend numbers,
        computed from the values, to f["values"], so the gate compares the drawn text with the data."""
        layers = []
        for key, lead, values in measures:
            L = self._layer(key, lead, values)
            _label_values(f["values"], key, L, values)
            layers.append(L)
        m = self._map_facts(layers)
        m["layers"] = [{k: x for k, x in L.items() if k != "tips"} for L in m["layers"]]
        for u in m["units"]:
            del u["tips"]
            u["title"], u["mine"] = titles[u["geo"]], u["geo"] == mine
            u["path"] = None if u["mine"] else gsdp.page_path(self.inp, u["geo"])   # the own state is not a link
        return m

    def outline(self, paths: dict[str, str], shade: dict[str, str]) -> dict:
        """The home map: each unit with its state page (None where there is no page) and its shade class."""
        m = self._map_facts([])
        return {"w": m["w"], "h": m["h"], "disputed": m["disputed"],
                "units": [{"geo": u["geo"], "name": u["name"], "d": u["d"], "marker": u["marker"],
                           "path": paths.get(u["geo"]), "shade": shade[u["geo"]]} for u in m["units"]]}


def _label_values(v: dict[str, str], key: str, layer: dict, values: dict[str, float]) -> None:
    """The numbers a layer's labels and legend must show, from the data: each labelled unit's value and each shade's
    lowest and highest value, as maplabels formats them (the bare number, without the "L" of ₹ lakh)."""
    bare = lambda x: ml.fmt_label(key, x).removesuffix("L")
    for g in layer["labels"]:
        v[f"map:{key}:{g}:label"] = bare(values[g])
    shades: dict[int, list[float]] = {}
    for g, b in layer["bins"].items():
        shades.setdefault(b, []).append(values[g])
    for b, vals in shades.items():
        v[f"map:{key}:legend:{b}:lo"], v[f"map:{key}:legend:{b}:hi"] = bare(min(vals)), bare(max(vals))


def _state_map(mp: _Map, inp: Inputs, f: dict) -> dict:
    ry, v = f["rank_year"], f["values"]
    titles = {g: f"{inp.names[g]}: no figure for {ry}" for g in mp.units}
    ranked = gsdp.ranking(inp, "gsdp_current", ry)
    for r, (g, val) in enumerate(ranked, 1):
        v[f"map:g:{g}"], v[f"map:g:{g}:rank"] = fmt.lakh_crore(val), str(r)
        titles[g] = f"{inp.names[g]}: ₹{v[f'map:g:{g}']} lakh crore, rank {r} ({ry})"   # as the approved map
    return mp.facts(f, [("g", "max", dict(ranked))], titles, mine=f.get("geo"))


def _income_map(mp: _Map, inp: Inputs, f: dict) -> dict:
    ry, v = f["rank_year"], f["values"]
    titles = {g: f"{inp.names[g]}: no figure for {ry}" for g in mp.units}
    ranked = gsdp.ranking(inp, "pcnsdp_current", ry)
    for r, (g, val) in enumerate(ranked, 1):
        v[f"map:p:{g}"], v[f"map:p:{g}:rank"] = fmt.indian(val), str(r)
        titles[g] = f"{inp.names[g]}: ₹{v[f'map:p:{g}']}, rank {r} ({ry})"
    m = mp.facts(f, [("p", "max", dict(ranked))], titles, mine=f.get("geo"))
    for u in m["units"]:
        u["classes"] = {"p": "g" + u["classes"]["p"][1:]}   # the one shade ramp of every state page's map (g0-g4, gnd)
        u["path"] = None if u["mine"] else income.page_path(inp, u["geo"])
    return m


def _ranking_map(mp: _Map, inp: Inputs, f: dict) -> dict:
    """One title per unit across the page's measures, as the approved two-measure map."""
    ms = f["measures"]
    titles = {g: f"{inp.names[g]}. " + "; ".join(
        f"{m['label']}: {ranking.show(m, m['values'][g])} ({m['year']})" if g in m["values"]
        else f"{m['label']}: no figure" for m in ms) for g in mp.units}
    return mp.facts(f, [(m["key"], m["lead"], m["values"]) for m in ms], titles)


def _statewise_map(mp: _Map, inp: Inputs, f: dict) -> dict:
    """The state pages' map of the measure, with no unit in red: the page is about all of them."""
    return (_state_map if f["measure"] == "g" else _income_map)(mp, inp, f)


def _baseyear_map(mp: _Map, inp: Inputs, f: dict) -> dict:
    """Each unit shaded by its status, in the shades of baseyear.STATUS; no figures, so no layer and no labels."""
    m, shade = mp._map_facts([]), {label: s for label, s in baseyear.STATUS.values()}
    label = {r["geo"]: r["label"] for r in f["status"]}
    for u in m["units"]:
        del u["tips"]
        s = shade[label[u["geo"]]]
        u.update({"title": f"{u['name']}: {label[u['geo']]}", "mine": False, "path": gsdp.page_path(inp, u["geo"]),
                  "classes": {"g": "gnd" if s is None else f"g{s}"}})
    return m


MAPS = {"baseyear": _baseyear_map, "state": _state_map, "income": _income_map, "ranking": _ranking_map, "statewise": _statewise_map}


# --- pages -----------------------------------------------------------------------------------------------------

def _facts(inp: Inputs) -> list[tuple[str, dict]]:
    states = sorted(gsdp.ranked_units(inp), key=lambda g: inp.names[g])
    out = [("state", gsdp.state_facts(inp, g)) for g in states]
    out += [("income", income.state_facts(inp, g)) for g in income.RELEASED]
    out += [("ranking", ranking.page_facts(inp, k)) for k in ("richest", "poorest")]
    out += [("statewise", statewise.page_facts(inp, m)) for m in ("g", "p")]
    if inp.base_status:
        out.append(("baseyear", baseyear.page_facts(inp)))
    out.append(("calc", calc.page_facts(inp)))
    return out


def _page(kind: str, f: dict, inp: Inputs, mp: _Map) -> dict:
    """The page as checked: the facts plus kind, map and fixed text (still holding obs and datasets for the gate)."""
    lu = last_updated(inp, f["obs"])
    h1 = text.h1(kind, f)
    header, rows = text.csv_rows(kind, f, inp)
    p = {**f, "schema": SCHEMA, "kind": kind,
         "map": MAPS[kind](mp, inp, f) if kind in MAPS else None}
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
    p["texts"] = texts.texts_for(kind, p, inp)   # adds the numbers it prints to p["values"]
    if kind == "state" and (to := income.page_path(inp, f["geo"])):   # the income figure leads to the income page
        pc = f["stand"][2]
        p["stand"] = [*f["stand"][:2], {**pc, "sub": f"{pc['sub']}.", "link": {"text": text.h1("income", f), "path": to}}]
    if kind == "state":
        p["neighbours"] = {k: None if g is None else {"geo": g, "name": inp.names[g], "path": _state_path(g)}
                           for k, g in f["neighbours"].items()}
    return p


def _links(p: dict) -> list[str]:
    if p["kind"] == "state":
        return [n["path"] for n in (p["neighbours"]["above"], p["neighbours"]["below"]) if n] + [RICH, POOR, CALC]
    if p["kind"] in ("income", "statewise", "baseyear"):
        return [s["path"] for s in p["texts"]["siblings"]]
    if p["kind"] == "ranking":
        return [x["href"] for x in p["links"]]
    return [RICH, POOR]


def _page_links(p: dict) -> list[str]:
    """Every state-page address the page links to besides its siblings: bar and table names, map units and the
    all-states block. Each must be a page of this release (write_all)."""
    rows = [*p.get("rank_bars", []), *(b for bars in p.get("bars", {}).values() for b in bars)]
    rows += p["table"] if p["kind"] in ("ranking", "statewise") else []
    rows += (p["map"] or {}).get("units", []) + p["texts"]["all_states"]["items"] + p["texts"]["siblings"]
    asked = [r["href"].split("#")[0] for r in p.get("related", []) if r["href"]]   # "" for a place on the same page
    return list(dict.fromkeys([*(r["path"] for r in rows if r.get("path")), *filter(None, asked)]))


def _written(p: dict) -> dict:
    out = {k: v for k, v in p.items() if k not in DROP}
    if "measures" in out:
        out["measures"] = [{k: v for k, v in m.items() if k != "obs"} for m in out["measures"]]
    return out


def _home(pages: dict[str, dict], mp: _Map, inp: Inputs) -> dict:
    """Three headline answers, each from its ranking page's own strings, the state list and the map."""
    def answer(page_id: str, key: str) -> dict:
        p = pages[page_id]
        tm = next(t for t in p["two_measures"] if t["key"] == key)
        m = next(m for m in p["measures"] if m["key"] == key)
        lead = m["ranked"][0][0]  # the figure is the leader's, so the credit names the leader's own source
        return {"key": key, "label": tm["label"], "name": tm["name"], "figure": tm["figure"], "year": m["year"],
                "path": p["path"], "caption": text.caption(m["year"], text.short(text.measure_datasets(inp, m, [lead])))}
    state_pages = [p for p in pages.values() if p["kind"] == "state"]
    states = sorted(({"name": p["name"], "path": p["path"]} for p in state_pages), key=lambda s: s["name"])
    # shaded as every state map (GSDP in the rank year: one layer, the same on every state page), with its legend
    # and caption; no unit is red, since the home page has no own state (owner review 2026-12-23)
    sp = state_pages[0]
    shade = {u["geo"]: u["classes"]["g"] for u in sp["map"]["units"]}
    return {"answers": [answer(slugs.RICHEST, "g"), answer(slugs.RICHEST, "p"), answer(slugs.POOREST, "m")],
            "states": states, "state_count": len(states), "links": [p["path"] for p in pages.values()],
            "map": mp.outline({p["geo"]: p["path"] for p in state_pages}, shade),
            "legend": sp["texts"]["legend"], "map_caption": sp["captions"]["map"], "map_hint": sp["texts"]["map_hint"]}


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
        problems += [f"{e['page_id']}: link {x!r} is not a page" for x in _page_links(pages[e["page_id"]])
                     if x not in paths - {e["path"]}]
    if problems:
        raise GateError(problems)

    site = {"schema": SCHEMA, "pages": entries, "home": _home(pages, mp, inp), "corrections": inp.corrections}
    files = {f"{i}.json": _dump(_written(p)) for i, p in pages.items()}
    files.update({"cpi.json": _dump(pages[slugs.CALC]["index_json"]), "site.json": _dump(site),
                  "text-standard.json": _dump({"banned": text.BANNED})})
    _replace(out, files)
    return list(pages)


def _replace(out: Path, files: dict[str, str]) -> None:
    """Write `files` into a new sibling folder, then swap it in for `out`: no file of an earlier run survives."""
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{out.name}.", dir=out.parent))
    try:
        tmp.chmod(0o755)
        for name, body in files.items():
            (tmp / name).write_text(body, encoding="utf-8")
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    old = tmp.with_name(tmp.name + ".old")
    if out.exists():
        out.rename(old)
    tmp.rename(out)
    shutil.rmtree(old, ignore_errors=True)
