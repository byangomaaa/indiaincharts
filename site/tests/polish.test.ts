// Design polish (docs/decisions.md, 2026-12-24: "Design polish (owner approved four changes)"), read from the staging
// build of site/dist, the facts it was built from and the CSS and script sources. Expected strings come from the
// facts, never literal figures.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { esc } from "../src/lib/text.ts";
import * as EN from "../src/strings/en.ts";

const { S } = EN;
const showAll = (n: number) => (EN as unknown as { showAll: (n: number) => string }).showAll(n);

const dist = new URL("../dist/", import.meta.url);
const page = (p: string) => readFileSync(new URL(p.replace(/^\//, "") + "index.html", dist), "utf8");
const facts = (id: string) => JSON.parse(readFileSync(new URL(`../.facts/${id}.json`, import.meta.url), "utf8"));
const css = (f: string) => readFileSync(new URL(`../src/styles/${f}`, import.meta.url), "utf8");
const js = (f: string) => readFileSync(new URL(`../public/js/${f}`, import.meta.url), "utf8");
const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };
const RANKING = ["richest-state", "poorest-state"];
// The stroke width a CSS rule (selector given as a regex source) sets, as a number.
const width = (text: string, sel: string) => {
  const m = new RegExp(`${sel}\\{[^}]*stroke-width:([\\d.]+)`).exec(text);
  assert.ok(m, `no stroke-width for ${sel}`);
  return Number(m![1]);
};

test("1. own state: an ink ring of 2.5 map units on a wider surface halo, the own marker ringed in ink", () => {
  const all = css("atlas.css") + css("components.css");
  const ring = width(all, String.raw`\.indiamap :is\(\.mine,\.lr\) \.ring`), halo = width(all, String.raw`\.indiamap :is\(\.mine,\.lr\) \.halo`);
  assert.equal(ring, 2.5);
  assert.ok(halo >= 6 && halo <= 7, `halo ${halo}`);
  assert.ok((halo - ring) / 2 >= 1.75, "a surface gap shows outside the ring");
  assert.match(all, /\.indiamap :is\(\.mine,\.lr\) \.ring\{fill:none;stroke:var\(--ink\)/);
  assert.equal(width(all, String.raw`\.indiamap \.mk\.mine circle:not\(\.hit\)`), 1.5);
  assert.match(all, /\.lr\{[^}]*pointer-events:none/, "the ring layer never takes a tap or a hover");
});

test("1. ranking maps: each measure's leader gets the ring, drawn above the states, shown for the checked measure", on, () => {
  for (const id of RANKING) {
    const f = facts(id), h = page(f.path);
    const svg = h.match(/<svg[^>]*class="indiamap mm"[\s\S]*?<\/svg>/)![0];
    const lastUnit = Math.max(...[...svg.matchAll(/<(?:a|g) [^>]*class="st /g)].map((x) => x.index!));
    const firstAfter = svg.search(/<(?:a|g) [^>]*class="mk |<g class="lb/);
    for (const l of f.map.layers) {
      const u = f.map.units.find((x: { geo: string }) => x.geo === l.lead);
      const at = new RegExp(`class="st [^"]*\\blead-${l.key}\\b[^"]*"><title>${esc(u.title).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}</title><path id="([^"]+)"`).exec(svg);
      assert.ok(at, `${id}: the ${l.key} leader's path has an id`);
      const ref = at![1];
      const layer = `<g class="lr" data-m="${l.key}" aria-hidden="true"><use href="#${ref}" class="halo"></use><use href="#${ref}" class="shape"></use><use href="#${ref}" class="ring"></use></g>`;
      const i = svg.indexOf(layer);
      assert.ok(i > lastUnit, `${id}: the ${l.key} ring layer comes after every state`);
      assert.ok(i < firstAfter, `${id}: and before the markers and labels`);
      assert.equal(svg.split(`id="${ref}"`).length - 1, 1, `${id}: one path, referenced, not copied`);
      const rule = css(`rank-${l.key}.css`);
      assert.ok(rule.includes(`.rk:has(#m-${l.key}:checked) [data-m]:not([data-m="${l.key}"]){display:none}`), `rank-${l.key}.css hides the other rings`);
      assert.match(rule, new RegExp(`\\.rk:has\\(#m-${l.key}:checked\\) \\.mm \\.mk\\.ld-${l.key} circle:not\\(\\.hit\\)\\{fill:var\\(--hl\\);stroke-width:1\\.5\\}`));
    }
    assert.equal((svg.match(/<g class="lr"/g) ?? []).length, f.map.layers.length);
  }
  assert.doesNotMatch(page("/economy/gsdp/maharashtra/"), /class="lr"/, "state pages keep the own-state group");
  assert.doesNotMatch(page("/"), /class="lr"/, "the home map has no red and no ring");
});

test("1. share pictures of a ranking map keep only the checked measure's layers and draw the rings", () => {
  const s = js("share.js");
  assert.match(s, /c\.querySelectorAll\("\[data-m\]"\)/, "every layer of another measure is dropped from the copy");
  assert.match(s, /c\.querySelectorAll\("use"\)/, "a <use> is drawn as its own path in the copy");
});

test("2. year table: the growth figure beside the value from 640 px, under it on phones", () => {
  const a = css("atlas.css");
  assert.match(a, /\.gt \.rn\{display:block\}/);
  const m = /@media \(min-width:640px\)\{\.gt \.rn,\.gt td:nth-child\(3\):not\(:has\(\.rn\)\)::after\{([^}]*)\}\.gt td:nth-child\(3\):not\(:has\(\.rn\)\)::after\{content:"";font-size:\.8em\}/.exec(a);
  assert.ok(m, "a 640 px rule for .gt .rn, and the same empty slot where a value has no growth figure (values line up)");
  for (const p of ["display:inline-block", "text-align:right", "margin-left:.5em"]) assert.ok(m![1].includes(p), p);
  assert.match(m![1], /min-width:[\d.]+(em|ch)/);
  // The growth figures are the second value column of the year table (the page's rows), so the slot rule can name it.
  const tpl = readFileSync(new URL("../src/pages/economy/gsdp/[state].astro", import.meta.url), "utf8");
  assert.match(tpl, /td: \[\{ v: r\.cur \}, \{ v: r\.con, rn: /);
});

test("3. ranking table: every row in the HTML, clipped and the button shown from first paint where scripts run", on, () => {
  assert.equal(showAll(36), "Show all 36 states and UTs");
  assert.equal((S as Record<string, string>).showFewer, "Show fewer");
  for (const id of RANKING) {
    const f = facts(id), h = page(f.path);
    const body = h.match(/<table id="data-table"[\s\S]*?<\/table>/)![0].match(/<tbody>[\s\S]*<\/tbody>/)![0];
    assert.equal((body.match(/<tr>/g) ?? []).length, f.table.length, `${id}: every row in the HTML`);
    for (const r of f.table) assert.ok(body.includes(`${esc(r.name)}</`), r.name);
    assert.match(h, /<table id="data-table" class="clip" data-asis>/, `${id}: the clipping class is in the HTML (first paint)`);
    assert.ok(h.includes(`<button type="button" class="tmore" aria-controls="data-table" aria-expanded="false" data-less="${(S as Record<string, string>).showFewer}">${esc(showAll(f.table.length))}</button>`), id);
  }
  for (const p of ["/economy/gsdp/maharashtra/", "/economy/gsdp/assam/", "/tools/inflation-calculator/"])
    assert.doesNotMatch(page(p), /class="tmore"|class="[^"]*\bclip\b/, `${p}: no button, no clipping`);
  const a = css("atlas.css");
  // Clipping and the button only where scripts run (no-JS readers and browsers without the query see every row).
  assert.match(a, /@media \(scripting:enabled\)\{table\.clip tbody tr:nth-child\(n\+11\)\{display:none\}\.tmore\{display:inline-block\}\}/);
  assert.equal((a.match(/table\.clip tbody/g) ?? []).length, 1, "no clipping outside the query");
  assert.match(a, /\.tmore\{display:none;[^}]*min-height:44px/);
  assert.ok(a.indexOf("@media (scripting:enabled){table.clip") > a.indexOf(".tmore{display:none;"), "the query comes after the hidden default, so it wins");
  assert.doesNotMatch(a.match(/\.tmore\{[^}]*\}/)![0], /--hl/, "no red on the button");
  const s = js("sort.js");
  assert.doesNotMatch(s, /\.hidden|classList\.add\("clip"\)/, "the script only toggles on a click; the first state is in the HTML and CSS");
  assert.match(s, /addEventListener\("click", function \(\) \{\s*var open/);
  assert.match(s, /scrollIntoView\(\{ block: "nearest" \}\)/);
  assert.match(s, /aria-expanded/);
  assert.doesNotMatch(s, /["'`]Show (all|fewer)/, "the labels come from the page, not the script");
});

test("4. summary paragraphs sit 10 px apart, the heading keeps the section gap", () => {
  const a = css("atlas.css");
  assert.match(a, /\.summary\{gap:10px\}\.summary h2\{margin-bottom:4px\}\.summary p\{margin:0;max-width:64ch\}/);
});
