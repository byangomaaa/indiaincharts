// The fixes from the design check against the approved prototypes (docs/review/design-check-2026-12-23.md): layout
// rules read from the CSS sources, markup read from the staging build of site/dist.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { keepWhole } from "../src/lib/text.ts";

const css = (f: string) => readFileSync(new URL(`../src/styles/${f}`, import.meta.url), "utf8");
const js = (f: string) => readFileSync(new URL(`../public/js/${f}`, import.meta.url), "utf8");
const dist = new URL("../dist/", import.meta.url);
const page = (p: string) => readFileSync(new URL(p.replace(/^\//, "") + "index.html", dist), "utf8");
const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };
const SITE_PAGES = ["/about/", "/contact/", "/methodology/", "/corrections/", "/privacy/", "/terms/"];

// The body of the first `@media (min-width:1000px){...}` block (balanced braces).
function wideBlock(s: string): string {
  const i = s.indexOf("@media (min-width:1000px){");
  assert.ok(i >= 0, "atlas.css has a 1000 px block");
  let depth = 0;
  for (let k = s.indexOf("{", i); k < s.length; k++) {
    if (s[k] === "{") depth++;
    else if (s[k] === "}" && --depth === 0) return s.slice(i, k + 1);
  }
  throw new Error("unbalanced 1000 px block");
}

test("R1: from 1000 px <main> stays in the content column, whether or not the page has a rail", () => {
  assert.match(wideBlock(css("atlas.css")), /\.main\{grid-column:1\}/);
});

test("P2: theme.js drives the theme switch on every page; share.js no longer does", () => {
  const t = js("theme.js");
  assert.match(t, /getElementById\("theme-toggle"\)/);
  assert.match(t, /addEventListener\("click"/);
  assert.match(t, /localStorage\.setItem\("iic-theme"/);
  assert.doesNotMatch(js("share.js"), /theme-toggle/);
});

test("P2: the theme switch is in the masthead of every page", on, () => {
  for (const p of ["/", ...SITE_PAGES, "/economy/gsdp/assam/", "/economy/richest-state/", "/tools/inflation-calculator/"])
    assert.match(page(p), /<header class="site">[\s\S]*?<button type="button" id="theme-toggle"[\s\S]*?<\/header>/, p);
});

test("keepWhole marks financial years and the licence name, keeping every character", () => {
  const parts = keepWhole("Largest economy, 2024-25");
  assert.deepEqual(parts, [{ text: "Largest economy, ", whole: false }, { text: "2024-25", whole: true }]);
  const credit = "Source: MoSPI, 2011-12 base. Chart: IndiCharts, CC BY 4.0.";
  assert.equal(keepWhole(credit).map((p) => p.text).join(""), credit);
  assert.deepEqual(keepWhole(credit).filter((p) => p.whole).map((p) => p.text), ["2011-12", "CC BY 4.0"]);
  assert.deepEqual(keepWhole("No year here"), [{ text: "No year here", whole: false }]);
});

test("P3, P6: financial years, the licence name and ranking values do not break", on, () => {
  assert.match(css("atlas.css"), /\.nw\{white-space:nowrap\}/);
  assert.match(css("atlas.css"), /\.hbars b\{[^}]*white-space:nowrap/);
  const home = page("/");
  assert.match(home, /<dt>Largest economy, <span class="nw">\d{4}-\d{2}<\/span><\/dt>/);
  assert.match(page("/economy/gsdp/maharashtra/"), /<p class="credit">(?:[^<]|<span class="nw">[^<]*<\/span>)*<span class="nw">CC BY 4\.0<\/span>\.<\/p>/);
  assert.match(home, /<footer>[\s\S]*<a class="nw" href="https:\/\/creativecommons\.org\/licenses\/by\/4\.0\/" rel="license">CC BY 4\.0<\/a>/);
});

test("P4: the home map carries the brand inside it and the boundary credit under it", on, () => {
  const home = page("/");
  const svg = home.match(/<svg[^>]*class="indiamap home"[\s\S]*?<\/svg>/)![0];
  assert.match(svg, /<text class="wm" x="0" y="[\d.]+">IndiCharts<\/text><\/svg>$/);
  assert.match(home, /<\/svg><figcaption><p class="mcredit">Boundaries: Survey of India\.<\/p><\/figcaption><\/figure>/);
});

test("P4: in dark mode the home map's flat fill is the quiet bar grey", () => {
  const c = css("components.css");
  const rule = /\.indiamap\.home \.g2 path,[^{]*\.indiamap\.home \.mk\.g2 circle:not\(\.hit\)\{fill:var\(--bar\)\}/;
  const dark = c.match(/@media \(prefers-color-scheme:dark\)\{:root:not\(\[data-theme=light\]\) [^}]*\}\}/)?.[0] ?? "";
  assert.match(dark, rule, "system dark theme");
  assert.match(c, new RegExp(String.raw`:root\[data-theme=dark\] ` + rule.source), "dark theme chosen with the switch");
});
