// The two state-by-year tables, read from the staging build and the facts it was built from.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { esc, relHref, strong } from "../src/lib/text.ts";

const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };
const read = (p: string) => readFileSync(new URL(p, import.meta.url), "utf8");
const json = (id: string) => JSON.parse(read(`../.facts/${id}.json`));
const IDS = ["statewise-gdp", "statewise-per-capita-income"];

test("each table page shows its answer, every section, and every state in every year", on, () => {
  for (const id of IDS) {
    const f = json(id), h = read(`../dist${f.path}index.html`);
    assert.ok(h.includes(`<h1>${esc(f.h1)}</h1><p class="answer">${strong(f.answer.text)}</p>`), id);
    for (const s of ["map", "stand", "table", "rank", "summary", "method", "related", "states"]) assert.match(h, new RegExp(`\\bid="${s}"`), `${id} #${s}`);
    const table = h.match(/<table[\s\S]*?<\/table>/)![0];
    assert.match(table, /^<table id="data-table" class="wide" data-asis data-pic="6">/, "all rows open; the picture draws six columns");
    assert.equal((table.match(/<th scope="col"/g) ?? []).length, 2 + f.years.length);
    for (const r of f.table)
      assert.ok(table.includes(`<tr><th scope="row"><a href="${relHref(f.path, r.path)}">${esc(r.name)}</a></th>${[r.rank, ...r.cells].map((c: string) => `<td>${c}</td>`).join("")}</tr>`), r.name);
    assert.equal((table.match(/<tr>/g) ?? []).length, 33);
    assert.doesNotMatch(h, /class="st mine/, "no state is red on the map");
    assert.ok(h.includes(`href="https://indicharts.com${f.path}"`), "canonical");
  }
});

test("state and ranking pages lead to the table of their measure", on, () => {
  const has = (p: string, to: string) => assert.ok(read(`../dist${p}index.html`).includes(`href="${to}"`) || read(`../dist${p}index.html`).includes(`href="${relHref(p, to)}"`), `${p} -> ${to}`);
  has("/economy/gsdp/goa/", "/economy/gsdp/ranking/");
  has("/economy/per-capita-income/goa/", "/economy/per-capita-income/ranking/");
  for (const p of ["/economy/richest-state/", "/economy/poorest-state/", "/tools/inflation-calculator/"])
    for (const to of ["/economy/gsdp/ranking/", "/economy/per-capita-income/ranking/"]) has(p, to);
});
