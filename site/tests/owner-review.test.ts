// The owner's review changes (docs/decisions.md, 2026-12-23: "Site owner review: 16 changes"), read from the staging
// build of site/dist, the facts it was built from, the card drawings and the CSS sources. Expected strings come from
// the facts, never literal figures.
import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { loadPage, type PageFacts } from "../src/lib/facts.ts";
import { cardSvg } from "../src/cards/card.ts";
import { posterSvg } from "../src/lib/poster.ts";
import { esc } from "../src/lib/text.ts";

const dist = new URL("../dist/", import.meta.url);
const page = (p: string) => readFileSync(new URL(p.replace(/^\//, "") + "index.html", dist), "utf8");
const facts = (id: string) => JSON.parse(readFileSync(new URL(`../.facts/${id}.json`, import.meta.url), "utf8"));
const siteFacts = () => JSON.parse(readFileSync(new URL("../.facts/site.json", import.meta.url), "utf8"));
const css = (f: string) => readFileSync(new URL(`../src/styles/${f}`, import.meta.url), "utf8");
const js = (f: string) => readFileSync(new URL(`../public/js/${f}`, import.meta.url), "utf8");
const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };
const built = process.env.INDICHARTS_ENV
  ? {} : { skip: "INDICHARTS_ENV is not set: no generated facts to read (CI generates them before a build)" };
const HI = "#e54f3d";
const DOTS = /<line [^>]*stroke-dasharray="[^"]+"[^>]*\/>/g;

test("1. home map: shaded by the facts classes, with the state maps' legend and caption, no red", on, () => {
  const home = siteFacts().home, h = page("/");
  const svg = h.match(/<svg[^>]*class="indiamap home"[\s\S]*?<\/svg>/)![0];
  for (const u of home.map.units) assert.ok(svg.includes(`<g class="st ${u.shade}"><title>${esc(u.name)}</title>`), u.name);
  assert.ok(new Set(home.map.units.map((u: { shade: string }) => u.shade)).size >= 5, "five shades and no figure");
  assert.doesNotMatch(svg, /\bmine\b/);
  assert.ok(h.includes(`<p>${esc(home.legend.h)}</p>`), home.legend.h);
  for (const it of home.legend.items) assert.ok(h.includes(`</i>${esc(it)}</li>`), it);
  assert.ok(h.includes(`<p class="mcredit">${esc(home.map_caption)}</p>`), home.map_caption);
  assert.match(svg, /<text class="wm" x="0" y="[\d.]+">IndiCharts<\/text><\/svg>$/);
  assert.doesNotMatch(css("components.css"), /\.indiamap\.home \.g2/, "no flat-fill override in dark mode");
});

test("2. a dotted break before the own bar outside the top bars, on the page and on the card", on, () => {
  const a = facts("gsdp-assam"), h = page(a.path);
  const list = h.match(/<ol class="hbars"[\s\S]*?<\/ol>/)![0];
  assert.match(list, /<li class="gap" aria-hidden="true"><\/li><li class="mine"/);
  assert.equal((list.match(/class="gap"/g) ?? []).length, 1);
  assert.doesNotMatch(page("/economy/gsdp/maharashtra/"), /class="gap"/);
  assert.match(css("atlas.css"), /\.hbars \.gap\{[^}]*dotted/);
  assert.match(js("share.js"), /li:not\(\.gap\)/, "share.js skips the break when it reads the bars");
  for (const svg of [cardSvg(a), posterSvg(a, "land"), posterSvg(a, "port")]) assert.equal((svg.match(DOTS) ?? []).length, 1);
  assert.equal((cardSvg(facts("gsdp-maharashtra")).match(DOTS) ?? []).length, 0);
});

test("4. ranking bars show bare numbers under a heading that names the unit", on, () => {
  for (const id of ["richest-state", "poorest-state"]) {
    const f = facts(id), h = page(f.path);
    for (const m of f.measures) {
      assert.ok(h.includes(`<span data-m="${m.key}">${esc(f.texts.bars_h2[m.key])}</span>`), f.texts.bars_h2[m.key]);
      for (const b of f.bars[m.key]) assert.ok(h.includes(`<b>${esc(b.value_str)}</b>`), b.value_str);
    }
    const values = [...h.matchAll(/<ol class="hbars"[\s\S]*?<\/ol>/g)].flatMap((l) => [...l[0].matchAll(/<b>([^<]*)<\/b>/g)].map((x) => x[1]));
    assert.ok(values.length >= 20 && values.every((v) => /^[\d,.]+$/.test(v)), values.join(" "));
  }
});

test("5. ranking hero: the answer row is not stretched by the map where the hero has two columns (760 px and up)", () => {
  assert.match(css("atlas.css"), /@media \(min-width:760px\)\{\.hero\{[^}]*\}\.rk \.hero\{grid-template-rows:auto 1fr\}\}/);
});

test("6, 11. the survey note on the poorest page and the calculator's notes are printed", on, () => {
  for (const id of ["poorest-state", "inflation-calculator"]) {
    const f = facts(id);
    for (const n of f.notes) assert.ok(page(f.path).includes(`<li>Note: ${esc(n)}</li>`), n);
  }
  assert.ok(facts("poorest-state").notes.some((n: string) => n.startsWith("These are survey estimates (NFHS-5).")));
});

test("7, 8, 10. ranking cards: one claim line in light text, the leader's bar labelled, one red mark", built, () => {
  for (const id of ["richest-state", "poorest-state"]) {
    const f = loadPage(id) as Extract<PageFacts, { kind: "ranking" }>;
    const svg = cardSvg(f);
    assert.equal(f.card.claim!.length, 1);
    assert.match(svg, new RegExp(`<text [^>]*fill="#f1f1ef"[^>]*>${esc(f.card.claim![0])}</text>`), id);
    const lead = f.card.bars![0];
    assert.ok(["1st", "Lowest"].includes(lead.rank_label), lead.rank_label);
    assert.ok(svg.includes(`>${lead.rank_label}</text>`), `${id}: leader label drawn`);
    assert.equal(svg.split(HI).length - 1, 1, `${id}: red marks the leader's bar only`);
  }
  assert.equal((loadPage("poorest-state").card.bars_title!.match(/per person/g) ?? []).length, 1);
});

test("9. calculator card: the claim line with the page's average rate, nothing red", built, () => {
  const f = loadPage("inflation-calculator") as Extract<PageFacts, { kind: "calc" }>;
  const svg = cardSvg(f);
  assert.ok(f.card.claim![0].includes(`${f.values.rate}% a year`), f.card.claim![0]);
  assert.ok(svg.includes(`>${esc(f.card.claim![0])}</text>`));
  assert.equal(svg.split(HI).length - 1, 0);
});

test("12. Source and method: a Next update row on every content page", on, () => {
  for (const p of siteFacts().pages) {
    const f = facts(p.page_id);
    const [label, value] = f.method.at(-1);
    assert.equal(label, "Next update", p.page_id);
    assert.ok(page(p.path).includes(`<dt>Next update</dt><dd>${esc(value)}</dd>`), p.page_id);
  }
});

test("15. pages without a rail use one column from 1000 px; pages with a rail keep it", on, () => {
  assert.match(css("atlas.css"), /@media \(min-width:1000px\)\{[^@]*\.page\.norail\{grid-template-columns:minmax\(0,1fr\)\}/);
  for (const p of ["/", "/about/", "/contact/", "/methodology/", "/corrections/", "/privacy/", "/terms/"])
    assert.match(page(p), /<div class="page[^"]*\bnorail\b/, p);
  for (const p of ["/economy/gsdp/assam/", "/economy/richest-state/", "/tools/inflation-calculator/"])
    assert.doesNotMatch(page(p), /<div class="page[^"]*\bnorail\b/, p);
});

test("16. favicon: SVG, 32 x 32 ICO and 180 x 180 touch icon, linked from every page", on, () => {
  const svg = readFileSync(new URL("favicon.svg", dist), "utf8");
  assert.match(svg, /^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" viewBox="0 0 32 32"/);
  assert.ok(svg.includes("#141414") && svg.includes("#ca3324"), "ink mark with the site red");
  assert.doesNotMatch(svg, /<text|style=/, "drawn as shapes, no font and no style attribute");
  const ico = readFileSync(new URL("favicon.ico", dist));
  assert.deepEqual([...ico.subarray(0, 6)], [0, 0, 1, 0, 1, 0], "an ICO with one image");
  assert.deepEqual([ico[6], ico[7]], [32, 32]);
  assert.equal(ico.readUInt32LE(18), 22, "the PNG starts after the directory");
  assert.equal(ico.subarray(22, 26).toString("latin1"), "\x89PNG");
  const png = readFileSync(new URL("apple-touch-icon.png", dist));
  assert.equal(png.subarray(1, 4).toString("latin1"), "PNG");
  assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [180, 180]);
  for (const p of ["/", "/about/", "/economy/gsdp/assam/", "/economy/richest-state/", "/tools/inflation-calculator/"]) {
    const h = page(p);
    assert.ok(h.includes('<link rel="icon" href="/favicon.ico" sizes="32x32">'), p);
    assert.ok(h.includes('<link rel="icon" href="/favicon.svg" type="image/svg+xml">'), p);
    assert.ok(h.includes('<link rel="apple-touch-icon" href="/apple-touch-icon.png">'), p);
  }
  assert.ok(existsSync(new URL("favicon.svg", dist)));
});
