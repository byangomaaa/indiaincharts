// "Per capita income of {State}" pages, read from the staging build and the facts it was built from.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { esc, strong } from "../src/lib/text.ts";

const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };
const read = (p: string) => readFileSync(new URL(p, import.meta.url), "utf8");
const json = (id: string) => JSON.parse(read(`../.facts/${id}.json`));
const pages = () => json("site").pages.filter((p: { kind: string }) => p.kind === "income") as { page_id: string; path: string }[];

test("each released income page shows its answer, map, trend, comparison, table, differences and sources", on, () => {
  assert.ok(pages().length >= 1);
  for (const p of pages()) {
    const f = json(p.page_id), h = read(`../dist${p.path}index.html`);
    assert.ok(h.includes(`<h1>${esc(f.h1)}</h1><p class="answer">${strong(f.answer.text)}</p>`), p.path);
    for (const id of ["map", "stand", "card", "trend", "rank", "table", "summary", "differ", "method", "related", "states"])
      assert.match(h, new RegExp(`\\bid="${id}"`), `${p.path} #${id}`);
    for (const [a, b] of f.texts.differ) assert.ok(h.includes(`<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`), a);
    for (const s of f.summary) assert.ok(h.includes(strong(s)), s);
    assert.equal((h.match(/<ol class="hbars"[\s\S]*?<\/ol>/)![0].match(/<li /g) ?? []).length, f.rank_bars.length);
    assert.match(h, /class="st g[0-4]"/, "the state maps' shade classes");
    assert.doesNotMatch(h, /class="[^"]*\bp[0-4]\b/);
    assert.ok(h.includes(`href="https://indicharts.com${p.path}"`), "canonical");
  }
});

test("the tooltip prints rupees on income pages and lakh crore on GDP pages", on, () => {
  const inc = read(`../dist${pages()[0].path}index.html`), gdp = read("../dist/economy/gsdp/bihar/index.html");
  assert.doesNotMatch(inc, /data-u=/);
  assert.match(inc, /data-v="2025-26\|76,300\|/);
  assert.match(gdp, /data-u=" lakh cr"/);
});
