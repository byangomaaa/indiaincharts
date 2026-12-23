// The build-time share cards (1200 × 675): SVG text from the facts, PNG through resvg with the committed fonts.
// Reads the generated site/.facts, so it runs where a build runs (as facts.test.ts and pages.test.ts do).
import { test } from "node:test";
import assert from "node:assert/strict";
import { Resvg } from "@resvg/resvg-js";
import { loadPage, loadSite, type PageFacts } from "../src/lib/facts.ts";
import { brandSvg, cardPng, cardSvg, CARD_FONTS } from "../src/cards/card.ts";
import { esc } from "../src/lib/text.ts";

const built = process.env.INDICHARTS_ENV
  ? {} : { skip: "INDICHARTS_ENV is not set: no generated facts to read (CI generates them before a build)" };

const content = () => loadSite().pages.map((p) => loadPage(p.page_id));
// the drawn text (tags and their attributes, such as the aria-label, left out): a ₹ followed by a digit is a figure,
// "₹ lakh crore" a unit
const figures = (svg: string) => svg.replace(/<[^>]*>/g, " ").match(/₹\d/g) ?? [];
const HI = "#e54f3d";

test("Maharashtra card: a 1200 × 675 PNG that is not blank", built, () => {
  const f = loadPage("gsdp-maharashtra");
  const svg = cardSvg(f);
  const png = cardPng(svg);
  assert.deepEqual([...png.subarray(1, 4)].map((c) => String.fromCharCode(c)).join(""), "PNG");
  const ihdr = Buffer.from(png.subarray(16, 24));
  assert.equal(ihdr.readUInt32BE(0), 1200);
  assert.equal(ihdr.readUInt32BE(4), 675);
  // 100 pixels sampled across the image are not all one colour
  const r = new Resvg(svg, { font: { fontFiles: CARD_FONTS, loadSystemFonts: false, defaultFontFamily: "Anek Latin" } }).render();
  const px = r.pixels, seen = new Set<string>();
  for (let k = 0; k < 100; k++) {
    const i = (Math.floor((k * px.length) / 400) & ~3);
    seen.add(`${px[i]},${px[i + 1]},${px[i + 2]}`);
  }
  assert.ok(seen.size > 1, "the card is a single colour");
});

test("Maharashtra card text: title, address, credit", built, () => {
  const f = loadPage("gsdp-maharashtra");
  const svg = cardSvg(f);
  assert.match(f.card.title, /^GDP of Maharashtra, \d{4}-\d{2}$/);
  assert.ok(svg.includes(esc(f.card.title)));
  assert.ok(svg.includes("indicharts.com/economy/gsdp/maharashtra"));
  assert.ok(svg.includes(esc(f.captions.card)) && svg.includes("Chart: IndiCharts, CC BY 4.0"));
});

test("every card: one ₹ figure, the brand, the page address and the credit; standalone SVG without style", built, () => {
  for (const f of content()) {
    const svg = cardSvg(f);
    // the calculator's title names the amount converted ("₹100 in 2013 is worth"); the result is the card's one figure
    const n = figures(svg).length - figures(f.card.title).length;
    assert.equal(n, 1, `${f.page_id}: ${figures(svg).join(" ")}`);
    assert.ok(svg.includes(esc(f.card.figure)), f.page_id);
    assert.ok(svg.includes(`indicharts.com${f.path}`), f.page_id);
    assert.ok(svg.includes(esc(f.captions.card)), f.page_id);
    assert.ok(svg.includes(">IndiCharts</text>"), f.page_id);
    assert.ok(svg.startsWith('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675"'), f.page_id);
    assert.doesNotMatch(svg, /\sstyle=|\sclass=/, f.page_id);
    assert.doesNotMatch(svg, /font-stretch="\d/, `${f.page_id}: resvg reads font-stretch keywords only`);
  }
});

test("ranking cards: the facts title, the leader's figure and name, five bars with only the leader red", built, () => {
  for (const id of ["richest-state", "poorest-state"]) {
    const f = loadPage(id) as Extract<PageFacts, { kind: "ranking" }>;
    const svg = cardSvg(f);
    assert.match(f.card.title, /^(Richest|Poorest) state in India, \d{4}-\d{2}$/);
    assert.ok(svg.includes(esc(f.card.title)) && svg.includes(`>${esc(f.card.name!)}<`), id);
    assert.equal(f.card.bars!.length, 5);
    for (const b of f.card.bars!) assert.ok(svg.includes(`>${esc(b.name)}<`), `${id}: ${b.name}`);
    assert.equal(svg.split(HI).length - 1, 1, `${id}: red marks the leader's bar only`);
  }
});

test("calculator card: the facts title and figure, a value line by year", built, () => {
  const f = loadPage("inflation-calculator") as Extract<PageFacts, { kind: "calc" }>;
  const svg = cardSvg(f);
  assert.ok(svg.includes(esc(f.card.title)) && svg.includes(esc(f.card.figure)) && svg.includes(esc(f.card.unit)));
  assert.match(svg, /<polyline [^>]*points="[\d. ,]+"/);
  assert.ok(svg.includes(`>${f.chart[0][0]}<`) && svg.includes(`>${f.chart[f.chart.length - 1][0]}<`));
});

test("brand card: the name, the address and the licence, no figure", built, () => {
  const site = loadSite();
  const svg = brandSvg(site);
  assert.equal(figures(svg).length, 0);
  assert.ok(svg.includes(">IndiCharts</text>") && svg.includes(">indicharts.com</text>") && svg.includes("CC BY 4.0"));
  assert.equal(svg.split(HI).length - 1, 0, "no red: the brand card has no subject");
  const png = cardPng(svg);
  assert.equal(Buffer.from(png.subarray(16, 20)).readUInt32BE(0), 1200);
});
