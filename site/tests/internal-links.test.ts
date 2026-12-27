// Internal links between pages (Task 19, owner decision 2026-12-23), read from the staging build of site/dist, the
// facts it was built from and the CSS and script sources. Expected names and addresses come from the facts.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { esc, relHref } from "../src/lib/text.ts";
import { EXPLORE } from "../src/strings/en.ts";

const dist = new URL("../dist/", import.meta.url);
const page = (p: string) => readFileSync(new URL(p.replace(/^\//, "") + "index.html", dist), "utf8");
const facts = (id: string) => JSON.parse(readFileSync(new URL(`../.facts/${id}.json`, import.meta.url), "utf8"));
const siteFacts = () => JSON.parse(readFileSync(new URL("../.facts/site.json", import.meta.url), "utf8"));
const css = (f: string) => readFileSync(new URL(`../src/styles/${f}`, import.meta.url), "utf8");
const js = (f: string) => readFileSync(new URL(`../public/js/${f}`, import.meta.url), "utf8");
const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };
const SITE_PAGES = ["/about/", "/contact/", "/methodology/", "/corrections/", "/privacy/", "/terms/"];
const contentPages = () => siteFacts().pages as { kind: string; page_id: string; path: string }[];
type Item = { name: string; path: string | null };

test("1. every content page ends with the all-states block: 31 links and its own state as plain text", on, () => {
  for (const e of contentPages()) {
    const f = facts(e.page_id), h = page(e.path), a = f.texts.all_states;
    const block = h.match(/<nav aria-labelledby="h-all" id="states">[\s\S]*?<\/nav>/)?.[0];
    assert.ok(block, `${e.path}: no all-states block`);
    assert.ok(block.includes(`<h2 id="h-all">${esc(a.h2)}</h2>`), a.h2);
    const want = a.items.map((s: Item) => s.path ? `<a href="${relHref(e.path, s.path)}">${esc(s.name)}</a>` : `<span aria-current="page">${esc(s.name)}</span>`);
    assert.ok(block.includes(`<div class="plist">${want.join("")}</div>`), e.path);
    assert.equal((block.match(/<a href=/g) ?? []).length, e.kind === "state" || e.kind === "income" ? 31 : 32, e.path);
    // near the bottom: after Related (or the method block on the calculator), before the footer
    const at = h.indexOf('id="states"');
    assert.ok(at > h.indexOf(e.kind === "calc" ? 'id="method"' : 'id="related"') && at < h.indexOf("<footer"), e.path);
  }
});

test("2. bar names and ranking table names link to their state pages; the own state does not", on, () => {
  const mh = facts("gsdp-maharashtra"), h = page(mh.path);
  const list = h.match(/<ol class="hbars"[\s\S]*?<\/ol>/)![0];
  for (const b of mh.rank_bars)
    assert.ok(list.includes(b.is_self ? `<span class="hn">${esc(b.name)}</span>` : `<a class="hn" href="${relHref(mh.path, b.path)}">${esc(b.name)}</a>`), b.name);
  for (const id of ["richest-state", "poorest-state"]) {
    const f = facts(id), r = page(f.path);
    for (const k of Object.keys(f.bars)) for (const b of f.bars[k])
      assert.ok(r.includes(b.path ? `<a class="hn" href="${relHref(f.path, b.path)}">${esc(b.name)}</a>` : `<span class="hn">${esc(b.name)}</span>`), b.name);
    const table = r.match(/<table[\s\S]*?<\/table>/)![0];
    for (const row of f.table)
      assert.ok(table.includes(row.path ? `<th scope="row"><a href="${relHref(f.path, row.path)}">${esc(row.name)}</a></th>` : `<th scope="row">${esc(row.name)}</th>`), row.name);
    assert.equal(f.csv.rows.filter((x: string[]) => x[0].includes("<")).length, 0, "CSV names stay plain");
  }
  assert.match(js("sort.js"), /textContent/, "sorting reads the cell text, links included");
});

test("3. state and ranking maps: each unit with a page is a link, the own state and units without a page are not", on, () => {
  for (const id of ["gsdp-maharashtra", "gsdp-assam", "richest-state", "poorest-state"]) {
    const f = facts(id), h = page(f.path);
    const svg = h.match(/<svg[^>]*class="indiamap[\s\S]*?<\/svg>/)![0];
    assert.match(svg, /^<svg[^>]*role="group"/, "a map of links is a group, not one image");
    for (const u of f.map.units) {
      // the element that holds the unit's <title>: an <a> to its page, or a plain <g>
      const at = svg.indexOf(`<title>${esc(u.title)}</title>`), open = svg.slice(svg.lastIndexOf("<", at - 1), at);
      if (u.path) assert.ok(open.startsWith(`<a href="${relHref(f.path, u.path)}" class="st `), `${id}: ${u.name}: ${open}`);
      else assert.ok(open.startsWith("<g "), `${id}: ${u.name}: ${open}`);
    }
    const linked = f.map.units.filter((u: Item) => u.path).length;
    assert.equal((svg.match(/<a href="[^"]+" class="st /g) ?? []).length, linked, id);
    // every address resolves, from the page, to a state page of this release
    for (const m of svg.matchAll(/<a href="([^"]+)"/g))
      assert.ok(f.map.units.some((u: Item) => u.path === new URL(m[1], `https://indicharts.com${f.path}`).pathname), m[1]);
    assert.ok(h.includes(`<p class="mcredit">${esc(f.texts.map_hint)}</p>`), "caption under the clickable map");
    assert.doesNotMatch(svg, /<a[^>]*class="st mine/, "the own state is never a link");
  }
  const home = page("/");
  assert.ok(home.includes(`<p class="mcredit">${esc(siteFacts().home.map_hint)}</p>`));
  // phones: a first tap on a linked state shows its figure, a second tap on the same state opens its page
  assert.match(js("share.js"), /closest\("a\[href\]"\)/);
});

test("4. no dead ends: the calculator and the six site pages carry the explore line", on, () => {
  for (const p of ["/tools/inflation-calculator/", ...SITE_PAGES]) {
    const h = page(p);
    const line = h.match(/<p class="explore">[\s\S]*?<\/p>/)?.[0];
    assert.ok(line, `${p}: no explore line`);
    for (const l of EXPLORE.links) {
      const href = p.startsWith("/tools/") && l.href === "/#states" ? "#states" : l.href;
      assert.ok(line.includes(`<a href="${href}">${esc(l.label)}</a>`), `${p}: ${l.label}`);
    }
  }
  assert.match(page("/"), /<section aria-labelledby="h-states" id="states">/, "the home list is the target of 'GDP by state'");
});

test("link styling: a resting underline, --link on hover and focus only, never red", () => {
  const tokens = css("tokens.css");
  assert.match(tokens, /:root\{--link:#[0-9a-f]{6}\}/);
  assert.equal((tokens.match(/--link:#/g) ?? []).length, 3, "light, dark by setting, dark by the switch");
  const c = css("components.css");
  const rest = c.match(/:is\(\.hbars,tbody th,\.plist,\.explore\) a\{[^}]*\}/)?.[0];
  assert.ok(rest && /text-decoration-color:var\(--muted\)/.test(rest), "resting underline in the muted colour");
  const hover = c.match(/:is\(\.hbars,tbody th,\.plist,\.explore\) a:is\(:hover,:focus-visible\)\{[^}]*\}/)?.[0];
  assert.ok(hover && /color:var\(--link\)/.test(hover) && /text-decoration-color:var\(--link\)/.test(hover), "hover: link colour");
  assert.match(c, /\.indiamap a\[href\]:is\(:hover,:focus-visible\) path[^{]*\{stroke:var\(--link\)/);
  const all = Object.values(["atlas.css", "components.css", "site.css", "rank.css"]).map(css).join("");
  for (const m of all.matchAll(/[^}]*--link[^}]*\}/g)) assert.doesNotMatch(m[0], /--hl/, m[0]);
  assert.doesNotMatch(all.match(/[^}]*:is\(:hover,:focus-visible\)[^}]*\}/g)!.join(""), /--hl/);
});

test("fix 1: the focus ring is removed only on maps where share.js draws its own; the ring is styled in CSS", () => {
  const c = css("components.css"), s = js("share.js");
  assert.doesNotMatch(c, /\.indiamap a:focus-visible\{outline:none\}/, "the home map (no share.js) keeps the focus ring");
  assert.match(c, /\.indiamap\.jr a:focus-visible\{outline:none\}/);
  assert.match(s, /classList\.add\("jr"\)/, "share.js marks the maps whose ring it draws");
  assert.match(c, /\.hov\{[^}]*pointer-events:none/);
  assert.match(c, /\.hov path\{[^}]*stroke:var\(--link\)/);
  const ring = s.slice(s.indexOf("map states that are links"), s.indexOf("contents list"));
  assert.doesNotMatch(ring, /\.style\b/, "no style set from the ring code");
  // keyboard or screen-reader activation (detail 0) never needs a second tap
  assert.match(s, /if \(!phone \|\| shown \|\| !ev\.detail\) return;/);
});
