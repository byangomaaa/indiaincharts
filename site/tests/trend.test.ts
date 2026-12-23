import { test } from "node:test";
import assert from "node:assert/strict";
import { niceMax, niceStep, valueSvg, trendSvg, VALUE_BOXES, TREND_BOXES, LIGHT_PAINT } from "../src/lib/trend.ts";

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
  assert.ok(s.includes('<text class="tick" x="32" y="148.0" text-anchor="end">100</text>'));
  assert.ok(s.includes('<text class="tick" x="141.3" y="286" text-anchor="middle">2017</text>'));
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
  assert.ok(s.includes(">2019–20</text>"));
});

test("painted trend (embed SVG): presentation attributes instead of classes, no tooltip parts", () => {
  const pts = [{ year: "2019-20", cur: 10, con: 10 }, { year: "2020-21", cur: 9, con: 8 }, { year: "2021-22", cur: 12, con: 9 }];
  const t = { title: "T", desc: "D", unit: "₹ lakh crore", brand: "IndiCharts", points: pts, hits: pts.map(() => ({ cur: "1", con: "1", growth: "—" })),
    ends: [{ value: "₹12", name: "current prices" }, { value: "₹9", name: "2011-12 prices" }], dip: { text: "−20.0% in 2020-21", year: "2020-21" } };
  const plain = trendSvg(TREND_BOXES[1], t);
  const s = trendSvg(TREND_BOXES[1], t, LIGHT_PAINT);
  assert.doesNotMatch(s, /\sclass=|visibility="hidden"|data-year=/);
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
