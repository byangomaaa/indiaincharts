// "GDP base year of India", read from the staging build and the facts it was built from.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { esc, strong } from "../src/lib/text.ts";

const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };
const read = (p: string) => readFileSync(new URL(p, import.meta.url), "utf8");
const load = () => ({ f: JSON.parse(read("../.facts/gdp-base-year.json")), h: read("../dist/economy/gdp-base-year/index.html") });

test("the answer, every section, and the status of all 36 states and UTs", on, () => {
  const { f, h } = load();
  assert.ok(h.includes(`<h1>${esc(f.h1)}</h1><p class="answer">${strong(f.answer.text)}</p>`));
  for (const s of ["map", "stand", "rank", "table", "status", "summary", "about", "method", "related", "states"]) assert.match(h, new RegExp(`\\bid="${s}"`), `#${s}`);
  assert.equal(f.status.length, 36);
  for (const r of f.status)
    assert.ok(h.includes(`<tr><th scope="row">${esc(r.name)}</th><td>${esc(r.label)}${r.note ? `<span class="rn">${esc(r.note)}</span>` : ""}</td></tr>`), r.name);
  assert.doesNotMatch(h, /class="st mine/, "no state is red on the map");
});

test("each bar runs from the zero line to its own side, at its share of the longest", on, () => {
  const { f, h } = load();
  const rects = [...h.match(/<ol class="hbars dv"[\s\S]*?<\/ol>/)![0].matchAll(/<rect x="([\d.]+)%" y="2" width="([\d.]+)%"/g)].map((m) => [+m[1], +m[2]]);
  assert.equal(rects.length, f.bars.change.length);
  f.bars.change.forEach((b: { neg: boolean; frac: number }, i: number) => {
    const [x, w] = rects[i];
    assert.ok(Math.abs(w - b.frac * 50) < 0.06, `width ${w}`);
    assert.ok(Math.abs(b.neg ? x + w - 50 : x - 50) < 0.06, `starts at the zero line: ${x} ${w}`);
  });
});

test("the legend swatches are the shades the map uses", on, () => {
  const { f, h } = load();
  const legend = h.match(/<div class="mlegend"[\s\S]*?<\/div>/)![0];
  assert.deepEqual([...legend.matchAll(/class="sw(\d)"/g)].map((m) => +m[1]), f.texts.legend.shades);
  const used = new Set(f.map.units.map((u: { classes: { g: string } }) => u.classes.g));
  assert.deepEqual([...used].sort(), [...f.texts.legend.shades.map((k: number) => `g${k}`), "gnd"].sort());
});

test("state GDP pages, the state-wise table and home lead here", on, () => {
  for (const p of ["economy/gsdp/goa/", "economy/gsdp/maharashtra/", "economy/gsdp/ranking/", ""])
    assert.ok(read(`../dist/${p}index.html`).includes('href="/economy/gdp-base-year/"'), p || "home");
});
