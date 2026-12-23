import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { loadPage, loadSite, pagesOf } from "../src/lib/facts.ts";

const COMMON = ["kind", "page_id", "path", "title", "h1", "meta", "crumbs", "last_updated", "jsonld", "csv",
                "sources", "method", "citation", "captions", "notes", "card"];
const STATE = ["answer", "stand", "trend", "rank_bars", "table", "summary", "map", "related", "neighbours", "texts"];

function statePage(id: string): Record<string, unknown> {
  const p: Record<string, unknown> = { schema: 1 };
  for (const k of [...COMMON, ...STATE]) p[k] = k.length; // values are not checked, only presence
  return { ...p, kind: "state", page_id: id, title: `Title of ${id}` };
}

const dir = mkdtempSync(join(tmpdir(), "facts-"));
const write = (name: string, o: unknown) => writeFileSync(join(dir, `${name}.json`), JSON.stringify(o));
write("good", statePage("good"));
const { title: _t, ...noTitle } = statePage("bad");
write("bad", noTitle);
write("future", { ...statePage("future"), schema: 2 });
write("site", { schema: 1, pages: [{ kind: "state", page_id: "good" }], home: { answers: [], states: [], state_count: 0, map: {}, legend: {}, map_caption: "", map_hint: "", links: [] }, corrections: [] });

test("loadPage returns a complete page", () => {
  const p = loadPage("good", dir);
  assert.equal(p.kind, "state");
  assert.equal(p.title, "Title of good");
});

test("loadPage names the missing key", () => {
  assert.throws(() => loadPage("bad", dir), { message: 'facts/bad.json: missing "title"' });
});

test("loadPage refuses another schema number", () => {
  assert.throws(() => loadPage("future", dir), /facts\/future\.json: schema 2, expected 1/);
});

test("loadPage checks the keys of the page's kind", () => {
  const { neighbours: _n, ...p } = statePage("noneighbours");
  write("noneighbours", p);
  assert.throws(() => loadPage("noneighbours", dir), { message: 'facts/noneighbours.json: missing "neighbours"' });
});

test("loadSite checks its keys too", () => {
  assert.equal(loadSite(dir).pages.length, 1);
  const d2 = mkdtempSync(join(tmpdir(), "facts-"));
  writeFileSync(join(d2, "site.json"), JSON.stringify({ schema: 1, pages: [], home: { answers: [], states: [], state_count: 0, map: {}, legend: {}, map_caption: "", map_hint: "", links: [] } }));
  assert.throws(() => loadSite(d2), { message: 'facts/site.json: missing "corrections"' });
  writeFileSync(join(d2, "site.json"), JSON.stringify({ schema: 1, pages: [], corrections: [], home: { answers: [], states: [], state_count: 0, map: {}, map_caption: "", map_hint: "", links: [] } }));
  assert.throws(() => loadSite(d2), { message: 'facts/site.json: missing "home.legend"' });
  writeFileSync(join(d2, "site.json"), JSON.stringify({ schema: 1, pages: [], corrections: [], home: { answers: [], states: [], state_count: 0, map: {}, legend: {}, map_caption: "", links: [] } }));
  assert.throws(() => loadSite(d2), { message: 'facts/site.json: missing "home.map_hint"' });
});

test("pagesOf loads every page of one kind", () => {
  assert.deepEqual(pagesOf("state", dir).map((p) => p.page_id), ["good"]);
  assert.deepEqual(pagesOf("calc", dir), []);
});

test("loadPage requires the page texts on every content kind", () => {
  const { texts: _x, ...p } = statePage("notexts");
  write("notexts", p);
  assert.throws(() => loadPage("notexts", dir), { message: 'facts/notexts.json: missing "texts"' });
  for (const kind of ["ranking", "calc"]) {
    write(`${kind}-notexts`, { ...p, kind, measures: 1, two_measures: 1, bars: 1, links: 1, default: 1, months: 1, chart: 1 });
    assert.throws(() => loadPage(`${kind}-notexts`, dir), { message: `facts/${kind}-notexts.json: missing "texts"` });
  }
});

// Reads the generated site/.facts (git-ignored): it runs where a build runs, as pages.test.ts does.
const built = process.env.INDICHARTS_ENV
  ? {} : { skip: "INDICHARTS_ENV is not set: no generated facts to read (CI generates them before a build)" };

test("the real facts carry texts", built, () => {
  for (const kind of ["state", "ranking", "calc"] as const) for (const p of pagesOf(kind)) assert.ok(p.texts.share, p.page_id);
});

test("loadMedia fails without the media manifest, or without an entry for a page or the brand card", async () => {
  const { loadMedia } = await import("../src/lib/facts.ts");
  const d = mkdtempSync(join(tmpdir(), "facts-"));
  writeFileSync(join(d, "site.json"), JSON.stringify({ schema: 1, pages: [{ kind: "state", page_id: "gsdp-goa" }], home: { answers: [], states: [], state_count: 0, map: {}, legend: {}, map_caption: "", map_hint: "", links: [] }, corrections: [] }));
  assert.throws(() => loadMedia(d), /media\.json: not found/);
  const goa = { card: "cards/gsdp-goa.2d711642.png", csv: "csv/gsdp-goa.1a2b3c4d.csv", embed: "embed/gsdp-goa.0a0b0c0d.svg" };
  writeFileSync(join(d, "media.json"), JSON.stringify({ site: { card: "cards/site.12345678.png" } }));
  assert.throws(() => loadMedia(d), /no entry for gsdp-goa/);
  writeFileSync(join(d, "media.json"), JSON.stringify({ "gsdp-goa": goa }));
  assert.throws(() => loadMedia(d), /no entry for site/);
  writeFileSync(join(d, "media.json"), JSON.stringify({ "gsdp-goa": { card: goa.card, csv: goa.csv }, site: { card: "cards/site.12345678.png" } }));
  assert.throws(() => loadMedia(d), /gsdp-goa.*embed/);
  writeFileSync(join(d, "media.json"), JSON.stringify({ "gsdp-goa": goa, site: { card: "cards/site.12345678.png" } }));
  const m = loadMedia(d);
  assert.equal(m.pages["gsdp-goa"].card, goa.card);
  assert.equal(m.site.card, "cards/site.12345678.png");
});
