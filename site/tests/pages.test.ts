// Reads the built site/dist (staging build) and the facts it was built from. Expected strings come from the facts,
// never literal figures: the data robot changes the numbers (Ruling P6). Structural checks stay literal.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";

const dist = new URL("../dist/", import.meta.url);
const page = (p: string) => readFileSync(new URL(p.replace(/^\//, "") + "index.html", dist), "utf8");
const facts = (id: string) => JSON.parse(readFileSync(new URL(`../.facts/${id}.json`, import.meta.url), "utf8"));
const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const re = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };

const content = () => JSON.parse(readFileSync(new URL("../.facts/site.json", import.meta.url), "utf8"))
  .pages.filter((p: { kind: string }) => p.kind !== "site") as { kind: string; page_id: string; path: string }[];

test("35 content pages exist", on, () => {
  const pages = content();
  assert.equal(pages.length, 35);
  for (const p of pages) assert.ok(existsSync(new URL(p.path.slice(1) + "index.html", dist)), p.path);
});

test("Maharashtra answer, figure and red state", on, () => {
  const h = page("/economy/gsdp/maharashtra/");
  const f = facts("gsdp-maharashtra");
  assert.match(h, /<h1[^>]*>GDP of Maharashtra<\/h1>/);
  assert.match(h, new RegExp(`<strong>${re(esc(f.answer.figure))}</strong>`));
  assert.match(h, /class="[^"]*\bmine\b/);
  assert.doesNotMatch(h, /\sstyle="/);
});

test("Assam credits RBI with its publication date and the note", on, () => {
  const h = page("/economy/gsdp/assam/");
  const f = facts("gsdp-assam");
  const rbi = f.sources.find((s: string) => s.includes("RBI, Handbook of Statistics on Indian States"));
  assert.ok(rbi, "the facts name the RBI source");
  assert.match(rbi, /\(tables? [\d, and]+\), published \d{1,2} \w+ \d{4}/);
  assert.ok(h.includes(esc(rbi)), rbi);
  for (const n of f.notes) assert.ok(h.includes(esc("Note: " + n)), n);
  assert.doesNotMatch(h, /href="https?:\/\/[^"]*rbi\.org\.in/);
});

test("staging shows ad boxes, three on a state page", on, () => {
  assert.equal((page("/economy/gsdp/goa/").match(/class="ad ad-in"/g) ?? []).length, 3);
  assert.equal((page("/economy/richest-state/").match(/class="ad ad-in"/g) ?? []).length, 2);
  assert.equal((page("/tools/inflation-calculator/").match(/class="ad ad-in"/g) ?? []).length, 1);
});

test("calculator works without script: default result in HTML", on, () => {
  const h = page("/tools/inflation-calculator/");
  assert.match(h, /<output[^>]*>₹[\d,]+\.\d\d<\/output>/);
  assert.ok(h.includes(`>${esc(facts("inflation-calculator").default.value_str)}</output>`));
});

test("the map is never cropped: all units and disputed areas are drawn, one SVG per page", on, () => {
  for (const id of ["gsdp-maharashtra", "richest-state", "poorest-state"]) {
    const f = facts(id);
    const h = page(f.path);
    const n = f.map.units.length + f.map.disputed.length;
    assert.equal((h.match(/<svg[^>]*class="indiamap/g) ?? []).length, 1, id);
    assert.equal((h.match(/<g class="st[ "]/g) ?? []).length, n, id);
    for (const u of f.map.units) assert.ok(h.includes(`<title>${esc(u.title)}</title>`), u.title);
  }
});

test("content pages keep the security policy: no style attribute, no inline script but JSON-LD, no on* handler", on, () => {
  for (const p of content()) {
    const h = page(p.path);
    assert.doesNotMatch(h, /\sstyle="/, p.path);
    assert.doesNotMatch(h, /\son[a-z]+=/i, p.path);
    for (const m of h.matchAll(/<script\b([^>]*)>/g)) assert.match(m[1], /\bsrc="|type="application\/ld\+json"/, p.path);
  }
});

test("each page loads only its own scripts", on, () => {
  const js = (h: string) => [...h.matchAll(/<script[^>]*src="([^"]+)"/g)].map((m) => m[1]).sort();
  assert.deepEqual(js(page("/economy/gsdp/goa/")), ["/js/share.js", "/js/sort.js", "/js/theme.js"]);
  assert.deepEqual(js(page("/economy/poorest-state/")), ["/js/share.js", "/js/sort.js", "/js/theme.js"]);
  assert.deepEqual(js(page("/tools/inflation-calculator/")), ["/js/calc.js", "/js/share.js", "/js/sort.js", "/js/theme.js"]);
  assert.ok(existsSync(new URL("tools/inflation-calculator/cpi.json", dist)));
});

test("ranking pages render the texts legend of each measure", on, () => {
  const f = facts("richest-state");
  const h = page(f.path);
  for (const m of f.measures) {
    const lg = f.texts.legend[m.key];
    assert.ok(h.includes(`<p>${esc(lg.h)}</p>`), lg.h);
    for (const it of lg.items) assert.ok(h.includes(esc(it)), it);
  }
});
