import { test } from "node:test";
import assert from "node:assert/strict";
import { niceMax, niceStep, valueSvg, trendSvg, xLabelIndices, VALUE_BOXES, TREND_BOXES, LIGHT_PAINT } from "../src/lib/trend.ts";

test("nice axis as in the prototype (common.nice_max, nice_step)", () => {
  assert.equal(niceMax(51.006), 60);
  assert.deepEqual(niceStep(60), [10, 6]);
  assert.equal(niceMax(177.29), 200);
  assert.deepEqual(niceStep(200), [50, 4]);
  assert.equal(niceMax(1.17), 1.2);
  assert.deepEqual(niceStep(1.2), [0.2, 6]);
});

// The calculator's value line, drawn from the same points, reproduces the approved prototype's geometry
// (site/prototype/options/inflation-calculator.html, phone drawing).
const POINTS: [string, number][] = [["2013", 100], ["2014", 106.65], ["2015", 111.88], ["2016", 117.42], ["2017", 121.33],
  ["2018", 126.11], ["2019", 130.81], ["2020", 139.47], ["2021", 146.64], ["2022", 156.45], ["2023", 165.3], ["2024", 173.48], ["2025", 177.29]];

test("value chart geometry matches the prototype", () => {
  const s = valueSvg(VALUE_BOXES[0], { title: "T", desc: "D", unit: "U", brand: "IndiCharts", points: POINTS, end: "₹177" });
  assert.ok(s.includes('d="M40.0,144.0 L65.3,135.9 L90.7,129.5 L116.0,122.7 L141.3,118.0 L166.7,112.1 L192.0,106.4 L217.3,95.8 L242.7,87.1 L268.0,75.1 L293.3,64.3 L318.7,54.4 L344.0,49.7"'));
  assert.match(s, /<g class="tick" text-anchor="end">(<text[^>]*>[^<]*<\/text>)*<text x="32" y="148.0">100<\/text>/);
  assert.match(s, /<g class="tick" text-anchor="middle">(<text[^>]*>[^<]*<\/text>)*<text x="141.3" y="286">2017<\/text>/);
  assert.equal((s.match(/class="grid"/g) ?? []).length, 1, "one path draws every grid line");
  assert.match(s, /<path class="grid" d="(M40 [\d.]+H344){5}"\/>/);
  assert.ok(s.includes('<tspan class="lv">₹177</tspan>'));
  assert.doesNotMatch(s, /style=/);
});

test("trend chart escapes facts text and marks one contraction year", () => {
  const pts = [{ year: "2019-20", cur: 10, con: 10 }, { year: "2020-21", cur: 9, con: 8 }, { year: "2021-22", cur: 12, con: 9 }];
  const hits = pts.map(() => ({ cur: "1", con: "1", growth: "—" }));
  const s = trendSvg(TREND_BOXES[1], { title: "A & B", desc: "<d>", unit: "₹ lakh crore", brand: "IndiCharts", points: pts, hits,
    ends: [{ value: "₹12", name: "current prices" }, { value: "₹9", name: "2011-12 prices" }], dip: { text: "−20.0% in 2020-21", year: "2020-21" } });
  assert.ok(s.includes("<title id=\"tt-d\">A &amp; B</title><desc id=\"td-d\">&lt;d&gt;</desc>"));
  assert.equal((s.match(/class="dipm"/g) ?? []).length, 1);
  assert.equal((s.match(/class="hit"/g) ?? []).length, 3);
  // one attribute for the tooltip: year, current, 2011-12 prices, growth, and the two points' heights
  assert.match(s, /class="hit" [^>]*data-v="2019-20\|1\|1\|—\|[\d.]+\|[\d.]+"/);
  assert.doesNotMatch(s, /data-(year|cur|con|g|ycur|ycon)=/);
  assert.ok(s.includes(">2019–20</text>"));
});

test("painted trend (embed SVG): presentation attributes instead of classes, no tooltip parts", () => {
  const pts = [{ year: "2019-20", cur: 10, con: 10 }, { year: "2020-21", cur: 9, con: 8 }, { year: "2021-22", cur: 12, con: 9 }];
  const t = { title: "T", desc: "D", unit: "₹ lakh crore", brand: "IndiCharts", points: pts, hits: pts.map(() => ({ cur: "1", con: "1", growth: "—" })),
    ends: [{ value: "₹12", name: "current prices" }, { value: "₹9", name: "2011-12 prices" }], dip: { text: "−20.0% in 2020-21", year: "2020-21" } };
  const plain = trendSvg(TREND_BOXES[1], t);
  const s = trendSvg(TREND_BOXES[1], t, LIGHT_PAINT);
  assert.doesNotMatch(s, /\sclass=|visibility="hidden"|data-v=/);
  assert.match(s, /<path fill="none" stroke-width="2.5" stroke-linejoin="round" stroke="#141414" d="M/);
  assert.match(s, /stroke-dasharray="7 5"/);
  // same geometry as the page chart: every number in the drawn paths is identical
  const d = (x: string) => [...x.matchAll(/ d="([^"]+)"/g)].map((m) => m[1]);
  assert.deepEqual(d(s), d(plain));
});

test("the paint colours are the light INK palette of tokens.css", async () => {
  const { readFileSync } = await import("node:fs");
  const light = readFileSync(new URL("../src/styles/tokens.css", import.meta.url), "utf8").match(/:root\{--bg[^}]*\}/)![0];
  for (const c of new Set(Object.values(LIGHT_PAINT).join(" ").match(/#[0-9a-f]{6}/g))) assert.ok(light.includes(c), c);
});

// Year labels as on the approved chart: the first and the last year, every second year (every fourth on phones) counted
// from the first, and none next to the last label.
test("year labels for any span: first, last, every second year between, no label crowding the last", () => {
  const ev = (a: number, b: number, k: number) => Array.from({ length: Math.floor((b - a) / k) + 1 }, (_, i) => a + i * k);
  assert.deepEqual(xLabelIndices(13, 2), ev(0, 12, 2));            // 13 points, span 12
  assert.deepEqual(xLabelIndices(14, 2), [...ev(0, 10, 2), 13]);   // span 13: 12 would touch 13
  assert.deepEqual(xLabelIndices(15, 2), ev(0, 14, 2));            // span 14 (Maharashtra, approved)
  assert.deepEqual(xLabelIndices(16, 2), [...ev(0, 12, 2), 15]);   // span 15
  assert.deepEqual(xLabelIndices(13, 4), [0, 4, 8, 12]);           // the calculator's phone axis, approved
  assert.deepEqual(xLabelIndices(14, 4), [0, 4, 8, 13]);
  assert.deepEqual(xLabelIndices(15, 4), [0, 4, 8, 14]);
  for (const n of [2, 3, 13, 14, 15, 16, 20]) for (const every of [2, 4]) {
    const ix = xLabelIndices(n, every);
    assert.equal(ix[0], 0);
    assert.equal(ix.at(-1), n - 1);
    if (ix.length > 1 && n - 1 >= every) assert.ok(ix.at(-1)! - ix.at(-2)! >= every, `${n}/${every}: ${ix}`);
  }
});

test("a 14-year state series (Assam: 2011-12 to 2024-25) labels every second year on desktop", () => {
  const pts = Array.from({ length: 14 }, (_, i) => ({ year: `${2011 + i}-${String(12 + i).slice(-2)}`, cur: 1 + i, con: 1 + i / 2 }));
  const s = trendSvg(TREND_BOXES[1], { title: "T", desc: "D", unit: "U", brand: "IndiCharts", points: pts, hits: pts.map(() => ({ cur: "1", con: "1", growth: "1" })),
    ends: [{ value: "a", name: "b" }, { value: "c", name: "d" }], dip: null });
  const years = [...s.matchAll(/<text x="[\d.]+" y="320">([^<]+)<\/text>/g)].map((m) => m[1]);
  assert.deepEqual(years, ["2011–12", "2013–14", "2015–16", "2017–18", "2019–20", "2021–22", "2024–25"]);
});
